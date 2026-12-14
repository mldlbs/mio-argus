"""Per-row failure report for an offline eval: the number M62's decision actually needs.

    python experiments/computer_use/report_rows.py --dataset tk_distinct --eval results/computer_use/m66_all_eval.json
    python experiments/computer_use/report_rows.py --dataset tk_distinct2 --eval results/computer_use/m62_eval.json \
        --crop 161,227,1072,508

Rows are ranked by the target's y within each screenshot, so "row 0" is the top row of the grid.
"""
import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "artifacts/computer_use_inloop"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, help="dataset folder name under artifacts/computer_use_inloop")
    ap.add_argument("--eval", required=True, dest="eval_json", help="offline eval json with a rows list")
    ap.add_argument("--crop", default="161,227,1072,508")
    ap.add_argument("--thr", type=float, default=25.6)
    args = ap.parse_args()

    demo = json.loads((BASE / args.dataset / "demo.json").read_text(encoding="utf-8"))
    ev = json.loads(Path(args.eval_json).read_text(encoding="utf-8"))
    cw, ch = (int(v) for v in args.crop.split(",")[2:])

    by_shot = defaultdict(list)
    for r in demo:
        by_shot[r["screenshot"]].append(r)

    # cluster each screenshot's targets into grid rows (gaps > 40px start a new row)
    rank = {}
    for shot, rs in by_shot.items():
        ys = sorted({r["params"]["y"] for r in rs})
        bounds, start = [], 0
        for i in range(1, len(ys)):
            if ys[i] - ys[i - 1] > 40:
                bounds.append((start, i - 1))
                start = i
        bounds.append((start, len(ys) - 1))
        row_of = {}
        for idx, (a, b) in enumerate(bounds):
            for j in range(a, b + 1):
                row_of[ys[j]] = idx
        for r in rs:
            y = min(ys, key=lambda v: abs(v - r["params"]["y"]))
            rank[r["id"]] = row_of[y]

    rows = [r for r in ev.get("rows", []) if r[1] is not None]
    if not rows:
        print("eval json has no per-row predictions")
        return 1

    ok = sum(1 for r in rows if math.hypot(r[1] - r[3], r[2] - r[4]) <= args.thr)
    print(f"{args.dataset}: n={len(rows)} hit@26px={ok/len(rows):.3f}")

    agg = defaultdict(lambda: [0, 0])
    for rid, px, py, tx, ty in rows:
        k = rank.get(rid)
        if k is None:
            continue
        agg[k][1] += 1
        if math.hypot(px - tx, py - ty) > args.thr:
            agg[k][0] += 1

    print(f"{'row':>4}{'fails':>8}{'n':>5}{'rate':>8}")
    for k in sorted(agg):
        bad, n = agg[k]
        print(f"{k:>4}{bad:>8}{n:>5}{100*bad/n:>7.0f}%")

    bottom = {k: v for k, v in agg.items() if k >= max(agg) - 1}
    bb = sum(v[0] for v in bottom.values())
    bn = sum(v[1] for v in bottom.values())
    print(f"\nbottom-two rows: {bb}/{bn} fail = {100*bb/max(1,bn):.0f}%   "
          f"(M62 prediction: <15%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
