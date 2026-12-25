"""M589: Blender appearance-diversity pilot PREP + read-only validation (NO live collection, no Blender launch).
Validates hue-agnostic saturated detector equivalence with frozen M550 detector on existing Blender
seed60/61/62 frames, 5-color synthetic swatches, palette linear RGB, and seed63 20-task palette dry-run
for m589_blender_colordiverse_collect.py. Prereg: results/paper/M589_PREREG.md.
"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m544_phase1_collect_prep import APPS, gen_tasks  # noqa: E402
from m551_phase1_gimp_collect import generic_center as m550_center  # noqa: E402
from m589_blender_colordiverse_collect import PALETTE, color_for_task, hex_to_rgb01  # noqa: E402

OUT = ROOT / "results/computer_use/m589_blender_color_diverse_prep.json"
SWATCH_DIR = ROOT / "artifacts/computer_use/m5v/m589_swatches"
SOURCES = [
    "results/computer_use/m549_phase1_blender_collection.json",
    "results/computer_use/m570_blender_seed61_collection.json",
    "results/computer_use/m573_blender_seed62_collection.json",
]


def hue_agnostic_center(path):
    img = cv2.imread(str(path))
    if img is None:
        return None
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None
    cands = []
    for k in range(1, n):
        area = int(stats[k, cv2.CC_STAT_AREA])
        if area < 20:
            continue
        x, y, ww, hh = [int(stats[k, i]) for i in range(4)]
        touches = bool(x <= 0 or y <= 0 or x + ww >= w or y + hh >= h)
        cands.append((k, area, touches))
    if not cands:
        return None
    pool = [c for c in cands if not c[2]] or cands
    k = max(pool, key=lambda c: c[1])[0]
    return float(cents[k][0] / w)


def collect_existing_frames():
    paths = []
    for rel in SOURCES:
        p = ROOT / rel
        if not p.is_file():
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        for r in d.get("tasks", []):
            if not r.get("success"):
                continue
            for key in ["pre_png", "target_template_png", "noop_png", "undo_png", "last_post_png"]:
                if r.get(key):
                    paths.append(r[key])
            for s in r.get("steps", []):
                if s.get("post_png"):
                    paths.append(s["post_png"])
    seen = []
    for p in paths:
        if p not in seen:
            seen.append(p)
    return seen


def main():
    t0 = time.time()
    frames = collect_existing_frames()
    diffs = []
    none_ours = none_ref = 0
    for rel in frames:
        a = hue_agnostic_center(ROOT / rel)
        b = m550_center(ROOT / rel)
        if a is None:
            none_ours += 1
        if b is None:
            none_ref += 1
        if a is None or b is None:
            if (a is None) != (b is None):
                diffs.append(abs((a or 0.0) - (b or 0.0)))
            continue
        diffs.append(abs(a - b))
    equiv = {
        "n_existing_blender_frames": len(frames),
        "none_ours": none_ours, "none_ref": none_ref,
        "max_abs_diff": max(diffs) if diffs else 0.0,
        "n_diff_gt_1e9": sum(1 for x in diffs if x > 1e-9),
        "passed": bool(len(frames) > 0 and none_ours == none_ref and (not diffs or max(diffs) <= 1e-9)),
    }

    SWATCH_DIR.mkdir(parents=True, exist_ok=True)
    swatch_rows = []
    for i, hexc in enumerate(PALETTE):
        rgb = tuple(int(hexc[j:j + 2], 16) for j in (1, 3, 5))
        img = np.full((248, 392, 3), 255, dtype=np.uint8)
        cv2.circle(img, (300, 190), 40, (128, 128, 128), -1)
        cv2.circle(img, (300, 190), 40, (40, 40, 40), 2)
        x0, x1, y0, y1 = 90, 210, 70, 170
        img[y0:y1, x0:x1] = rgb[::-1]
        p = SWATCH_DIR / f"swatch_{i}_{hexc[1:]}.png"
        cv2.imwrite(str(p), img)
        c = hue_agnostic_center(p)
        expected = ((x0 + (x1 - 1)) / 2.0) / 392.0
        err = None if c is None else abs(c - expected)
        swatch_rows.append({"hex": hexc, "rgb": list(rgb), "center": None if c is None else round(c, 6),
                            "expected": round(expected, 6),
                            "err": None if err is None else round(err, 6),
                            "passed": bool(err is not None and err <= 0.002)})
    swatch_ok = all(x["passed"] for x in swatch_rows)

    app = [a for a in APPS if a["name"] == "blender_v1"][0]
    tasks = gen_tasks(app, 63, 20)
    plan = [{"task": t["task"], "start_x": t["start_x"], "target_x": t["target_x"],
             "color": color_for_task(t["task"]), "linear_rgb": hex_to_rgb01(color_for_task(t["task"]))}
            for t in tasks]
    per_color = {c: sum(1 for x in plan if x["color"] == c) for c in PALETTE}
    valid_pos = all(float(app["target_bounds"][0]) <= t["target_x"] <= float(app["target_bounds"][1]) for t in tasks)
    linear_ok = all(max(x["linear_rgb"]) >= 0.25 and max(x["linear_rgb"]) - min(x["linear_rgb"]) >= 0.2 for x in plan)
    dry_ok = bool(len(plan) == 20 and valid_pos and linear_ok and all(v == 4 for v in per_color.values()))
    all_ok = equiv["passed"] and swatch_ok and dry_ok
    res = {
        "status": "ok",
        "meta": {"note": "M589 Blender color-diverse pilot prep: read-only detector equivalence on existing frames, "
                         "5-color synthetic swatch test, seed63 20-task palette dry-run; 0 train/0 collect/no Blender "
                         "launch", "seconds": round(time.time() - t0, 2)},
        "detector_equivalence": equiv,
        "synthetic_swatches": {"rows": swatch_rows, "passed": swatch_ok},
        "dry_run": {"n_tasks": len(plan), "seed": 63, "palette": PALETTE, "per_color": per_color,
                    "position_valid": valid_pos, "linear_rgb_ok": linear_ok,
                    "palette_linear_rgb": {c: hex_to_rgb01(c) for c in PALETTE},
                    "passed": dry_ok, "plan": plan},
        "new_collector_script": "experiments/computer_use/m589_blender_colordiverse_collect.py",
        "verdict": "589-prep-ok" if all_ok else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"equivalence": equiv, "swatches_ok": swatch_ok, "dry_ok": dry_ok,
                      "per_color": per_color, "palette_linear_rgb": {c: hex_to_rgb01(c) for c in PALETTE},
                      "verdict": res["verdict"], "seconds": res["meta"]["seconds"]}, ensure_ascii=False, indent=1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
