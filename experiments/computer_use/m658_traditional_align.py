"""M658 traditional visual alignment baselines (fixed algorithms, no tuning):
phase correlation, template matching (frozen M550 bbox template), M550 centroid difference.
Evaluated on synthetic base/holdout subsets and GIMP seed60/61/62 offline (eval-only).
No training, no collection. Prereg: results/paper/M658_PREREG.md.
"""
import json
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\work\code\nanoGPT")
SYNTH = ROOT / "artifacts/computer_use/m5v/synth/m658"
OUT = ROOT / "results/computer_use/m658_traditional_align.json"
W = 392
N_SYNTH_EVAL = 300


def component_center_bbox(path):
    img = cv2.imread(str(ROOT / path))
    if img is None:
        return None, None
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None, None
    cands = []
    for k in range(1, n):
        area = int(stats[k, cv2.CC_STAT_AREA])
        if area < 20:
            continue
        x, y, ww, hh = [int(stats[k, i]) for i in range(4)]
        touches = bool(x <= 0 or y <= 0 or x + ww >= w or y + hh >= h)
        cands.append((k, area, touches))
    if not cands:
        return None, None
    interior = [c for c in cands if not c[2]]
    pool = interior if interior else cands
    k = max(pool, key=lambda c: c[1])[0]
    center = float(cents[k][0] / w)
    x, y, ww, hh = [int(stats[k, i]) for i in range(4)]
    return center, (x, y, ww, hh)


def phase_shift_norm(cur_path, tpl_path, sign=1.0):
    a = cv2.imread(str(ROOT / cur_path), cv2.IMREAD_GRAYSCALE)
    b = cv2.imread(str(ROOT / tpl_path), cv2.IMREAD_GRAYSCALE)
    if a is None or b is None:
        return None
    h, w = a.shape[:2]
    win = cv2.createHanningWindow((w, h), cv2.CV_32F)
    (dx, dy), resp = cv2.phaseCorrelate(a.astype(np.float32), b.astype(np.float32), win)
    return sign * float(dx) / w


def template_match_norm(cur_path, tpl_path, phase_sign=1.0):
    c_cur, _ = component_center_bbox(cur_path)
    c_tpl, bbox = component_center_bbox(tpl_path)
    if bbox is None:
        return phase_shift_norm(cur_path, tpl_path, phase_sign), "phase_fallback"
    a = cv2.imread(str(ROOT / cur_path), cv2.IMREAD_GRAYSCALE)
    b = cv2.imread(str(ROOT / tpl_path), cv2.IMREAD_GRAYSCALE)
    if a is None or b is None:
        return None, "missing"
    x, y, ww, hh = bbox
    m = 3
    x0, y0 = max(0, x - m), max(0, y - m)
    x1, y1 = min(b.shape[1], x + ww + m), min(b.shape[0], y + hh + m)
    tpl = b[y0:y1, x0:x1]
    res = cv2.matchTemplate(a, tpl, cv2.TM_CCOEFF_NORMED)
    _, maxv, _, maxloc = cv2.minMaxLoc(res)
    if maxv < 0.15:
        return phase_shift_norm(cur_path, tpl_path, phase_sign), "phase_fallback_lowscore"
    mx, my = maxloc
    center_in_cur_px = mx + (x - x0) + ww / 2.0
    center_in_tpl_px = x + ww / 2.0
    return float(center_in_tpl_px - center_in_cur_px) / W, "tm"


def centroid_norm(cur_path, tpl_path):
    c_cur, _ = component_center_bbox(cur_path)
    c_tpl, _ = component_center_bbox(tpl_path)
    if c_cur is None or c_tpl is None:
        return None
    return float(c_tpl - c_cur)


def clamp_dose(v):
    return int(max(-15, min(15, int(round(v)))))


def eval_items(items, phase_sign):
    algos = {"phase_correlation": [], "template_match": [], "centroid_M550": []}
    fallbacks = 0
    for it in items:
        d_cur, _ = component_center_bbox(it["cur"])
        for name in algos:
            if name == "phase_correlation":
                d = phase_shift_norm(it["cur"], it["tpl"], phase_sign)
            elif name == "template_match":
                d, src = template_match_norm(it["cur"], it["tpl"], phase_sign)
                if src != "tm":
                    fallbacks += 1
            else:
                d = centroid_norm(it["cur"], it["tpl"])
            if d is None:
                continue
            err_px = abs(d - it["d_true"]) * W
            err_keys = err_px / it["pkk"]
            pred_keys = d * W / it["pkk"]
            algos[name].append({
                "task": it.get("task"), "d_true": round(it["d_true"], 6), "d_pred": round(d, 6),
                "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                "pred_keys": round(pred_keys, 3), "true_keys": it["true_keys"],
                "pkk": round(it["pkk"], 5), "le1key": bool(err_keys <= 1.0),
                "clamp_err": abs(clamp_dose(pred_keys) - clamp_dose(it["true_keys"])),
            })
    out = {}
    for name, rows in algos.items():
        if not rows:
            out[name] = {"n": 0}
            continue
        n = len(rows)
        out[name] = {
            "n": n, "n_covered": n,
            "visual_err_px_mae": round(sum(r["err_px"] for r in rows) / n, 4),
            "visual_err_px_max": round(max(r["err_px"] for r in rows), 4),
            "visual_err_keys_mae": round(sum(r["err_keys"] for r in rows) / n, 3),
            "visual_le1key_rate": round(sum(1 for r in rows if r["le1key"]) / n, 4),
            "key_mae_unclamped": round(sum(abs(r["pred_keys"] - r["true_keys"]) for r in rows) / n, 3),
            "key_dose_exact_clamped15": round(sum(1 for r in rows if r["clamp_err"] == 0) / n, 4),
            "key_dose_hit1_clamped15": round(sum(1 for r in rows if r["clamp_err"] <= 1) / n, 4),
            "key_mae_clamped15": round(sum(r["clamp_err"] for r in rows) / n, 3),
        }
    out["_template_fallbacks"] = fallbacks
    return out


def main():
    t0 = time.time()
    base = json.loads((SYNTH / "base_manifest.json").read_text(encoding="utf-8"))[:N_SYNTH_EVAL]
    hold = json.loads((SYNTH / "holdout_manifest.json").read_text(encoding="utf-8"))[:N_SYNTH_EVAL]
    def rec_to_item(r):
        return {"task": r["id"], "cur": r["current_png"], "tpl": r["target_png"],
                "d_true": float(r["d_norm"]), "pkk": float(r["pkk"]), "true_keys": float(r["true_keys"])}
    synth_base = [rec_to_item(r) for r in base]
    synth_hold = [rec_to_item(r) for r in hold]

    # phase correlation sign convention: choose on synthetic base (check +1 vs -1 on 30 samples)
    probe30 = synth_base[:30]
    best_sign, best_err = 1.0, 1e9
    for sign in [1.0, -1.0]:
        es = []
        for it in probe30:
            d = phase_shift_norm(it["cur"], it["tpl"], sign)
            if d is not None:
                es.append(abs(d - it["d_true"]) * W)
        me = float(np.mean(es)) if es else 1e9
        if me < best_err:
            best_err, best_sign = me, sign
    print(f"[phase sign] chosen {best_sign} (base probe MAE {best_err:.3f}px)", flush=True)

    # GIMP sets (rows from existing eval JSONs; images from collections)
    def gimp_items(coll_path, rows):
        coll = json.loads((ROOT / coll_path).read_text(encoding="utf-8"))
        rm = {int(r["task"]): r for r in rows}
        items = []
        for r in coll["tasks"]:
            if not r.get("success"):
                continue
            tid = int(r["task"])
            if tid not in rm:
                continue
            rr = rm[tid]
            items.append({"task": tid, "cur": r["pre_png"], "tpl": r["target_template_png"],
                          "d_true": float(rr["d_true"]), "pkk": float(rr["pkk"]),
                          "true_keys": float(rr["true_keys"])})
        return items

    dt60 = json.loads((ROOT / "results/computer_use/m636_translation_tta_study.json").read_text(encoding="utf-8"))
    g60 = gimp_items("results/computer_use/m551_phase1_gimp_collection.json",
                     dt60["rows"]["seed60"]["five_12345"]["shift0"])
    dt61 = json.loads((ROOT / "results/computer_use/m624_gimp_seed61_eval_frozen_configs.json").read_text(encoding="utf-8"))
    g61 = gimp_items("results/computer_use/m623_gimp_seed61_eval_collection.json",
                     dt61["holdout_gimp_seed61_variants"]["five_12345_tta"]["rows"])
    dt62 = json.loads((ROOT / "results/computer_use/m633_gimp_seed62_eval_frozen_configs.json").read_text(encoding="utf-8"))
    g62 = gimp_items("results/computer_use/m632_gimp_seed62_eval_collection.json",
                     dt62["holdout_gimp_seed62_variants"]["five_12345_tta"]["rows"])

    results = {
        "synthetic_base_300": eval_items(synth_base, best_sign),
        "synthetic_holdout_300": eval_items(synth_hold, best_sign),
        "gimp_seed60": eval_items(g60, best_sign),
        "gimp_seed61": eval_items(g61, best_sign),
        "gimp_seed62": eval_items(g62, best_sign),
    }
    res = {
        "status": "ok",
        "meta": {"note": "M658 traditional visual alignment baselines on synthetic base/holdout subsets and GIMP "
                         "seed60/61/62 offline eval (fixed algorithms, no tuning; phase-correlation sign chosen on "
                         "synthetic base only; GIMP eval-only no training/tuning); 0 train/0 collect",
                 "phase_sign_convention": best_sign,
                 "synth_eval_per_split": N_SYNTH_EVAL,
                 "elapsed_seconds": round(time.time() - t0, 1)},
        "results": results,
        "verdict": "658-align-ok" if all(results[k].get("phase_correlation", {}).get("n", 0) > 0 for k in results) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for name in results:
        print(f"== {name} ==", flush=True)
        for algo in ["phase_correlation", "template_match", "centroid_M550"]:
            v = results[name].get(algo, {})
            print(" ", algo, {k: v.get(k) for k in ["n", "visual_err_px_mae", "visual_err_px_max",
                                                   "visual_le1key_rate", "key_mae_clamped15"]}, flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
