"""M227: teacher-distilled semantic small ranker for 10 safe QGIS dialog controls.

Prereg: results/paper/M227_PREREG.md
1. Teacher Qwen3-VL-8B 4-bit (label + live screenshot only; never shown test paraphrases)
   generates up to 6 paraphrases per target label; filter label repeats + near-dupes vs both
   M225 dev and fresh hard10 test sets.
2. Map teacher paraphrases to live 191-candidate snapshot indices; append to M220 training rows
   (old68+fanout175 x 4 variants) and retrain 54-d hidden64 ~7745-param Ranker (CPU, seed20261216).
3. Live closed-loop selection eval on M225 hard10 dev + fresh hard10 (primary) + M220 exact10
   (regression), whitelist safety click + dialog verification + close/restore.
"""
import collections
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import pyautogui  # noqa: E402
from PIL import Image  # noqa: E402

import candidate_bench as cb  # noqa: E402
import m201_candidate_ranker as M1  # noqa: E402
import m218_fanout_ranker as M18  # noqa: E402
import m220_paraphrase_policy as M20  # noqa: E402

SERVER = ROOT / "experiments/computer_use/m227_paraphrase_server.py"
OUT = ROOT / "results/computer_use/m227_teacher_distill.json"
SHOT = ROOT / "artifacts/computer_use_inloop/m226_teacher_live_1536.png"
TASKS = [
    ("Data Source Manager",
     "Open the window for adding data connections",
     "Open the dialog for connecting external data providers"),
    ("Layout Manager…",
     "Manage saved map compositions",
     "Show a list of print compositions I saved earlier"),
    ("Style Manager…",
     "Edit how layers are drawn",
     "Open the symbol library editor"),
    ("New Print Layout…",
     "Create a blank page for making a map poster",
     "Start designing a new printable map sheet"),
    ("New Spatial Bookmark…",
     "Save this place on the map for later",
     "Store this map position for quick return"),
    ("New GeoPackage Layer…",
     "Add a layer from a single-file SQLite database",
     "Load a spatial dataset stored in a SQLite file"),
    ("New Shapefile Layer…",
     "Add a layer from an ESRI vector file",
     "Load a classic ESRI vector file"),
    ("New SpatiaLite Layer…",
     "Add a layer from a compact embedded spatial database",
     "Load a spatial dataset from a small embedded database"),
    ("New Temporary Scratch Layer…",
     "Add a throwaway drawing surface",
     "Create an in-memory layer for quick sketching"),
    ("New Mesh Layer…",
     "Add a 3D grid dataset",
     "Load an unstructured 3D surface dataset"),
]
WHITELIST = {M20.clean_text(t[0]).lower() for t in TASKS}


def read_proto(p):
    while True:
        line = p.stdout.readline()
        if not line:
            return None
        if line.startswith("@@"):
            return json.loads(line[2:])


def toks_simple(s):
    return set(re.findall(r"[a-z0-9]+", (s or "").lower()))


def jaccard(a, b):
    A, B = toks_simple(a), toks_simple(b)
    if not A and not B:
        return 1.0
    return len(A & B) / max(len(A | B), 1)


def parse_teacher_lines(raw, label, test_sents):
    lines = []
    for ln in (raw or "").splitlines():
        s = ln.strip()
        s = re.sub(r"^\s*(?:\d+[\.\)\:]|[-*•])\s*", "", s).strip()
        s = s.strip("\"' ").strip()
        if not s or len(s) < 8 or len(s) > 140:
            continue
        if s.endswith(":"):
            continue
        low = s.lower()
        if low.startswith(("here are", "sure", "these are", "certainly")):
            continue
        if len(s.split()) < 2:
            continue
        clean_lab = M20.clean_text(label).lower()
        if clean_lab and clean_lab in low:
            continue
        if any(toks_simple(s) == toks_simple(t) for t in test_sents):
            continue
        if any(jaccard(s, t) >= 0.8 for t in test_sents):
            continue
        lines.append(s)
    out, seen = [], set()
    for s in lines:
        k = s.lower().strip().rstrip(".!?")
        if k in seen:
            continue
        seen.add(k)
        out.append(s)
    return out[:6]


def generate_teacher(shot_path, label, test_sents, env):
    p = None
    ready = None
    for attempt in range(1, 3):
        p = subprocess.Popen(["python", str(SERVER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, text=True, encoding="utf-8", bufsize=1,
                             cwd=str(ROOT), env=env)
        try:
            ready = read_proto(p)
        except Exception as e:
            ready = {"error": str(e)}
        print(f"[teacher] start attempt {attempt} ready={ready}", flush=True)
        if ready and ready.get("ready"):
            break
        try:
            p.terminate()
        except Exception:
            pass
        p = None
    if not p or not ready or not ready.get("ready"):
        return None, [{"label": label, "error": "teacher failed to start"}]
    rows = []
    for lab, _, _ in TASKS:
        p.stdin.write(json.dumps({"image": str(shot_path), "label": lab, "n": 6,
                                  "max_new_tokens": 180}) + "\n")
        p.stdin.flush()
        t0 = time.time()
        d = read_proto(p)
        raw = (d or {}).get("raw", "") if d else ""
        test_sents = []
        for t in TASKS:
            test_sents.extend([t[1], t[2]])
        kept = parse_teacher_lines(raw, lab, test_sents)
        rows.append({"label": lab, "raw": raw, "filtered": kept,
                     "latency_ms": round(float((d or {}).get("ms", (time.time() - t0) * 1000)), 1),
                     "error": (d or {}).get("error") if d else "no reply"})
        print(f"[teacher {lab}] kept={len(kept)} raw_len={len(raw)} ms={rows[-1]['latency_ms']}", flush=True)
    try:
        p.stdin.write(json.dumps({"stop": True}) + "\n")
        p.stdin.flush()
    except Exception:
        pass
    time.sleep(0.5)
    try:
        p.terminate()
    except Exception:
        pass
    return rows, None


def build_and_train(live_cands, teacher_rows_for_tasks):
    # base rows: old 68 recallable + fanout 175
    old = json.load(open(ROOT / "artifacts/computer_use_inloop/cand_manifest.json", encoding="utf-8"))
    base = []
    for r in old["rows"]:
        cands = cb.dedupe(r.get("affordances") or [], r.get("screen"))
        lab = cb.label_index(r, cands) if cands else None
        if lab is None or not cands:
            continue
        base.append({"instruction": r.get("instruction") or "", "cands": cands,
                     "label": lab, "source": "old"})
    new_man, _, _ = M18.build_new_manifest()
    for r in new_man["rows"]:
        base.append({"instruction": r["instruction"], "cands": r["affordances"],
                     "label": r["label_idx"], "source": "fanout"})
    live_norm = M20.norm_cands(live_cands)
    # label index in live pool
    live_label_idx = {}
    for lab, _, _ in TASKS:
        target = M20.clean_text(lab).lower()
        idxs = [j for j, a in enumerate(live_norm)
                if (a.get("text") or "").strip().lower() == target]
        live_label_idx[lab] = idxs[0] if idxs else None
    print(f"[data] base_rows={len(base)} live_cands={len(live_cands)} "
          f"live_targets_found={sum(1 for v in live_label_idx.values() if v is not None)}/10", flush=True)

    # idf over base candidate texts + live candidate texts
    df = collections.Counter()
    all_cand_lists = [M20.norm_cands(r["cands"]) for r in base] + [live_norm]
    for cands in all_cand_lists:
        for a in cands:
            for t in set(cb.toks(a.get("text"))):
                df[t] += 1
    total = max(len(all_cand_lists), 1)
    idf = {t: math.log(1 + total / (1 + c)) for t, c in df.items()}

    train_inst = []
    n_base_variants = 0
    for r in base:
        nc = M20.norm_cands(r["cands"])
        name = (nc[r["label"]].get("text") or "").strip()
        variants = [r["instruction"], f"Open the {name}", f"Select {name}", f"Use the {name} tool"]
        seen = set()
        for v in variants:
            if v in seen:
                continue
            seen.add(v)
            train_inst.append({"instruction": v, "cands": nc, "label": r["label"], "source": r["source"]})
            n_base_variants += 1
    n_synth = 0
    for lab, _, _ in TASKS:
        idx = live_label_idx.get(lab)
        if idx is None:
            continue
        for para in teacher_rows_for_tasks.get(lab, []):
            train_inst.append({"instruction": para, "cands": live_norm, "label": idx, "source": "teacher"})
            n_synth += 1
    print(f"[train] base_variants={n_base_variants} synthetic_paraphrases={n_synth} total_inst={len(train_inst)}",
          flush=True)

    # featurize
    feats = []
    for it in train_inst:
        instr = it["instruction"]
        phrase = M20.extract_phrase(instr)
        itoks = set(cb.toks(instr))
        role = cb.role_of(instr)
        tot = sum(idf.get(t, 0.0) for t in itoks)
        X = np.asarray([M1.feats(a, {"screen": [2560, 1440]}, instr, phrase, itoks, tot, idf, role, 2560, 1440)
                        for a in it["cands"]], dtype=np.float32)
        feats.append({"X": X, "label": it["label"]})
    cat = np.concatenate([f["X"] for f in feats], axis=0)
    mu, sd = cat.mean(axis=0), cat.std(axis=0) + 1e-6
    torch.manual_seed(20261216)
    np.random.seed(20261216)
    model = M1.Ranker(cat.shape[1], 64)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    model.train()
    t0 = time.time()
    last_loss = None
    for ep in range(80):
        opt.zero_grad()
        losses = []
        for f in feats:
            X = torch.tensor((f["X"] - mu) / sd, dtype=torch.float32)
            logits = model(X)
            losses.append(torch.nn.functional.cross_entropy(logits.unsqueeze(0),
                                                             torch.tensor([f["label"]], dtype=torch.long)))
        loss = torch.stack(losses).mean()
        loss.backward()
        opt.step()
        last_loss = float(loss.detach())
    model.eval()
    train_s = time.time() - t0
    print(f"[train] inst={len(feats)} candidates={cat.shape[0]} dim={cat.shape[1]} "
          f"params={sum(p.numel() for p in model.parameters())} seconds={train_s:.1f} loss={last_loss:.4f}",
          flush=True)
    return model, mu, sd, idf, {
        "base_rows": len(base), "base_variants": n_base_variants, "synthetic_paraphrases": n_synth,
        "total_instances": len(feats), "train_candidate_rows": int(cat.shape[0]),
        "params": int(sum(p.numel() for p in model.parameters())),
        "train_seconds": round(train_s, 1), "final_loss": round(last_loss, 4) if last_loss else None,
        "live_label_idx": live_label_idx,
    }


def main():
    t_all = time.time()
    try:
        from client import call
        print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
        call({"op": "close_dialogs"}, timeout=3)
    except Exception as e:
        print("[warn] bridge", e, flush=True)
    pyautogui.press("esc")
    time.sleep(0.3)
    qg = M20.find_qgis_window()
    if qg is None:
        raise SystemExit("no QGIS window")
    M20.focus_qg(qg)
    if not SHOT.exists():
        im = pyautogui.screenshot().convert("RGB")
        im.resize((1536, 864), Image.LANCZOS).save(SHOT)
        print(f"[shot] captured {SHOT}", flush=True)

    # 1) teacher paraphrase generation (label+screenshot only; test sets not shown)
    env = dict(os.environ, TRANSFORMERS_OFFLINE="1", PYTHONIOENCODING="utf-8")
    teacher_rows, err = generate_teacher(SHOT, "", [s for _, _, _ in TASKS], env)
    # regenerate correctly with all test sentences filter; function above uses TASKS internally
    if err is not None:
        res = {"status": "blocked", "error": err, "seconds": round(time.time() - t_all, 1)}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[blocked] teacher generation failed", flush=True)
        return 2
    teacher_by_label = {}
    for tr in teacher_rows or []:
        teacher_by_label[tr["label"]] = tr["filtered"]
    print("[teacher] kept per label:", {lab: len(teacher_by_label.get(lab, [])) for lab, _, _ in TASKS},
          flush=True)

    # 2) live candidate snapshot + small student training
    live_cands = M20.live_pool()
    model, mu, sd, idf, train_meta = build_and_train(live_cands, teacher_by_label)

    # 3) live closed-loop evaluation on 3 arms
    arms = [
        ("dev_m225", [(lab, m225) for lab, m225, _ in TASKS]),
        ("fresh_hard", [(lab, fresh) for lab, _, fresh in TASKS]),
        ("exact", [(lab, f"Click the '{lab}' button") for lab, _, _ in TASKS]),
    ]
    THRESH = 20  # sanity
    trials = []
    aborted = False
    for arm, items in arms:
        for label, instr in items:
            M20.focus_qg(qg)
            cands = M20.live_pool()
            bi, li, phrase = M20.score(model, mu, sd, idf, cands, instr)
            top = cands[bi]
            lex_top = cands[li]
            top_text = (top.get("text") or "").strip()
            top_clean = M20.clean_text(top_text).lower()
            target_clean = M20.clean_text(label).lower()
            selected_correct = (top_clean == target_clean)
            lex_correct = (M20.clean_text(lex_top.get("text") or "").lower() == target_clean)
            rect = top.get("rect") or [0, 0, 0, 0]
            cx = float(rect[0]) + float(rect[2]) / 2.0
            cy = float(rect[1]) + float(rect[3]) / 2.0
            safe = (top_clean in WHITELIST) and (0 <= cx < 2560 and 0 <= cy < 1440)
            wins_before = M20.visible_windows()
            dialog_opened = False
            new_wins = []
            clicked = False
            if safe:
                pyautogui.moveTo(cx, cy, duration=0.05)
                pyautogui.click(cx, cy)
                clicked = True
                time.sleep(1.1)
                wins_after = M20.visible_windows()
                new_wins = M20.useful_new_windows(wins_before, wins_after)
                dialog_opened = len(new_wins) > 0
            for h, w in new_wins:
                M20.close_hwnd(h)
            try:
                call({"op": "close_dialogs"}, timeout=3)
            except Exception:
                pass
            time.sleep(0.3)
            M20.focus_qg(qg)
            wins_end = M20.visible_windows()
            leftover = [(h, w.get("title"), w.get("cls")) for h, w in new_wins if h in wins_end]
            try:
                ping = call({"op": "ping"}, timeout=3)
                ping_ok = bool(ping and ping.get("ok"))
            except Exception:
                ping_ok = False
            restored = (len(leftover) == 0) and ping_ok
            ok = bool(selected_correct and safe and clicked and dialog_opened and restored)
            row = {
                "arm": arm, "target": label, "instruction": instr, "n_cands": len(cands),
                "model_top1_text": top_text, "model_top1_rect": rect,
                "click_point": [round(cx, 1), round(cy, 1)],
                "selected_correct": selected_correct,
                "lexical2_top1_text": (lex_top.get("text") or "").strip(),
                "lexical2_correct": lex_correct, "safe_whitelist": safe, "clicked": clicked,
                "dialog_opened": dialog_opened,
                "new_windows": [w.get("title") for _, w in new_wins],
                "restored": restored, "closed_loop_success": ok,
            }
            trials.append(row)
            print(f"[{arm}:{label}] top={top_text!r} sel={selected_correct} lex={row['lexical2_top1_text']!r} "
                  f"dlg={dialog_opened} restored={restored} OK={ok}", flush=True)
            if not restored:
                print("[abort] restoration failed", flush=True)
                aborted = True
                break
        if aborted:
            break

    def agg(arm):
        rs = [t for t in trials if t["arm"] == arm]
        n = len(rs)
        return {"n": n,
                "selection_correct": sum(1 for t in rs if t["selected_correct"]),
                "selection_top1": round(sum(1 for t in rs if t["selected_correct"]) / max(n, 1), 4),
                "lexical2_correct": sum(1 for t in rs if t["lexical2_correct"]),
                "dialog_opened": sum(1 for t in rs if t["dialog_opened"]),
                "restored": sum(1 for t in rs if t["restored"]),
                "closed_loop_success": sum(1 for t in rs if t["closed_loop_success"]),
                "closed_loop_rate": round(sum(1 for t in rs if t["closed_loop_success"]) / max(n, 1), 4),
                "blocked_safety": sum(1 for t in rs if not t["safe_whitelist"])}

    dev = agg("dev_m225")
    fresh = agg("fresh_hard")
    exact = agg("exact")
    if fresh["selection_correct"] >= 7:
        verdict = "strong"
    elif fresh["selection_correct"] >= 5:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok" if not aborted and len(trials) == 30 else "incomplete_aborted",
        "meta": {
            "teacher": "Qwen3-VL-8B-Instruct 4-bit (label + 1536x864 screenshot only; test paraphrases not shown)",
            "teacher_generation": teacher_rows,
            "teacher_kept_counts": {lab: len(teacher_by_label.get(lab, [])) for lab, _, _ in TASKS},
            **train_meta,
            "seconds_total": round(time.time() - t_all, 1),
            "note": "teacher paraphrases filtered by label-repeat/near-dupe Jaccard>=0.8 vs dev+fresh test sets; "
                    "student trained on base972 + synthetic teacher paraphrases; live eval closed-loop with whitelist",
        },
        "summary": {
            "dev_m225": dev, "fresh_hard": fresh, "exact": exact,
            "verdict_fresh_primary": verdict,
            "strong_ge_7": bool(fresh["selection_correct"] >= 7),
            "partial_5_6": bool(5 <= fresh["selection_correct"] <= 6),
            "fail_le_4": bool(fresh["selection_correct"] <= 4),
            "semantic_blocker_le_2": bool(fresh["selection_correct"] <= 2),
            "dev_improved_over_0": bool(dev["selection_correct"] > 0),
            "exact_regression_ok": bool(exact["selection_correct"] >= 8),
            "restore_all": bool(len(trials) == 30 and all(t["restored"] for t in trials)),
        },
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
