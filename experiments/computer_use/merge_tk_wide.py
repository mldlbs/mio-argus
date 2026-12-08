"""Merge the 30-label collections across window offsets into one training set (M3-k).

Inputs (artifacts/computer_use_inloop/tk_wide/):
  demo_<seed>.json          nominal +120+120 collection
  demo_<seed>_p240.json     +240+240
  demo_<seed>_p600.json     +600+300
Output:
  demo_merged.json          all train rows from every offset + val rows (nominal only)
  m3k_splits.json           train / val layout lists

Usage: python experiments/computer_use/merge_tk_wide.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "artifacts/computer_use_inloop/tk_wide"
TRAIN_SEEDS = list(range(500, 509))
VAL_SEEDS = [509, 510]


def load(seed, suffix=""):
    p = SRC / f"demo_{seed}{suffix}.json"
    if not p.exists():
        return None
    return json.load(open(p, encoding="utf-8"))


def main():
    rows, counts = [], {}
    for suffix, tag in (("", "nominal"), ("_p240", "p240"), ("_p360", "p360"),
                        ("_p480", "p480"), ("_p600", "p600")):
        n = 0
        for s in TRAIN_SEEDS:
            part = load(s, suffix)
            if not part:
                continue
            for r in part:
                r["id"] = f"seed{s}{suffix}:{r['id']}"
                r["meta"]["task"] = f"seed{s}"
                r["meta"]["split"] = "train"
                r["meta"]["offset"] = tag
                rows.append(r)
                n += 1
        counts[tag] = n
    for s in VAL_SEEDS:
        part = load(s, "")
        if not part:
            continue
        for r in part:
            r["id"] = f"seed{s}:{r['id']}"
            r["meta"]["task"] = f"seed{s}"
            r["meta"]["split"] = "val"
            r["meta"]["offset"] = "nominal"
            rows.append(r)

    out = SRC / "demo_merged.json"
    json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"train": [f"seed{s}" for s in TRAIN_SEEDS],
               "val": [f"seed{s}" for s in VAL_SEEDS]},
              open(ROOT / "results/computer_use/m3k_splits.json", "w", encoding="utf-8"), indent=1)
    tr = sum(1 for r in rows if r["meta"]["split"] == "train")
    print(f"per-offset train pairs: {counts}")
    print(f"merged: train={tr} val={len(rows) - tr} -> {out}")


if __name__ == "__main__":
    main()
