"""M220: paraphrase-robust environment-feedback policy on new live safe dialog controls.

Prereg: results/paper/M220_PREREG.md
- Train small M201-feature ranker on old cand_manifest 68 recallable rows + new fanout 175 rows
  with 4 instruction variants per row and improved phrase extraction / cleaned candidate text.
- Live test on 10 safe QGIS dialog-opening controls (exact + paraphrase arms = 20 trials):
  click whitelisted top-1, verify new visible top-level window appears, close it safely,
  verify restored. 0 collection; no live labels in training.
"""
import collections
import json
import math
import re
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

import candidate_bench as cb  # noqa: E402
import m201_candidate_ranker as M1  # noqa: E402
import m218_fanout_ranker as M18  # noqa: E402
import record_chain as RC  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
OLD_MANIFEST = ART / "cand_manifest.json"
OUT = ROOT / "results/computer_use/m220_paraphrase_policy.json"

TASKS = [
    ("Data Source Manager", "Open Data Source Manager"),
    ("Layout Manager…", "Open Layout Manager"),
    ("Style Manager…", "Open Style Manager"),
    ("New Print Layout…", "Create a new print layout"),
    ("New Spatial Bookmark…", "Add a new spatial bookmark"),
    ("New GeoPackage Layer…", "Create a new GeoPackage layer"),
    ("New Shapefile Layer…", "Create a new shapefile layer"),
    ("New SpatiaLite Layer…", "Create a new SpatiaLite layer"),
    ("New Temporary Scratch Layer…", "Create a temporary scratch layer"),
    ("New Mesh Layer…", "Create a new mesh layer"),
]
WHITELIST = {t[0].strip().lower() for t in TASKS} | {t[0].replace("…", "").strip().lower() for t in TASKS}


def clean_text(t):
    s = (t or "").strip()
    s = re.sub(r"(…|\.\.\.)+\s*$", "", s).strip()
    return s


def extract_phrase(instr):
    s = (instr or "").strip()
    m = re.search(r"'([^']+)'", s)
    if m:
        p = m.group(1)
    else:
        p = re.sub(r"^(please\s+)?(click|open|select|choose|use|launch|create|add|show|toggle|go\s+to)\s+(the\s+)?",
                   "", s, flags=re.I).strip()
        p = re.sub(r"^(a|an|the)\s+", "", p, flags=re.I).strip()
        p = re.sub(r"\s+(button|menu\s*item|menuitem|menu|control|tool|dialog|option|window|icon|tab|edit|checkbox|combobox)\s*$",
                   "", p, flags=re.I).strip()
    return clean_text(p).lower()


def norm_cands(cands):
    out = []
    for a in cands:
        b = dict(a)
        b["text"] = clean_text(a.get("text"))
        out.append(b)
    return out


def build_training_rows():
    old = json.load(open(OLD_MANIFEST, encoding="utf-8"))
    rows = []
    for r in old["rows"]:
        cands = cb.dedupe(r.get("affordances") or [], r.get("screen"))
        lab = cb.label_index(r, cands) if cands else None
        if lab is None or not cands:
            continue
        rows.append({"id": r["id"], "instruction": r.get("instruction") or "",
                     "cands": cands, "label": lab, "source": "old"})
    new_man, _, _ = M18.build_new_manifest()
    for r in new_man["rows"]:
        cands = r["affordances"]
        rows.append({"id": r["id"], "instruction": r["instruction"],
                     "cands": cands, "label": r["label_idx"], "source": "fanout"})
    print(f"[train data] old68+fanout rows={len(rows)}", flush=True)
    # idf on combined candidate corpus (normalized text)
    df = collections.Counter()
    for r in rows:
        for a in norm_cands(r["cands"]):
            for t in set(cb.toks(a.get("text"))):
                df[t] += 1
    total = max(len(rows), 1)
    idf = {t: math.log(1 + total / (1 + c)) for t, c in df.items()}
    # instruction variants
    insts = []
    for r in rows:
        nc = norm_cands(r["cands"])
        r["ncands"] = nc
        name = nc[r["label"]].get("text") or ""
        variants = [r["instruction"], f"Open the {name}", f"Select {name}", f"Use the {name} tool"]
        seen = set()
        for v in variants:
            if v not in seen:
                seen.add(v)
                insts.append({"row": r, "instruction": v})
    print(f"[train variants] {len(insts)}", flush=True)
    feats = []
    for it in insts:
        r = it["row"]
        instr = it["instruction"]
        phrase = extract_phrase(instr)
        itoks = set(cb.toks(instr))
        role = cb.role_of(instr)
        tot = sum(idf.get(t, 0.0) for t in itoks)
        fake_row = {"screen": [2560, 1440]}
        X = np.asarray([M1.feats(a, fake_row, instr, phrase, itoks, tot, idf, role, 2560, 1440)
                        for a in r["ncands"]], dtype=np.float32)
        feats.append({"X": X, "label": r["label"]})
    cat = np.concatenate([f["X"] for f in feats], axis=0)
    mu, sd = cat.mean(axis=0), cat.std(axis=0) + 1e-6
    torch.manual_seed(20261216)
    np.random.seed(20261216)
    model = M1.Ranker(cat.shape[1], 64)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    model.train()
    t0 = time.time()
    for ep in range(80):
        opt.zero_grad()
        losses = []
        for f in feats:
            X = torch.tensor((f["X"] - mu) / sd, dtype=torch.float32)
            logits = model(X)
            losses.append(torch.nn.functional.cross_entropy(logits.unsqueeze(0),
                                                             torch.tensor([f["label"]], dtype=torch.long)))
        torch.stack(losses).mean().backward()
        opt.step()
    model.eval()
    print(f"[train] variants={len(feats)} dim={cat.shape[1]} params={sum(p.numel() for p in model.parameters())} "
          f"seconds={time.time() - t0:.1f} loss={float(losses[0]):.3f}", flush=True)
    return model, mu, sd, idf, len(rows), len(feats)


def visible_windows():
    import win32gui
    res = {}

    def cb_(hwnd, _):
        try:
            if not win32gui.IsWindowVisible(hwnd):
                return True
            title = win32gui.GetWindowText(hwnd) or ""
            cls = win32gui.GetClassName(hwnd) or ""
            l, t, r, b = win32gui.GetWindowRect(hwnd)
            res[hwnd] = {"title": title, "cls": cls, "rect": [l, t, r, b],
                         "w": r - l, "h": b - t}
        except Exception:
            pass
        return True

    win32gui.EnumWindows(cb_, None)
    return res


def useful_new_windows(before, after):
    out = []
    for h, w in after.items():
        if h in before:
            continue
        if "tooltip" in (w["cls"] or "").lower():
            continue
        if w["w"] < 40 or w["h"] < 30:
            continue
        out.append((h, w))
    return out


def close_hwnd(h):
    import win32gui
    try:
        win32gui.PostMessage(h, 0x0010, 0, 0)  # WM_CLOSE
    except Exception:
        pass
    time.sleep(0.7)
    if win32gui.IsWindow(h) and win32gui.IsWindowVisible(h):
        try:
            pyautogui.press("esc")
            time.sleep(0.5)
        except Exception:
            pass
    if win32gui.IsWindow(h) and win32gui.IsWindowVisible(h):
        try:
            from client import call
            call({"op": "close_dialogs"}, timeout=3)
            time.sleep(0.4)
        except Exception:
            pass


def find_qgis_window():
    from pywinauto import Desktop
    import win32gui
    best, best_area = None, -1
    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            if (w.element_info.class_name or "") != "QgisApp":
                continue
            r = win32gui.GetWindowRect(w.handle)
            area = max(0, r[2] - r[0]) * max(0, r[3] - r[1])
            if area > best_area:
                best, best_area = w, area
        except Exception:
            continue
    return best


def focus_qg(qg):
    import win32gui
    try:
        qg.set_focus()
    except Exception:
        pass
    time.sleep(0.3)
    try:
        win32gui.SetForegroundWindow(qg.handle)
    except Exception:
        pass
    time.sleep(0.2)


def live_pool():
    obs = RC.qgis_observation()
    return cb.dedupe(obs.get("affordances") or [], [2560, 1440])


def score(model, mu, sd, idf, cands, instr):
    nc = norm_cands(cands)
    phrase = extract_phrase(instr)
    itoks = set(cb.toks(instr))
    role = cb.role_of(instr)
    tot = sum(idf.get(t, 0.0) for t in itoks)
    X = np.asarray([M1.feats(a, {"screen": [2560, 1440]}, instr, phrase, itoks, tot, idf, role, 2560, 1440)
                    for a in nc], dtype=np.float32)
    with torch.no_grad():
        sc = model(torch.tensor((X - mu) / sd, dtype=torch.float32)).numpy().tolist()
    lex = cb.rank_lexical2(instr, nc, idf)
    bi = max(range(len(cands)), key=lambda i: sc[i])
    li = max(range(len(cands)), key=lambda i: lex[i])
    return bi, li, phrase


def main():
    t_all = time.time()
    from client import call
    try:
        print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
        call({"op": "close_dialogs"}, timeout=3)
    except Exception as e:
        print("[warn] bridge", e, flush=True)
    pyautogui.press("esc")
    time.sleep(0.3)
    qg = None
    for _ in range(20):
        qg = find_qgis_window()
        if qg is not None:
            break
        time.sleep(1.0)
    if qg is None:
        raise SystemExit("no QGIS window")
    focus_qg(qg)

    model, mu, sd, idf, n_train_rows, n_variants = build_training_rows()
    base_pool = live_pool()
    base_wins = visible_windows()
    print(f"[live] base_pool={len(base_pool)} visible_windows={len(base_wins)}", flush=True)

    trials = []
    for arm in ("exact", "paraphrase"):
        for label, para in TASKS:
            instr = f"Click the '{label}' button" if arm == "exact" else para
            focus_qg(qg)
            cands = live_pool()
            bi, li, phrase = score(model, mu, sd, idf, cands, instr)
            top = cands[bi]
            lex_top = cands[li]
            top_text = (top.get("text") or "").strip()
            rect = top.get("rect") or [0, 0, 0, 0]
            cx = float(rect[0]) + float(rect[2]) / 2.0
            cy = float(rect[1]) + float(rect[3]) / 2.0
            target_clean = clean_text(label).lower()
            top_clean = clean_text(top_text).lower()
            selected_correct = (top_clean == target_clean)
            lex_correct = (clean_text(lex_top.get("text") or "").lower() == target_clean)
            safe = (top_clean in WHITELIST) and (0 <= cx < 2560 and 0 <= cy < 1440)
            wins_before = visible_windows()
            dialog_opened = False
            new_wins = []
            clicked = False
            if safe:
                pyautogui.moveTo(cx, cy, duration=0.05)
                pyautogui.click(cx, cy)
                clicked = True
                time.sleep(1.1)
                wins_after = visible_windows()
                new_wins = useful_new_windows(wins_before, wins_after)
                dialog_opened = len(new_wins) > 0
            # close new windows safely
            for h, w in new_wins:
                close_hwnd(h)
            try:
                call({"op": "close_dialogs"}, timeout=3)
            except Exception:
                pass
            time.sleep(0.3)
            focus_qg(qg)
            wins_end = visible_windows()
            still_open = [(h, w.get("title"), w.get("cls")) for h, w in new_wins if h in wins_end]
            restored = (len(still_open) == 0)
            try:
                ping = call({"op": "ping"}, timeout=3)
                ping_ok = bool(ping and ping.get("ok"))
            except Exception:
                ping_ok = False
            restored = bool(restored and ping_ok)
            ok = bool(safe and selected_correct and dialog_opened and restored)
            row = {
                "arm": arm, "target": label, "instruction": instr, "phrase": phrase,
                "n_cands": len(cands), "model_top1_text": top_text,
                "model_top1_rect": rect, "click_point": [round(cx, 1), round(cy, 1)],
                "selected_correct": selected_correct, "safe_whitelist": safe, "clicked": clicked,
                "lexical2_top1_text": (lex_top.get("text") or "").strip(),
                "lexical2_correct": lex_correct,
                "dialog_opened": dialog_opened,
                "new_windows": [{"title": w.get("title"), "cls": w.get("cls"),
                                 "w": w.get("w"), "h": w.get("h")} for _, w in new_wins],
                "restored": restored, "restore_leftover": still_open, "ping_ok": ping_ok,
                "closed_loop_success": ok,
            }
            trials.append(row)
            print(f"[{arm}:{label}] top={top_text!r} sel={selected_correct} safe={safe} "
                  f"lex={row['lexical2_top1_text']!r} opened={dialog_opened} "
                  f"newwin={[(w.get('title'), w.get('cls')) for _, w in new_wins]} "
                  f"restored={restored} OK={ok}", flush=True)
            if not restored:
                print("[abort] restoration failed; stopping remaining trials", flush=True)
                break
        if trials and not trials[-1]["restored"]:
            break

    def rate(arm):
        rs = [r for r in trials if r["arm"] == arm]
        n = len(rs)
        return {
            "n": n,
            "closed_loop_success": round(sum(1 for r in rs if r["closed_loop_success"]) / max(n, 1), 4),
            "selection_correct": round(sum(1 for r in rs if r["selected_correct"]) / max(n, 1), 4),
            "dialog_opened": round(sum(1 for r in rs if r["dialog_opened"]) / max(n, 1), 4),
            "restored": round(sum(1 for r in rs if r["restored"]) / max(n, 1), 4),
            "lexical2_correct": round(sum(1 for r in rs if r["lexical2_correct"]) / max(n, 1), 4),
            "blocked_safety": sum(1 for r in rs if not r["safe_whitelist"]),
            "success_count": sum(1 for r in rs if r["closed_loop_success"]),
        }

    a = rate("exact")
    p = rate("paraphrase")
    exact_strong = a["success_count"] >= 9
    exact_pass = a["success_count"] >= 8
    para_strong = p["success_count"] >= 8
    para_partial = p["success_count"] >= 5
    if exact_strong and para_strong:
        verdict = "strong"
    elif exact_pass and para_partial:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "meta": {
            "tasks": [t[0] for t in TASKS],
            "n_train_rows": n_train_rows, "n_train_variants": n_variants,
            "model_params": 7745, "seconds": round(time.time() - t_all, 1),
            "base_candidates": len(base_pool),
            "note": "train on old 68 recallable + fanout 175 with 4 instruction variants + cleaned candidate text; "
                    "live eval on new 10 safe dialog controls x exact/paraphrase; no live labels in training; "
                    "verify new visible top-level dialog then close via WM_CLOSE/Esc/bridge close_dialogs",
        },
        "exact": a, "paraphrase": p, "verdict": verdict,
        "exact_pass_ge_8": exact_pass, "exact_strong_ge_9": exact_strong,
        "paraphrase_partial_ge_5": para_partial, "paraphrase_strong_ge_8": para_strong,
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary exact]", json.dumps(a, ensure_ascii=False), flush=True)
    print("[summary paraphrase]", json.dumps(p, ensure_ascii=False), flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
