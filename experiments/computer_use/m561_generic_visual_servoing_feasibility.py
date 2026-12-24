"""M561: read-only feasibility analysis for generic visual feedback controller (Option C):
frozen M550 detector (ignore border-touching saturated components) + simulated screenshot-diff key-step probe +
visual servoing dose prediction on existing Phase-1 frames. Prereg: results/paper/M561_PREREG.md.
0 train, 0 collect, 0 inference, no app launches. GIMP holdout evaluation-only (no tuning).
"""
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m561_generic_visual_servoing_feasibility.json"
SOURCES = [
    ("scribus_v1", "results/computer_use/m545_phase1_scribus_collection.json", 1.0, False),
    ("inkscape_v7", "results/computer_use/m547_phase1_inkscape_collection.json", 2.0, False),
    ("blender_v1", "results/computer_use/m549_phase1_blender_collection.json", 1.0, False),
    ("gimp_v1", "results/computer_use/m551_phase1_gimp_collection.json", 1.0, True),
]
TOL = 0.004
W = 392


def center(rel):
    img = cv2.imread(str(ROOT / rel))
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


def main():
    res = {"meta": {"note": "M561 read-only generic visual servoing feasibility on existing Phase-1 frames; frozen "
                            "M550 detector; simulated one-key probe from pre->post frames; GIMP holdout frozen "
                            "evaluation-only; 0 train/0 collect/0 inference/no app launches",
                    "tol_norm_width": TOL, "img_width": W},
           "apps": {}, "live_protocol": {
               "target_app": "gimp_v1 (holdout 20 tasks, evaluation-only)",
               "steps": [
                   "observe pre screenshot and target_template screenshot; compute c_cur, c_tgt via frozen M550 detector",
                   "if |c_tgt-c_cur| <= tol: 0 keys success (none expected)",
                   "choose direction sign = sign(c_tgt-c_cur); press ONE arrow key; observe screenshot; compute c_after; "
                   "px_per_key = (c_after-c_cur)*W (positive magnitude; if 0/unstable retry once)",
                   "remaining_px = (c_tgt - c_after)*W; remaining_keys = round(remaining_px/px_per_key); press that many "
                   "keys (clamp per step <=15); observe screenshot; loop until |c_cur-c_tgt|<=tol or max 8 action rounds",
                   "success = generic detector center match |c_cur-c_tgt|<=tol; no app-specific headless oracle in loop; "
                   "external XCF offset read only for audit comparison, not feedback",
               ],
               "budget": "20 GIMP holdout tasks ~5-10min live, 0 train/0 collect; QGIS canonical restore/cleanup own pid",
               "kill_criteria": "detector undecidable on >20% frames OR live success <50% (10/20) -> record generic-feedback controller boundary, do not tune on GIMP",
           }}
    for app, source, step, holdout in SOURCES:
        d = json.loads((ROOT / source).read_text(encoding="utf-8"))
        rows = []
        for r in d.get("tasks", []):
            if not r.get("success"):
                continue
            cpre = center(r["pre_png"])
            ctpl = center(r["target_template_png"])
            if cpre is None or ctpl is None:
                rows.append({"task": r["task"], "decidable": False})
                continue
            req_px = (ctpl - cpre) * W
            # simulate one-key probe using first step post frame (step dose from audit manifest used only to convert
            # observed displacement to px/key for offline feasibility; live uses direct one-key press)
            steps = r.get("steps", [])
            px_per_key = None
            if steps:
                s0 = steps[0]
                cpost = center(s0["post_png"])
                dose0 = s0.get("dose")
                if cpost is not None and dose0 not in (None, 0):
                    px_per_key = abs((cpost - cpre) * W / float(dose0))
            true_total = int(max(-15, min(15, round((float(r["target_x"]) - float(r["start_x"])) / step))))
            est = None
            sim_success = False
            final_err_norm = None
            if px_per_key and px_per_key > 1e-6:
                est = int(max(-15, min(15, round(req_px / px_per_key))))
                c_final = cpre + (est * px_per_key) / W
                final_err_norm = abs(c_final - ctpl)
                sim_success = bool(final_err_norm <= TOL)
            rows.append({"task": r["task"], "decidable": True, "c_pre": round(cpre, 4), "c_target": round(ctpl, 4),
                         "required_px": round(req_px, 2), "px_per_key_sim": None if px_per_key is None else round(px_per_key, 3),
                         "true_total_dose": true_total, "est_dose": est,
                         "dose_exact": bool(est == true_total) if est is not None else False,
                         "sim_final_err_norm": None if final_err_norm is None else round(final_err_norm, 4),
                         "sim_success_tol": sim_success})
        dec = [x for x in rows if x.get("decidable")]
        with_est = [x for x in dec if x.get("est_dose") is not None]
        n = len(dec)
        summary = {
            "n_tasks": len(rows), "n_decidable": n, "decidable_rate": round(n / max(1, len(rows)), 4),
            "holdout": bool(holdout),
            "px_per_key_median": round(float(np.median([x["px_per_key_sim"] for x in with_est])), 3) if with_est else None,
            "px_per_key_min": round(min([x["px_per_key_sim"] for x in with_est]), 3) if with_est else None,
            "px_per_key_max": round(max([x["px_per_key_sim"] for x in with_est]), 3) if with_est else None,
            "est_dose_n": len(with_est),
            "dose_exact": round(sum(1 for x in with_est if x["dose_exact"]) / n, 4) if n else None,
            "dose_hit1": round(sum(1 for x in with_est if abs(x["est_dose"] - x["true_total_dose"]) <= 1) / n, 4) if n else None,
            "dose_mae": round(sum(abs(x["est_dose"] - x["true_total_dose"]) for x in with_est) / len(with_est), 3) if with_est else None,
            "sim_success_tol": round(sum(1 for x in with_est if x["sim_success_tol"]) / n, 4) if n else None,
            "sim_final_err_median": round(float(np.median([x["sim_final_err_norm"] for x in with_est])), 5) if with_est else None,
        }
        res["apps"][app] = {"source_json": source, "summary": summary, "rows": rows}
    res["verdict"] = "561-ok"
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for app in res["apps"]:
        s = res["apps"][app]["summary"]
        print(f"[{app}] n={s['n_tasks']} dec={s['decidable_rate']} px/key={s['px_per_key_median']} "
              f"dose_exact={s['dose_exact']} hit1={s['dose_hit1']} mae={s['dose_mae']} "
              f"sim_success={s['sim_success_tol']} final_err={s['sim_final_err_median']} holdout={s['holdout']}")
    print("[verdict]", res["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
