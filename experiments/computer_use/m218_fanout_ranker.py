"""M218: environment-feedback candidate ranking on the new QGIS fanout set.

Prereg: results/paper/M218_PREREG.md
- New held-out set: artifacts/computer_use_inloop/fanout/20261216_214101/demo.json
  (175 rows / 14 screenshots, specific accessible names).
- Candidate pool per screenshot = rows sharing that screenshot; candidate text/type
  parsed from the instruction, rect from meta.rect -> screen xywh.
- Train the M201 feature-based small ranker ONLY on old cand_manifest.json recallable rows,
  evaluate once on the 175 new rows. Report learned ranker, lexical, lexical2 and exact-label
  baselines plus per-kind breakdown.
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

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402

import candidate_bench as cb  # noqa: E402
import m201_candidate_ranker as M1  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
FANOUT = ART / "fanout/20261216_214101/demo.json"
OLD_MANIFEST = ART / "cand_manifest.json"
OUT = ROOT / "results/computer_use/m218_fanout_ranker.json"
PAT = re.compile(r"^Click the '(.+)' (menuitem|menu|button|checkbox|edit)$")


def kind_of_role(role):
    if role in ("menu", "menuitem"):
        return "MenuItem"
    if role == "button":
        return "Button"
    if role == "checkbox":
        return "CheckBox"
    if role == "edit":
        return "Edit"
    return "Widget"


def build_new_manifest():
    raw = json.load(open(FANOUT, encoding="utf-8"))
    by_shot = collections.defaultdict(list)
    for i, r in enumerate(raw):
        m = PAT.match(r["instruction"])
        if not m:
            raise ValueError(f"unparsed instruction: {r['instruction']!r}")
        name, role = m.group(1), m.group(2)
        L, T, R, B = [float(v) for v in r["meta"]["rect"]]
        by_shot[r["screenshot"]].append({
            "raw_idx": i, "id": r["id"], "screenshot": r["screenshot"],
            "instruction": r["instruction"], "name": name, "role": role,
            "rect_xyxy": [L, T, R, B],
            "cand": {
                "text": name, "rect": [L, T, R - L, B - T],
                "cls": kind_of_role(role), "path": "", "enabled": True,
                "kind": "uia", "control_type": kind_of_role(role),
                "shortcut": "", "objectName": "",
            },
        })
    rows = []
    ambiguous = 0
    for shot, items in sorted(by_shot.items(), key=lambda kv: kv[0]):
        cands = [it["cand"] for it in items]
        for idx, it in enumerate(items):
            # label is own candidate index; check if another candidate rect contains its center
            L, T, R, B = it["rect_xyxy"]
            cx, cy = (L + R) / 2.0, (T + B) / 2.0
            hits = []
            for j, c in enumerate(cands):
                x, y, w, h = c["rect"]
                if x <= cx <= x + w and y <= cy <= y + h:
                    hits.append(j)
            if hits != [idx]:
                ambiguous += 1
            rows.append({
                "id": it["id"], "image": shot, "screen": [2560, 1440],
                "instruction": it["instruction"], "rect_full": it["rect_xyxy"],
                "affordances": cands, "label_idx": idx,
                "role": it["role"], "group": Path(shot).stem,
                "ambig_center": hits != [idx],
            })
    rows.sort(key=lambda r: r["id"])
    man = {"n": len(rows), "source": str(FANOUT), "rows": rows}
    return man, len(by_shot), ambiguous


def featurize(man, idf):
    out = []
    for r in man["rows"]:
        cands = cb.dedupe(r.get("affordances") or [], r.get("screen")) if "affordances" in r else []
        # dedupe checks usable/area; for fanout candidates all tiny so length preserved
        if len(cands) != len(r["affordances"]):
            # map dedupe by exact candidate order (text+rect should be unique within a shot)
            cands = r["affordances"]
        lab = cb.label_index(r, cands)
        instr = r.get("instruction") or ""
        phrase = M1.phrase_of_instruction(instr)
        itoks = set(cb.toks(instr))
        role = cb.role_of(instr)
        W, H = (r.get("screen") or [2560, 1440])[:2]
        tot = sum(idf.get(t, 0.0) for t in itoks)
        X = np.asarray([M1.feats(a, r, instr, phrase, itoks, tot, idf, role, W, H)
                        for a in cands], dtype=np.float32)
        out.append({"id": r["id"], "instruction": instr, "role": r.get("role"),
                    "group": r.get("group"), "cands": cands, "label": lab,
                    "X": X, "label_exact_idx": r.get("label_idx")})
    return out


def exact_scores(instr, cands):
    phrase = M1.phrase_of_instruction(instr)
    return [1.0 if (a.get("text") or "").lower().strip() == phrase else 0.0 for a in cands]


def exact_role_scores(instr, cands):
    role = cb.role_of(instr)
    idx = [i for i, a in enumerate(cands) if cb.role_match(a, role)]
    if not idx:
        idx = list(range(len(cands)))
    phrase = M1.phrase_of_instruction(instr)
    sc = [0.0] * len(cands)
    for i in idx:
        if (cands[i].get("text") or "").lower().strip() == phrase:
            sc[i] = 1.0
    return sc


def summarize(ms, key="top1"):
    n = len(ms)
    return {
        "n": n,
        "top1": round(sum(1 for m in ms if m["top1"]) / max(n, 1), 4),
        "top3": round(sum(1 for m in ms if m["top3"]) / max(n, 1), 4),
        "mrr": round(sum(m["rr"] for m in ms) / max(n, 1), 4),
    }


def main():
    t0 = time.time()
    torch.manual_seed(20261216)
    np.random.seed(20261216)

    new_man, n_shots, ambig = build_new_manifest()
    print(f"[new] rows={len(new_man['rows'])} shots={n_shots} ambig_center_rows={ambig}", flush=True)

    old_man = json.load(open(OLD_MANIFEST, encoding="utf-8"))
    idf_old = cb.idf_map(old_man, "affordances")
    idf_new = cb.idf_map(new_man, "affordances")
    old_rows = featurize(old_man, idf_old)
    old_rec = [r for r in old_rows if r["label"] is not None and r["X"].size > 0]
    print(f"[old] rows={len(old_rows)} recallable={len(old_rec)} dim={old_rec[0]['X'].shape[1]}", flush=True)
    new_rows = featurize(new_man, idf_new)
    new_rec = [r for r in new_rows if r["label"] is not None and r["X"].size > 0]
    # preserve mapping of group/role from raw rows
    by_id = {r["id"]: r for r in new_man["rows"]}
    for r in new_rows:
        raw = by_id[r["id"]]
        r["role"] = raw["role"]
        r["group"] = raw["group"]
    print(f"[new] recallable={len(new_rec)}/{len(new_rows)}", flush=True)

    # standardize on old train candidates only
    cat = np.concatenate([r["X"] for r in old_rec], axis=0)
    mu = cat.mean(axis=0)
    sd = cat.std(axis=0) + 1e-6
    dim = cat.shape[1]
    model = M1.Ranker(dim, 64)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    model.train()
    for ep in range(80):
        opt.zero_grad()
        losses = []
        for r in old_rec:
            X = torch.tensor((r["X"] - mu) / sd, dtype=torch.float32)
            logits = model(X)
            losses.append(nn.functional.cross_entropy(logits.unsqueeze(0), torch.tensor([r["label"]])))
        loss = torch.stack(losses).mean()
        loss.backward()
        opt.step()
    model.eval()
    print(f"[train] old_rec={len(old_rec)} dim={dim} params={n_params} final_loss={float(loss):.4f}", flush=True)

    methods = {"model": [], "lexical": [], "lexical2": [], "exact": [], "exact_role": []}
    per_row = []
    with torch.no_grad():
        for r in new_rec:
            cands = r["cands"]
            X = torch.tensor((r["X"] - mu) / sd, dtype=torch.float32)
            m_scores = model(X).numpy().tolist()
            scores = {
                "model": m_scores,
                "lexical": cb.lexical_scores(r["instruction"], cands, idf_new),
                "lexical2": cb.rank_lexical2(r["instruction"], cands, idf_new),
                "exact": exact_scores(r["instruction"], cands),
                "exact_role": exact_role_scores(r["instruction"], cands),
            }
            row_res = {"id": r["id"], "instruction": r["instruction"],
                       "role": r["role"], "group": r["group"], "n_cands": len(cands)}
            for name, sc in scores.items():
                m = cb.rank_metrics(sc, r["label"])
                methods[name].append(m)
                row_res[name] = {"top1": m["top1"], "top3": m["top3"],
                                 "rr": m["rr"], "rank": m["rank"]}
            # predicted candidate for error analysis
            pred_idx = max(range(len(cands)), key=lambda i: m_scores[i])
            row_res["pred_text"] = cands[pred_idx].get("text")
            row_res["target_text"] = cands[r["label"]].get("text")
            row_res["pred_rect"] = cands[pred_idx].get("rect")
            row_res["target_rect"] = cands[r["label"]].get("rect")
            per_row.append(row_res)

    summary = {name: summarize(ms) for name, ms in methods.items()}
    by_role = {}
    for role in sorted({r["role"] for r in per_row}):
        rs = [r for r in per_row if r["role"] == role]
        by_role[role] = {"n": len(rs)}
        for name in methods:
            by_role[role][name] = round(sum(1 for r in rs if r[name]["top1"]) / len(rs), 4)
    by_group = {}
    for grp in sorted({r["group"] for r in per_row}):
        rs = [r for r in per_row if r["group"] == grp]
        by_group[grp] = {"n": len(rs),
                         "model_top1": round(sum(1 for r in rs if r["model"]["top1"]) / len(rs), 4),
                         "exact_top1": round(sum(1 for r in rs if r["exact"]["top1"]) / len(rs), 4)}

    model_top1 = summary["model"]["top1"]
    exact_top1 = summary["exact"]["top1"]
    verdict = "strong" if model_top1 >= 0.90 else ("partial" if model_top1 >= 0.75 else "fail")
    only_exact = bool(exact_top1 >= 0.95 and model_top1 < 0.90)
    res = {
        "meta": {
            "fanout": str(FANOUT), "new_rows": len(new_man["rows"]),
            "new_images": n_shots, "ambig_center_rows": ambig,
            "old_manifest": str(OLD_MANIFEST), "old_rows": len(old_rows),
            "old_recallable": len(old_rec), "dim": int(dim), "hidden": 64,
            "epochs": 80, "lr": 1e-3, "wd": 1e-4, "seed": 20261216,
            "params": int(n_params), "seconds": round(time.time() - t0, 2),
            "note": "candidate pool per screenshot built from fanout rows (UIA accessible name/type/rect); "
                    "fanout labels never used for training/selection; lexical/exact baselines use same pool",
        },
        "summary": summary,
        "by_role": by_role,
        "by_group": by_group,
        "verdict": verdict,
        "strong_ge_90": bool(model_top1 >= 0.90),
        "partial_75_90": bool(0.75 <= model_top1 < 0.90),
        "fail_lt_75": bool(model_top1 < 0.75),
        "only_exact_label_works": only_exact,
        "old_audit_reference_top1": 69.1,
        "per_row": per_row,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[by_role]", json.dumps(by_role, ensure_ascii=False), flush=True)
    print("[verdict]", verdict, "only_exact", only_exact, "seconds", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
