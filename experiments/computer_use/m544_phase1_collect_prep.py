"""M544: Phase-1 (H') collection script preparation -- dry-run task plan + generic pixel helpers only.
No app launches, no collection, no training, no model inference. Prereg: results/paper/M544_PREREG.md.
Allowed setup/capture architecture (to be executed only after separate M545 prereg):
  per task capture: pre.png, target_template.png (object placed at target via setup script for capture only),
  stepXX_post.png after each action, noop_01.png (unchanged control), undo.png (reverse action result).
Policy input/success feedback must use ONLY pixels (current screenshot + target template), never per-app headless oracle.
M546 update: generic_success default tol_norm_width=0.002 (calibrated on M545 Scribus: correct 20/20, wrong-template
FPR 1.58% <=5%; old 0.02 had 25.3% FPR). Duplicate-frame checks should exclude the intentional identity
noop_01 == final_post frame pair (same-state no-action control), which is expected to be pixel-identical.
M548 update: joint calibration on Scribus (M545) + Inkscape (M547) selects shared tol_norm_width=0.004:
Scribus correct 20/20, wrong FPR 3.68%; Inkscape correct 20/20, wrong FPR 2.89% (both <=5%). GIMP holdout untouched.
M550 update: generic _generic_center ignores border-touching saturated components (fallback to all if none): on
Scribus/Inkscape/Blender frames refined detector gives correct 20/20 each at tol=0.004 and distinct-target
wrong-template FPR <=3.17% (fixes Blender task5 UI element competition). No app/color-specific logic.
"""
import argparse
import json
import random
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
OUT_DRY = ROOT / "results/computer_use/m544_phase1_plan_dry.json"
SEED = 60
N_TASKS = 20
HOLDOUT_APP = "gimp_v1"

APPS = [
    {"name": "inkscape_v7", "manifest": "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json",
     "start_range": [16, 196], "target_bounds": [10, 210], "step": 2.0, "k_choices": [6, 8, 10, 12, 14, 16, 18, 20, 22, 24],
     "unit": "svg_units", "holdout": False},
    {"name": "scribus_v1", "manifest": "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json",
     "start_range": [24, 216], "target_bounds": [12, 236], "step": 1.0, "k_choices": [6, 8, 10, 12, 14, 16, 18, 20, 22, 24],
     "unit": "pt", "holdout": False},
    {"name": "blender_v1", "manifest": "artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json",
     "start_range": [-6, 6], "target_bounds": [-8, 8], "step": 1.0, "k_choices": [1, 2, 3, 4, 5, 6],
     "unit": "units", "holdout": False},
    {"name": "gimp_v1", "manifest": "artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json",
     "start_range": [24, 196], "target_bounds": [12, 216], "step": 1.0, "k_choices": [6, 8, 10, 12, 14, 16, 18, 20, 22, 24],
     "unit": "px", "holdout": True},
]


def load_existing_pairs(manifest_rel):
    pairs = set()
    p = ROOT / manifest_rel
    if p.exists():
        try:
            man = json.loads(p.read_text(encoding="utf-8"))
            for t in man.get("tasks", []):
                if t.get("start_x") is not None and t.get("target_x") is not None:
                    pairs.add((float(t["start_x"]), float(t["target_x"])))
        except Exception:
            pass
    return pairs


def gen_tasks(app, seed, n):
    rng = random.Random(seed)
    existing = load_existing_pairs(app["manifest"])
    lo, hi = app["start_range"]
    tlo, thi = app["target_bounds"]
    tasks, seen = [], set()
    attempts = 0
    while len(tasks) < n and attempts < 10000:
        attempts += 1
        start = rng.randint(lo, hi)
        k = rng.choice(app["k_choices"]) * rng.choice([-1, 1])
        target = start + k * app["step"]
        if not (tlo <= target <= thi):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in existing:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "app": app["name"], "holdout_app": bool(app["holdout"]),
                      "start_x": float(start), "target_x": float(target),
                      "unit": app["unit"], "step_per_key": app["step"]})
    return tasks


def frame_plan(app_name, task_id):
    """Expected capture frame names for one task (executed later in M545)."""
    base = f"{app_name}/task{task_id:02d}"
    return {
        "pre": f"{base}/pre.png",
        "target_template": f"{base}/target_template.png",
        "step_post_pattern": f"{base}/step{{st:02d}}_post.png",
        "noop": f"{base}/noop_01.png",
        "undo": f"{base}/undo.png",
    }


def validate_plans(plans):
    errors = []
    for app in APPS:
        name = app["name"]
        tasks = plans[name]["tasks"]
        if len(tasks) != N_TASKS:
            errors.append(f"{name}: expected {N_TASKS} tasks got {len(tasks)}")
        pairs = set()
        for t in tasks:
            pair = (t["start_x"], t["target_x"])
            if pair in pairs:
                errors.append(f"{name}: duplicate pair {pair}")
            pairs.add(pair)
            if abs(t["target_x"] - t["start_x"]) < 1e-9:
                errors.append(f"{name}: zero delta task {t['task']}")
            if not (app["target_bounds"][0] <= t["target_x"] <= app["target_bounds"][1]):
                errors.append(f"{name}: target out of bounds task {t['task']}")
            if t["holdout_app"] != (name == HOLDOUT_APP):
                errors.append(f"{name}: holdout flag mismatch task {t['task']}")
        if not tasks:
            errors.append(f"{name}: empty plans")
    return errors


def _generic_center(path):
    """Pixel-only generic object center: largest saturated foreground CC ignoring border-touching components."""
    import cv2
    import numpy as np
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
    interior = [c for c in cands if not c[2]]
    pool = interior if interior else cands
    k = max(pool, key=lambda c: c[1])[0]
    return float(cents[k][0] / w)


def generic_success(current_png, target_template_png, tol_norm_width=0.004):
    """Task A generic success: |c_final - c_target| <= tol (M548 joint calibration Scribus+Inkscape tol 0.004; recheck Blender)."""
    c1 = _generic_center(current_png)
    c2 = _generic_center(target_template_png)
    if c1 is None or c2 is None:
        return {"decidable": False, "success": False, "c_current": c1, "c_target": c2, "tol": tol_norm_width}
    return {"decidable": True, "success": bool(abs(c1 - c2) <= tol_norm_width),
            "c_current": round(c1, 4), "c_target": round(c2, 4), "tol": tol_norm_width}


def generic_diff(png_a, png_b):
    """Pixel-only frame difference (generic change feedback; calibration pending M545)."""
    import cv2
    import numpy as np
    ia = cv2.imread(str(png_a))
    ib = cv2.imread(str(png_b))
    if ia is None or ib is None or ia.shape != ib.shape:
        return None
    return round(float(np.abs(ia.astype(np.float32) - ib.astype(np.float32)).mean()), 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    plans = {}
    for app in APPS:
        tasks = gen_tasks(app, SEED, N_TASKS)
        plans[app["name"]] = {"app": app["name"], "unit": app["unit"], "step_per_key": app["step"],
                              "holdout_app": bool(app["holdout"]), "n_tasks": len(tasks),
                              "task_range": {"start": [app["start_range"][0], app["start_range"][1]],
                                             "target_bounds": app["target_bounds"]},
                              "tasks": tasks,
                              "frame_plan_sample": frame_plan(app["name"], 1)}
    errors = validate_plans(plans)
    summary = {
        "meta": {"note": "M544 Phase-1 collection PREP dry-run only: task generation + frame plan schema; "
                         "no app launches, 0 collection, 0 training, 0 inference",
                 "seed": SEED, "n_tasks_per_app": N_TASKS, "holdout_app": HOLDOUT_APP,
                 "n_apps": len(APPS)},
        "apps": {k: {"n_tasks": v["n_tasks"], "holdout_app": v["holdout_app"],
                     "x_range": v["task_range"], "first_task": v["tasks"][0] if v["tasks"] else None,
                     "frame_plan_sample": v["frame_plan_sample"]} for k, v in plans.items()},
        "validation_errors": errors,
        "generic_helpers": ["generic_success(current_png, target_template_png, tol_norm_width)",
                            "generic_diff(png_a, png_b)"],
        "prep_ok": len(errors) == 0,
    }
    if args.dry_run:
        OUT_DRY.write_text(json.dumps({"summary": summary, "plans": plans}, ensure_ascii=False, indent=1),
                           encoding="utf-8")
        print("[dry-run]", json.dumps({"prep_ok": summary["prep_ok"], "errors": errors,
                                       "n_apps": len(APPS),
                                       "tasks": {k: v["n_tasks"] for k, v in plans.items()}},
                                      ensure_ascii=False), flush=True)
        print(f"[out] {OUT_DRY}", flush=True)
    else:
        print(json.dumps(summary, ensure_ascii=False))
    return 0 if summary["prep_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
