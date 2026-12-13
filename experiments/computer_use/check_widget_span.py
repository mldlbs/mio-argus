"""Gate: every synthetic-app layout must keep its widgets inside the canvas and non-overlapping.

Two defects found the hard way (M58, M59):
  * 10x3 at 98px column pitch -> adjacent buttons overlap by up to 47px
  * 6x5 at jitter 60 -> last row reaches y=452 on a 440px canvas and gets clipped

This script launches the app for a set of seeds, reads the published button centres, and fails loudly if the span
exceeds the canvas or if two boxes overlap. Run before any capture.

    python experiments/computer_use/check_widget_span.py --grid 6x5 --labelset distinct30 --font 9 --jitter 30
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "experiments/computer_use/m2_app.py"
STATE = ROOT / "artifacts/computer_use_inloop/_span_state.json"
CANVAS_W, CANVAS_H = 980, 440
BOX_W, BOX_H = 120, 48


def read_buttons(seed, extra, timeout=20):
    STATE.write_text("{}", encoding="utf-8")
    cmd = [sys.executable, str(APP), str(STATE), "--seed", str(seed), "--quiet-header"] + extra
    proc = subprocess.Popen(cmd)
    t0 = time.time()
    data = {}
    while time.time() - t0 < timeout:
        time.sleep(0.2)
        try:
            data = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            continue
        if data.get("buttons"):
            break
    proc.terminate()
    return data.get("buttons", {})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", default="6x5")
    ap.add_argument("--labelset", default="distinct30")
    ap.add_argument("--font", type=int, default=9)
    ap.add_argument("--jitter", type=int, default=30)
    ap.add_argument("--seeds", default="500,505,600,611,1500,1519")
    args = ap.parse_args()

    extra = ["--labelset", args.labelset, "--grid", args.grid, "--widgets", "radio",
             "--font", str(args.font)]
    if args.jitter >= 0:
        extra += ["--jitter", str(args.jitter)]

    worst_span = 0
    overlaps = 0
    for seed in [int(s) for s in args.seeds.split(",")]:
        btns = read_buttons(seed, extra)
        if not btns:
            print(f"seed {seed}: NO BUTTONS")
            return 1
        xs = [v[0] for v in btns.values()]
        ys = [v[1] for v in btns.values()]
        span_y = (max(ys) + BOX_H // 2) - (min(ys) - BOX_H // 2)
        span_x = (max(xs) + BOX_W // 2) - (min(xs) - BOX_W // 2)
        worst_span = max(worst_span, span_y)

        pts = list(btns.values())
        bad = 0
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = abs(pts[i][0] - pts[j][0])
                dy = abs(pts[i][1] - pts[j][1])
                if dx < BOX_W and dy < BOX_H:
                    bad += 1
        overlaps += bad
        flag = "OK" if (span_y <= CANVAS_H and span_x <= CANVAS_W and bad == 0) else "FAIL"
        print(f"seed {seed}: n={len(btns)} span_y={span_y} span_x={span_x} overlaps={bad}  {flag}")

    ok = worst_span <= CANVAS_H and overlaps == 0
    print(f"\nworst span_y={worst_span} (canvas {CANVAS_H}) | total overlapping pairs={overlaps}")
    print("VERDICT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
