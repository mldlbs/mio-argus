"""Instrument check: does the crop box actually contain every click target?

Why this exists
---------------
All 30-label runs trained and evaluated through `--crop "120,120,1000,520"`, but the
30-button grid is 1021x459 — the right column and bottom row fell outside the box.
At eval the model is fed exactly that crop, so those trials were unanswerable by
construction (`M3S_CROP_AUDIT.md`).

This script makes that failure mode impossible to miss next time: it reports, for a
dataset and a crop, how many click targets fall outside the box, which labels are
affected, and whether the normalised loc-token coordinates stay inside 0..999.

Usage
-----
    python experiments/computer_use/check_crop_fit.py \
        --data artifacts/computer_use_inloop/tk_wide/demo_merged.json \
        --crop 120,120,1000,520

Exit code 1 if any target is outside the crop (so it can gate a training run).
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path


def load(path):
    rows = json.load(open(path, encoding="utf-8"))
    # rows produced from multiple window positions carry meta.offset; the crop is in
    # screen coords, so every offset must be checked unless the caller filters.
    return rows


def label_of(row):
    ins = row.get("instruction", "")
    if "'" in ins:
        return ins.split("'")[1]
    return ins


def check(rows, crop, offset="nominal", verbose=True):
    x, y, w, h = crop
    x1, y1 = x + w, y + h
    picked = [r for r in rows if r["meta"].get("offset", "nominal") == offset]

    per_label = defaultdict(lambda: [0, 0])   # label -> [inside, total]
    outside = []
    norm_out = 0
    for r in picked:
        rx, ry, rw, rh = r["meta"]["rect"]
        cx, cy = rx + rw / 2.0, ry + rh / 2.0
        inside = (x <= cx <= x1) and (y <= cy <= y1)
        per_label[label_of(r)][1] += 1
        per_label[label_of(r)][0] += int(inside)
        if not inside:
            outside.append(r["id"])
        nx = (rx - x) / w * 1000.0
        ny = (ry - y) / h * 1000.0
        if not (0 <= nx <= 1000 and 0 <= ny <= 1000):
            norm_out += 1

    total = len(picked)
    print(f"crop=({x},{y},{w},{h})  rows={total}  offset={offset}  labels={len(per_label)}")
    if total:
        print(f"  targets outside the crop: {len(outside)} ({100.0 * len(outside) / total:.0f}%)")
        print(f"  rows whose top-left normalises outside 0..999: {norm_out}")
    if verbose and outside:
        bad = {k: f"{v[0]}/{v[1]}" for k, v in sorted(per_label.items()) if v[0] < v[1]}
        shown = list(bad.items())[:8]
        print("  affected labels: " + ", ".join(f"{k} {v}" for k, v in shown)
              + (f" … (+{len(bad) - len(shown)} more)" if len(bad) > len(shown) else ""))
    return len(outside), total


def check_per_shot(rows, size, margin=24, verbose=True):
    """Same question for the --crop-follow recipe: crop each screenshot to its own grid centre."""
    cw, ch = size
    per = {}
    for r in rows:
        rx, ry, rw, rh = r["meta"]["rect"]
        a = per.setdefault(r["screenshot"], [rx, ry, rx + rw, ry + rh])
        a[0] = min(a[0], rx); a[1] = min(a[1], ry)
        a[2] = max(a[2], rx + rw); a[3] = max(a[3], ry + rh)

    boxes = {}
    for shot, a in per.items():
        cx, cy = (a[0] + a[2]) / 2.0, (a[1] + a[3]) / 2.0
        sw, sh = next(r["screen"] for r in rows if r["screenshot"] == shot)
        boxes[shot] = (max(0, min(int(round(cx - cw / 2.0)), sw - cw)),
                       max(0, min(int(round(cy - ch / 2.0)), sh - ch)), cw, ch)

    outside, norm_out, tight = 0, 0, []
    for r in rows:
        x, y, w, h = boxes[r["screenshot"]]
        rx, ry, rw, rh = r["meta"]["rect"]
        cx, cy = rx + rw / 2.0, ry + rh / 2.0
        if not (x <= cx <= x + w and y <= cy <= y + h):
            outside += 1
        for nx in ((rx - x) / w * 1000.0, (rx + rw - x) / w * 1000.0):
            if not 0 <= nx <= 1000:
                norm_out += 1
        for ny in ((ry - y) / h * 1000.0, (ry + rh - y) / h * 1000.0):
            if not 0 <= ny <= 1000:
                norm_out += 1
        tight.append(min(cx - x, cy - y, x + w - cx, y + h - cy))

    print(f"per-shot crop size=({cw},{ch})  screenshots={len(boxes)}  rows={len(rows)}")
    print(f"  targets outside their own crop: {outside}")
    print(f"  corner values outside 0..999:   {norm_out}")
    print(f"  smallest centre margin: {min(tight):.0f}px")
    if verbose:
        ox = sorted({b[0] for b in boxes.values()})
        oy = sorted({b[1] for b in boxes.values()})
        print(f"  origins: x {ox[0]}..{ox[-1]} ({len(ox)} distinct), "
              f"y {oy[0]}..{oy[-1]} ({len(oy)} distinct)")
    return outside, norm_out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, action="append",
                    help="dataset json; repeat to check several")
    ap.add_argument("--crop", help="x,y,w,h in screen coords (fixed-crop mode)")
    ap.add_argument("--per-shot", action="store_true",
                    help="check the --crop-follow recipe (one crop per screenshot)")
    ap.add_argument("--offset", default="nominal",
                    help="only rows with this meta.offset (default nominal)")
    ap.add_argument("--allow-outside", type=int, default=0,
                    help="tolerated number of targets outside the crop")
    args = ap.parse_args()

    if args.per_shot:
        if not args.crop:
            ap.error("--per-shot 需要 --crop 只用来给尺寸（w,h）")
        cw, ch = (int(v) for v in args.crop.split(",")[2:4])
        bad = 0
        for path in args.data:
            out, norm = check_per_shot(load(path), (cw, ch))
            bad += out + norm
            print()
        if bad > args.allow_outside:
            print(f"FIT: FAIL - {bad} labels fall outside their own crop")
            return 1
        print("FIT: OK - every screenshot's crop contains its own targets")
        return 0

    if not args.crop:
        ap.error("需要 --crop 或 --per-shot")
    crop = tuple(int(v) for v in args.crop.split(","))
    bad = 0
    for path in args.data:
        n_out, total = check(load(path), crop, args.offset)
        bad += n_out
        print()

    if bad > args.allow_outside:
        print(f"FIT: FAIL - {bad} targets outside the crop "
              f"(tolerance {args.allow_outside}); those trials cannot be answered")
        return 1
    print("FIT: OK - the crop contains every click target")
    return 0


if __name__ == "__main__":
    sys.exit(main())
