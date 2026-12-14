"""One-command re-capture for a 30-label line, with the geometry gate built in.

The M59/M60/M61b chain showed the old 30-label data was captured with the last row clipped by the 440px canvas.
This driver captures the training and eval sets with identical flags, verifies every layout's widget span stays
inside the canvas, and writes screenshots plus split files into the repo.

    python experiments/computer_use/capture_distinct30.py                    # distinct30 -> tk_distinct2/eval_distinct2
    python experiments/computer_use/capture_distinct30.py --labelset wide --tag wide2

Sets (same seeds for either vocabulary):
  training  seeds 500-510 (9 train + 509/510 held-out)
  eval      seeds 600-611 (12 layouts)
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = str(ROOT / "artifacts/audit_env/Scripts/python.exe")
COLLECT = str(ROOT / "experiments/computer_use/m2_loop_tk.py")
TMP = Path(r"C:\Users\gf191\AppData\Local\Temp\opencode")
CANVAS_H = 440



def _by_shot(rows):
    out = {}
    for r in rows:
        out.setdefault(r["screenshot"], []).append(r)
    return out


def flags(args):
    return ["--labelset", args.labelset, "--grid", args.grid, "--widgets", "radio",
            "--font", str(args.font), "--jitter", str(args.jitter), "--pos", "120,120"]


def capture(seed, out_json, args):
    cmd = [PY, COLLECT, "--collect", str(out_json), "--seed", str(seed)] + flags(args)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not Path(out_json).exists():
        print(f"  seed {seed}: FAILED rc={r.returncode}")
        print("  " + (r.stdout or "")[-300:].replace("\n", " "))
        return None
    return json.loads(Path(out_json).read_text(encoding="utf-8"))


def run_set(name, seeds, out_dir, args):
    out_dir.mkdir(parents=True, exist_ok=True)
    rows_all = []
    worst = 0
    for seed in seeds:
        rows = capture(seed, TMP / f"cap_{name}_{seed}.json", args)
        if rows is None:
            return None
        tops = [r["meta"]["rect"][1] for r in rows]
        bots = [r["meta"]["rect"][1] + r["meta"]["rect"][3] for r in rows]
        span = max(bots) - min(tops)
        worst = max(worst, span)
        dst = out_dir / f"{name}_{seed}.png"
        shutil.copyfile(rows[0]["screenshot"], dst)
        for row in rows:
            row["screenshot"] = str(dst)
            row["meta"]["task"] = f"{name}{seed}"
            row["id"] = f"{name}:{seed}:{row['id'].split(':')[-1]}"
        rows_all.extend(rows)
        print(f"  seed {seed}: {len(rows)} rows  span={span}  {'OK' if span <= CANVAS_H else 'CLIPPED'}")

    (out_dir / "demo.json").write_text(json.dumps(rows_all, ensure_ascii=False, indent=1), encoding="utf-8")

    # geometry guards: span inside the canvas, no overlapping boxes, targets inside the crop
    worst_overlap = 0
    ny_lo, ny_hi = 9.0, -9.0
    for shot, rs in _by_shot(rows_all).items():
        ys = [(r["params"]["x"], r["params"]["y"]) for r in rs if "params" in r]
        for i in range(len(ys)):
            for j in range(i + 1, len(ys)):
                if abs(ys[i][0] - ys[j][0]) < 120 and abs(ys[i][1] - ys[j][1]) < 48:
                    worst_overlap += 1
        yy0 = min(r["meta"]["rect"][1] for r in rs)
        yy1 = max(r["meta"]["rect"][1] + r["meta"]["rect"][3] for r in rs)
        oy = (yy0 + yy1) / 2 - 508 / 2
        for r in rs:
            ny = (r["params"]["y"] - oy) / 508
            ny_lo, ny_hi = min(ny_lo, ny), max(ny_hi, ny)
    print(f"[{name}] overlaps={worst_overlap}  ny {ny_lo:.2f}..{ny_hi:.2f}")
    if worst_overlap or ny_lo < 0 or ny_hi > 1:
        print(f"[FAIL] {name}: layout geometry unusable (overlaps or targets outside the crop)")
        return None

    layouts = sorted({r["meta"]["task"] for r in rows_all})
    if name.startswith("eval"):
        split_doc = {"train": [], "val": layouts}
    else:
        held = [x for x in layouts if x.endswith("509") or x.endswith("510")]
        split_doc = {"train": [x for x in layouts if x not in held], "val": held}
    split_path = ROOT / "results/computer_use" / f"{name}_splits.json"
    split_path.write_text(json.dumps(split_doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{name}] {len(rows_all)} rows -> {out_dir / 'demo.json'}")
    print(f"[{name}] splits -> {split_path.name}: train={len(split_doc['train'])} val={len(split_doc['val'])}")
    return rows_all, worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labelset", default="distinct30", help="distinct30 (default) or wide")
    ap.add_argument("--grid", default="6x5")
    ap.add_argument("--font", type=int, default=9)
    ap.add_argument("--jitter", type=int, default=30)
    ap.add_argument("--tag", default="distinct2", help="dataset suffix: distinct2 or wide2")
    ap.add_argument("--dry", action="store_true", help="one layout only, to verify the plumbing")
    args = ap.parse_args()

    base = ROOT / "artifacts/computer_use_inloop"
    sets = [(f"tk_{args.tag}", list(range(500, 511)), base / f"tk_{args.tag}"),
            (f"eval_{args.tag}", list(range(600, 612)), base / f"eval_{args.tag}")]
    if args.dry:
        sets = [(f"dry_{args.tag}", [500], TMP / f"dry_{args.tag}")]

    for name, seeds, out in sets:
        print(f"== {name}: {len(seeds)} layouts, labelset={args.labelset}")
        got = run_set(name, seeds, out, args)
        if got is None:
            return 1
        rows, worst = got
        if worst > CANVAS_H:
            print(f"[FAIL] {name}: worst span {worst} exceeds the {CANVAS_H}px canvas - do not train on this")
            return 1

    print("\nVERDICT: PASS - all layouts inside the canvas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
