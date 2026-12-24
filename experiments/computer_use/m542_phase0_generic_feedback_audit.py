"""M542: read-only Phase-0 diagnostic for H' -- generic screenshot-only feedback audit on existing 4-app data.
Prereg: results/paper/M542_PREREG.md. 0 train, 0 collect, 0 inference, no app launches.
"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m542_phase0_generic_feedback_audit.json"

CATS = [
    {"name": "inkscape_v7", "manifest": "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json",
     "unit": "svg_units", "step": 2.0},
    {"name": "scribus_v1", "manifest": "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json",
     "unit": "pt", "step": 1.0},
    {"name": "blender_v1", "manifest": "artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json",
     "unit": "units", "step": 1.0},
    {"name": "gimp_v1", "manifest": "artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json",
     "unit": "px", "step": 1.0},
]
RIGHT = {"name": "scribus_right_v1", "manifest": "artifacts/computer_use/m5v/sprint4_scribus_right_v1/manifest.json",
         "unit": "pt", "step": 1.0}
HOLDOUT_APP = "gimp_v1"


def valid_task(t):
    return bool(t.get("valid") is True or (
        t.get("reset_ok") and t.get("selection", {}).get("selected")
        and (t.get("success") is True or t.get("reached") is True) and t.get("error") is None))


def generic_object(img_bgr):
    """Generic saturated-foreground component detector (no app-specific color/parser)."""
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    sat = hsv[..., 1]
    val = hsv[..., 2]
    mask = ((sat > 70) & (val > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return {"area": 0, "cx_norm": None, "cy_norm": None, "bbox": None, "color_bgr": None}
    areas = stats[1:, cv2.CC_STAT_AREA]
    k = int(np.argmax(areas)) + 1
    area = int(stats[k, cv2.CC_STAT_AREA])
    if area < 20:
        return {"area": area, "cx_norm": None, "cy_norm": None, "bbox": None, "color_bgr": None}
    x, y, w, h = [int(stats[k, i]) for i in range(4)]
    cx, cy = cents[k]
    ys, xs = np.nonzero(labels == k)
    col = img_bgr[ys, xs].astype(np.float32).mean(axis=0)
    return {"area": area, "cx_norm": round(float(cx / img_bgr.shape[1]), 4),
            "cy_norm": round(float(cy / img_bgr.shape[0]), 4),
            "bbox": [x, y, w, h],
            "color_bgr": [round(float(v), 1) for v in col]}


def spearman(a, b):
    if len(a) < 3:
        return None
    ra = np.argsort(np.argsort(np.asarray(a, dtype=float)))
    rb = np.argsort(np.argsort(np.asarray(b, dtype=float)))
    ra = ra - ra.mean()
    rb = rb - rb.mean()
    den = float(np.sqrt((ra ** 2).sum() * (rb ** 2).sum()))
    return round(float((ra * rb).sum() / den), 4) if den > 0 else None


def main():
    t0 = time.time()
    cat_summaries = {}
    for cat in CATS + [RIGHT]:
        mp = ROOT / cat["manifest"]
        man = json.loads(mp.read_text(encoding="utf-8"))
        rows = []
        n_tasks = len(man.get("tasks", []))
        n_valid_tasks = 0
        for t in man.get("tasks", []):
            if not valid_task(t):
                continue
            n_valid_tasks += 1
            tid = int(t.get("task", 0))
            for st in t.get("steps", []):
                png = st.get("png")
                if not png or not (ROOT / png).exists():
                    continue
                xb = st.get("x_before") if st.get("x_before") is not None else t.get("start_x")
                xa = st.get("x_after")
                if xb is None:
                    continue
                img = cv2.imread(str(ROOT / png))
                det = generic_object(img)
                rows.append({"task": tid, "step": int(st.get("step", 0)), "png": png,
                             "x_before": float(xb), "x_after": None if xa is None else float(xa),
                             **det})
        det_rows = [r for r in rows if r["cx_norm"] is not None]
        corr = spearman([r["cx_norm"] for r in det_rows], [r["x_before"] for r in det_rows]) if det_rows else None
        # consecutive-step generic diff (state change detection)
        pairs = []
        by_task = {}
        for r in rows:
            by_task.setdefault(r["task"], []).append(r)
        for tid, rs in by_task.items():
            rs = sorted(rs, key=lambda x: x["step"])
            for a, b in zip(rs, rs[1:]):
                ia = cv2.imread(str(ROOT / a["png"]))
                ib = cv2.imread(str(ROOT / b["png"]))
                if ia is None or ib is None or ia.shape != ib.shape:
                    continue
                mad = float(np.abs(ia.astype(np.float32) - ib.astype(np.float32)).mean())
                dx = None if a.get("x_after") is None else abs(float(a["x_after"]) - float(a["x_before"]))
                pairs.append({"task": tid, "step_from": a["step"], "step_to": b["step"],
                              "mad_diff": round(mad, 3), "dx_from_prev": dx,
                              "label_changed": None if dx is None else bool(dx > 0.5)})
        changed = [p for p in pairs if p["label_changed"] is True]
        unchanged = [p for p in pairs if p["label_changed"] is False]
        diffs = [p["mad_diff"] for p in changed]
        xs = [r["x_before"] for r in rows]
        cat_summaries[cat["name"]] = {
            "manifest": cat["manifest"], "unit": cat["unit"], "step_per_key": cat["step"],
            "n_tasks": n_tasks, "n_valid_tasks": n_valid_tasks, "n_png_frames": len(rows),
            "object_detect_n": len(det_rows), "object_detect_rate": round(len(det_rows) / max(1, len(rows)), 4),
            "detected_area_min": min([r["area"] for r in det_rows], default=None),
            "detected_area_median": float(np.median([r["area"] for r in det_rows])) if det_rows else None,
            "mean_detected_color_bgr": ([round(float(np.mean([r["color_bgr"][i] for r in det_rows])), 1) for i in range(3)]
                                        if det_rows else None),
            "cx_vs_xbefore_spearman": corr,
            "cx_norm_min": min([r["cx_norm"] for r in det_rows], default=None),
            "cx_norm_max": max([r["cx_norm"] for r in det_rows], default=None),
            "x_before_min": min(xs) if xs else None, "x_before_max": max(xs) if xs else None,
            "x_before_range": (max(xs) - min(xs)) if xs else None,
            "consecutive_pairs_n": len(pairs),
            "consecutive_changed_n": len(changed), "consecutive_unchanged_n": len(unchanged),
            "mad_diff_changed_min": round(min(diffs), 3) if diffs else None,
            "mad_diff_changed_median": round(float(np.median(diffs)), 3) if diffs else None,
            "mad_diff_changed_max": round(max(diffs), 3) if diffs else None,
        }
    res = {
        "status": "ok",
        "meta": {"note": "M542 Phase-0 read-only audit for H' generic screenshot-only feedback on existing 4-app "
                         "data; generic object detector = largest saturated-foreground connected component (no "
                         "app-specific parser); generic change detector = mean abs pixel diff between consecutive "
                         "step frames; 0 train/0 collect/0 inference/no app launches",
                 "seconds": round(time.time() - t0, 1)},
        "generic_detector_spec": "HSV S>70 & V>70 -> largest 8-connected component with area>=20; cx/width; "
                                 "no color-specific/app-specific logic",
        "categories": cat_summaries,
        "leave_one_app_out": {
            "holdout_app": HOLDOUT_APP,
            "train_apps": ["inkscape_v7", "scribus_v1", "blender_v1"],
            "rationale": "whole-app holdout of GIMP (different app, same 392x248 screenshot protocol); only 4 base "
                         "apps exist so this is a first diagnostic split, not sufficient for general claims; "
                         "held-out version split still missing",
            "app_differences": {
                "units": {c["name"]: c["unit"] for c in CATS},
                "step_per_key": {c["name"]: c["step"] for c in CATS},
                "x_range": {c["name"]: [cat_summaries[c["name"]]["x_before_min"],
                                         cat_summaries[c["name"]]["x_before_max"]] for c in CATS},
                "object_color_bgr": {c["name"]: cat_summaries[c["name"]]["mean_detected_color_bgr"] for c in CATS},
            },
        },
        "phase1_plan_estimates": {
            "note": "planning estimates only; not executed; require separate prereg + budget before any train/collect",
            "collection_needs": [
                "post-action screenshot for each action (to train/verify generic change feedback; current data saves "
                "pre-action frame only)",
                "undo/post-reversal screenshot pairs for reversibility feedback (none saved)",
                "target visual template/reference per task for generic target-matching success criterion",
                "held-out app/version tasks not used in training or rule design",
            ],
            "collection_cost_estimate": "based on M505 (15 Scribus tasks = 189.3s): 20-30 tasks/app ~4-6.5 min/app; "
                                        "4 apps ~15-25 min in 1-2 sessions (within collect cap null; single <=90min)",
            "model_candidates_10e7_10e8": [
                {"name": "CNN 10^7 (from scratch)", "params_approx": "10-20M", "input": "392x248x3 + target template",
                 "feasibility": "fits RTX 3060 12GB; ~1-3 min/epoch typical, total <=90min single run with prereg"},
                {"name": "ViT-S/16 style 10^7-10^8", "params_approx": "22M-32M", "input": "patch 16, 392x248 -> 25x16 tokens",
                 "feasibility": "fits 12GB with frozen/partial backbone or small batch; pretrained weights local "
                                "availability not verified in this read-only step"},
            ],
            "baseline_same_protocol": "local Qwen3-VL-8B-Instruct 4-bit screenshot-only zero/few-shot (8B; explicitly "
                                      "NOT 10^10; 10^10 unavailable locally -> boundary)",
        },
        "gaps": [
            "no unchanged-state frame pairs in existing data -> false-positive rate of generic change detector "
            "cannot be estimated from existing frames (only changed pairs exist)",
            "no undo/post-reversal screenshots -> reversibility feedback not directly auditable from existing frames",
            "no target-template/reference frame per task -> generic success criterion cannot be offline-verified on "
            "existing frames beyond object localization monotonicity",
            "generic detector selects largest saturated component; UI icons/panels may compete in some apps; "
            "detection rate/monotonicity above measures current usability only",
            "single template (move-to-target) in all existing data; arbitrary-interface claim still requires new task "
            "families and a held-out app/version not used in design",
        ],
        "verdict": "542-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[cats]", json.dumps({k: {"frames": v["n_png_frames"], "detect": v["object_detect_rate"],
                                   "spearman": v["cx_vs_xbefore_spearman"],
                                   "pairs": v["consecutive_pairs_n"],
                                   "mad_med": v["mad_diff_changed_median"]} for k, v in cat_summaries.items()},
                              ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "seconds", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
