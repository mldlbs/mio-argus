"""Recompute the compounding claim: task success should equal per-step accuracy ** actual horizon.

Run any time (no GPU, no desktop). It reads only recorded json, so anyone can reproduce the claim in the docs.

  python experiments/paper/compound_check.py
"""
import glob
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def rows_of(run):
    return [s for row in run["rows"] for s in row["steps"]]


def main():
    files = sorted(glob.glob(str(ROOT / "results/computer_use/*online*.json"))) + \
        sorted(glob.glob(str(ROOT / "results/computer_use/m1*.json"))) + \
        sorted(glob.glob(str(ROOT / "results/computer_use/m2*.json")))
    seen, out = set(), []
    for f in files:
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        runs = d.get("runs") if isinstance(d, dict) else None
        if not isinstance(runs, list):
            continue
        for r in runs:
            if "rows" not in r or not r["rows"]:
                continue
            seqs = [row.get("seq") or [] for row in r["rows"]]
            Hs = [len(s) for s in seqs if s]
            if not Hs:
                continue
            H = max(set(Hs), key=Hs.count)          # actual horizon, not the requested one
            steps = rows_of(r)
            if not steps:
                continue
            p = sum(1 for s in steps if s["ok"]) / len(steps)
            measured = r["success"] / max(r["trials"], 1)
            pred = p ** H
            key = (Path(f).name, r.get("policy"), r.get("horizon"), r.get("trials"), round(p, 4))
            if key in seen:
                continue
            seen.add(key)
            out.append((Path(f).name, r.get("policy") or "-", r.get("horizon"), len(steps),
                        H, p, pred, measured, measured - pred))

    print(f"{'file':<26}{'policy':<8}{'reqH':>5}{'steps':>7}{'actH':>5}"
          f"{'per-step':>10}{'pred':>8}{'measured':>10}{'diff':>8}")
    for name, pol, req, n, H, p, pred, meas, diff in sorted(out, key=lambda x: (x[0], x[2] or 0)):
        print(f"{name[:25]:<26}{pol:<8}{req or 0:>5}{n:>7}{H:>5}"
              f"{100 * p:>9.1f}%{100 * pred:>7.1f}%{100 * meas:>9.1f}%{100 * diff:>+7.1f}pt")

    if out:
        md = sum(abs(o[8]) for o in out) / len(out)
        print(f"\nmean |predicted - measured| = {100 * md:.1f}pt over {len(out)} runs")


if __name__ == "__main__":
    main()
