"""One-command re-capture for the 30-label line, with the geometry gate built in.

The M59/M60/M61b chain showed the old 30-label data was captured with the last row clipped by the 440px canvas.
This driver captures both sets with identical flags, verifies every layout's widget span stays inside the canvas,
and writes screenshots into the repo so the datasets stay self-contained.

    python experiments/computer_use/capture_distinct30.py [--dry]

Sets:
  training  seeds 500-508 (9 layouts) + 509/510 held-out -> artifacts/computer_use_inloop/tk_distinct2/
  eval      seeds 600-611 (12 layouts)                   -> artifacts/computer_use_inloop/eval_distinct2/
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = str(ROOT / "artifacts/audit_env/Scripts/python.exe")
COLLECT = str(ROOT / "experiments/computer_use/m2_loop_tk.py")
TMP = Path(r"C:\Users\gf191\AppData\Local\Temp\opencode")
CANVAS_H = 440
BOX_H = 48

FLAGS = ["--labelset", "distinct30", "--grid", "6x5", "--widgets", "radio",
         "--font", "9", "--jitter", "30", "--pos", "120,120"]


def capture(seed, out_json):
    cmd = [PY, COLLECT, "--collect", str(out_json), "--seed", str(seed)] + FLAGS
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not Path(out_json).exists():
        print(f"  seed {seed}: FAILED rc={r.returncode}")
        print("  " + (r.stdout or "")[-300:].replace("\n", " "))
        return None
    return json.loads(Path(out_json).read_text(encoding="utf-8"))


def run_set(name, seeds, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    rows_all = []
    worst = 0
    for seed in seeds:
        rows = capture(seed, TMP / f"cap_{name}_{seed}.json")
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
        status = "OK" if span <= CANVAS_H else "CLIPPED"
        print(f"  seed {seed}: {len(rows)} rows  span={span}  {status}")
    (out_dir / "demo.json").write_text(json.dumps(rows_all, ensure_ascii=False, indent=1), encoding="utf-8")

    # splits: eval sets hold everything in val; the training set keeps 509/510 as held-out
    layouts = sorted({r["meta"]["task"] for r in rows_all})
    if name.startswith("eval"):
        split_doc = {"train": [], "val": layouts}
    else:
        held = [x for x in layouts if x.endswith("509") or x.endswith("510")]
        split_doc = {"train": [x for x in layouts if x not in held], "val": held}
    split_path = ROOT / "results/computer_use" / f"{name}_splits.json"
    split_path.write_text(json.dumps(split_doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{name}] splits -> {split_path.name}: train={len(split_doc['train'])} val={len(split_doc['val'])}")
    print(f"[{name}] {len(rows_all)} rows -> {out_dir / 'demo.json'}  worst span={worst}")
    return rows_all, worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="one layout only, to verify the plumbing")
    args = ap.parse_args()

    base = ROOT / "artifacts/computer_use_inloop"
    sets = [("tk_distinct2", list(range(500, 511)), base / "tk_distinct2"),
            ("eval_distinct2", list(range(600, 612)), base / "eval_distinct2")]
    if args.dry:
        sets = [("dry", [500], TMP / "dry_distinct2")]

    for name, seeds, out in sets:
        print(f"== {name}: {len(seeds)} layouts")
        got = run_set(name, seeds, out)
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
