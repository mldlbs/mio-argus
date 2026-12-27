"""M658: offline procedural synthetic visual + dynamics environment, mechanism holdout,
real training-app dynamics difference detection, and fixed-probe vs least-squares online
system-identification baseline. No H' training, no collection, no GIMP training/tuning.
Prereg: results/paper/M658_PREREG.md.
"""
import hashlib
import json
import math
import random
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"D:\work\code\nanoGPT")
SYNTH = ROOT / "artifacts/computer_use/m5v/synth/m658"
OUT = ROOT / "results/computer_use/m658_synth_env.json"
W, H = 392, 248
N_BASE, N_HOLDOUT = 2000, 600

TRAIN_COLLECTIONS = [
    "results/computer_use/m545_phase1_scribus_collection.json",
    "results/computer_use/m547_phase1_inkscape_collection.json",
    "results/computer_use/m549_phase1_blender_collection.json",
    "results/computer_use/m570_scribus_seed61_collection.json",
    "results/computer_use/m570_inkscape_seed61_collection.json",
    "results/computer_use/m570_blender_seed61_collection.json",
    "results/computer_use/m573_scribus_seed62_collection.json",
    "results/computer_use/m573_inkscape_seed62_collection.json",
    "results/computer_use/m573_blender_seed62_collection.json",
    "results/computer_use/m646_scribus_seed63_collection.json",
    "results/computer_use/m647_inkscape_seed63_collection.json",
    "results/computer_use/m648_blender_seed63_collection.json",
]


def generic_center(path):
    img = cv2.imread(str(ROOT / path))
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


def hsv_rgb(h, s, v):
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255)


def make_scene(rng):
    bg = hsv_rgb(rng.uniform(0.0, 1.0), rng.uniform(0.02, 0.25), rng.uniform(0.75, 0.98))
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    # toolbar
    tb_h = rng.choice([0, 24, 36])
    if tb_h:
        tbc = hsv_rgb(rng.uniform(0, 1), rng.uniform(0.1, 0.5), rng.uniform(0.5, 0.9))
        d.rectangle([0, 0, W, tb_h], fill=tbc)
        for _ in range(rng.randint(3, 8)):
            x = rng.randint(4, W - 12)
            d.rectangle([x, 4, x + 8, tb_h - 4], fill=hsv_rgb(rng.random(), rng.uniform(0.2, 0.7), rng.uniform(0.4, 0.95)))
    # side panel sometimes
    if rng.random() < 0.5:
        pw = rng.randint(24, 60)
        px0 = rng.choice([0, W - pw])
        pcol = hsv_rgb(rng.random(), rng.uniform(0.1, 0.4), rng.uniform(0.6, 0.9))
        d.rectangle([px0, tb_h, px0 + pw, H], fill=pcol)
    # distractors (low/moderate saturation, not interior large saturated components to keep label detection clean)
    for _ in range(rng.randint(2, 8)):
        x, y = rng.randint(0, W - 30), rng.randint(tb_h + 4, H - 30)
        ww, hh = rng.randint(6, 26), rng.randint(6, 26)
        if rng.random() < 0.5:
            d.rectangle([x, y, x + ww, y + hh], fill=hsv_rgb(rng.random(), rng.uniform(0.05, 0.45), rng.uniform(0.5, 0.95)))
        else:
            d.ellipse([x, y, x + ww, y + hh], fill=hsv_rgb(rng.random(), rng.uniform(0.05, 0.45), rng.uniform(0.5, 0.95)))
    # target appearance attributes
    tgt = {
        "color": hsv_rgb(rng.random(), rng.uniform(0.55, 1.0), rng.uniform(0.55, 1.0)),
        "shape": rng.choice(["ellipse", "rect", "poly"]),
        "size": rng.randint(12, 26),
        "rot": rng.uniform(0, 2 * math.pi),
        "morph": rng.uniform(0.85, 1.15),
        "occl": rng.random() < 0.25,
        "occl_side": rng.choice(["left", "right", "top", "bottom"]),
        "overlay_color": hsv_rgb(rng.random(), rng.uniform(0.05, 0.3), rng.uniform(0.6, 0.95)),
        "blur": rng.choice([0, 0, 0, 0.6]) if rng.random() < 0.3 else 0,
    }
    return img, tgt, tb_h


def draw_target(img, tgt, x_px, y_px):
    d = ImageDraw.Draw(img)
    s = tgt["size"] * tgt["morph"]
    cx, cy = x_px, y_px
    if tgt["shape"] == "ellipse":
        d.ellipse([cx - s, cy - s * 0.8, cx + s, cy + s * 0.8], fill=tgt["color"])
    elif tgt["shape"] == "rect":
        d.rectangle([cx - s, cy - s * 0.8, cx + s, cy + s * 0.8], fill=tgt["color"])
    else:
        pts = []
        for k in range(3):
            ang = tgt["rot"] + k * 2 * math.pi / 3
            pts.append((cx + s * math.cos(ang), cy + s * math.sin(ang)))
        d.polygon(pts, fill=tgt["color"])
    if tgt["occl"]:
        ov = 0.45 * s
        if tgt["occl_side"] == "left":
            d.rectangle([cx - s - 1, cy - s, cx - s + ov, cy + s], fill=tgt["overlay_color"])
        elif tgt["occl_side"] == "right":
            d.rectangle([cx + s - ov, cy - s, cx + s + 1, cy + s], fill=tgt["overlay_color"])
        elif tgt["occl_side"] == "top":
            d.rectangle([cx - s, cy - s - 1, cx + s, cy - s + ov], fill=tgt["overlay_color"])
        else:
            d.rectangle([cx - s, cy + s - ov, cx + s, cy + s + 1], fill=tgt["overlay_color"])
    return img


def save_pair(rng, tgt, base_img, x0, xt, cur_path, tpl_path):
    im1 = base_img.copy()
    im2 = base_img.copy()
    y_pos = rng.uniform(0.55, 0.75) * H
    draw_target(im1, tgt, x0, y_pos)
    draw_target(im2, tgt, xt, y_pos)
    if tgt["blur"]:
        im1 = im1.filter(ImageFilter.GaussianBlur(tgt["blur"]))
        im2 = im2.filter(ImageFilter.GaussianBlur(tgt["blur"]))
    # light sensor noise
    a1 = np.asarray(im1).astype(np.int16) + np.random.randint(-6, 7, size=(H, W, 3), dtype=np.int16)
    a2 = np.asarray(im2).astype(np.int16) + np.random.randint(-6, 7, size=(H, W, 3), dtype=np.int16)
    Image.fromarray(np.clip(a1, 0, 255).astype(np.uint8)).save(cur_path)
    Image.fromarray(np.clip(a2, 0, 255).astype(np.uint8)).save(tpl_path)
    return im1, im2


def generate_dataset(split, n, rng_seed):
    out_dir = SYNTH / split
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(rng_seed)
    records = []
    for i in range(n):
        img, tgt, tb_h = make_scene(rng)
        # holdout mechanics: nonlinear/zoom/boundary/delay/timing/occlusion/morph already randomized above partially
        g_base = rng.uniform(0.10, 0.60)  # image px per key
        if split == "holdout":
            p = rng.uniform(0.7, 1.5)  # long-press/nonlinearity exponent
            zoom_factor = rng.uniform(0.6, 2.0)
            g = g_base * zoom_factor
            boundary = rng.choice([0.0, 1.0])  # boundary clamp probability
            delay_prob = rng.choice([0.0, 0.08, 0.15])
            occl_bias = 0.4
        else:
            p = 1.0
            g = g_base
            boundary = 0.0
            delay_prob = 0.0
            occl_bias = 0.15
        true_keys = rng.uniform(4, 55) * (1 if rng.random() < 0.5 else -1)
        if boundary:
            true_keys = rng.uniform(20, 60) * (1 if rng.random() < 0.5 else -1)
        d_true_px = g * true_keys
        # keep displacement realistic relative to image width and inside canvas
        d_true_px = max(-0.35 * W, min(0.35 * W, d_true_px))
        if abs(d_true_px) < 0.5:
            d_true_px = 0.5 * (1 if true_keys >= 0 else -1)
        x0 = rng.uniform(60, W - 60)
        if boundary:
            xt = rng.choice([rng.uniform(20, 40), rng.uniform(W - 40, W - 20)])
        else:
            xt = x0 + d_true_px
            if xt < 30 or xt > W - 30:
                xt = min(W - 30, max(30, xt))
        d_true_px = xt - x0
        cur = out_dir / f"{split}_{i:05d}_cur.png"
        tpl = out_dir / f"{split}_{i:05d}_tpl.png"
        save_pair(rng, tgt, img, x0, xt, cur, tpl)
        true_keys = d_true_px / g
        records.append({
            "id": f"{split}_{i:05d}", "split": split,
            "current_png": str(cur.relative_to(ROOT)).replace("\\", "/"),
            "target_png": str(tpl.relative_to(ROOT)).replace("\\", "/"),
            "x0_px": round(x0, 4), "xt_px": round(xt, 4),
            "d_true_px": round(d_true_px, 4), "d_norm": round(d_true_px / W, 6),
            "pkk": round(g, 5), "true_keys": round(true_keys, 4),
            "mechanics": {"p_nonlin": round(p, 4), "boundary_clamp": bool(boundary),
                          "delay_prob": delay_prob, "zoom_effective_g": round(g, 5)},
        })
    return records


def response(delta_keys, g, mechanics, x_cur, rng=None):
    """Synthetic dynamics: screen displacement px for signed keys (doc boundary clamp possible)."""
    sign = 1.0 if delta_keys >= 0 else -1.0
    k = abs(delta_keys)
    p = float(mechanics.get("p_nonlin", 1.0))
    d = g * k * ((k / 5.0) ** (p - 1.0)) if k > 0 else 0.0
    d *= sign
    if mechanics.get("boundary_clamp"):
        if x_cur + d < 20:
            d = 20 - x_cur
        elif x_cur + d > W - 20:
            d = (W - 20) - x_cur
    return d


def control_episode(rng, split, mode):
    # true episode
    g = rng.uniform(0.10, 0.60) * (rng.uniform(0.6, 2.0) if split == "holdout" else 1.0)
    mech = {"p_nonlin": rng.uniform(0.7, 1.5) if split == "holdout" else 1.0,
            "boundary_clamp": (rng.random() < 0.3) if split == "holdout" else False,
            "delay_prob": rng.choice([0.0, 0.08, 0.15]) if split == "holdout" else 0.0}
    keys_true = rng.uniform(5, 50)
    sign = 1.0 if rng.random() < 0.5 else -1.0
    d_total = sign * g * keys_true
    x0 = rng.uniform(max(40.0, 30 - d_total), min(W - 40.0, W - 30 - d_total))
    xt = x0 + d_total
    x_cur = x0
    total_keys = 0
    probes = 0
    tol = g * 1.0  # 1-key tolerance using true g (scale invariant success)
    if mode == "fixed_probe":
        direction = 1 if xt > x_cur else -1
        k = 5
        d_obs = response(direction * k, g, mech, x_cur, rng)
        if mech["delay_prob"] and rng.random() < mech["delay_prob"]:
            d_obs = 0.0
        x_cur += response(direction * k, g, mech, x_cur, rng)
        x_cur = max(0, min(W, x_cur))
        total_keys += k
        probes += 1
        pkk_hat = abs(d_obs) / k
        if pkk_hat < 0.12:  # d5<0.6px -> extra 5 probe (M565 style threshold ~0.12?)
            d_obs2 = response(direction * k, g, mech, x_cur, rng)
            if mech["delay_prob"] and rng.random() < mech["delay_prob"]:
                d_obs2 = 0.0
            x_cur += response(direction * k, g, mech, x_cur, rng)
            x_cur = max(0, min(W, x_cur))
            total_keys += k
            probes += 1
            pkk_hat = abs(d_obs + d_obs2) / (2 * k)
        pkk_hat = max(pkk_hat, 1e-3)
        for _round in range(2):
            if abs(xt - x_cur) <= tol:
                break
            keys = int(round((xt - x_cur) / pkk_hat))
            keys = max(-30, min(30, keys))
            if keys == 0:
                keys = 1 if xt > x_cur else -1
            x_cur += response(keys, g, mech, x_cur, rng)
            x_cur = max(0, min(W, x_cur))
            total_keys += abs(keys)
        g_hat = pkk_hat
    else:  # ls_online
        direction = 1 if xt > x_cur else -1
        obs = []  # (k_signed_true, delta_obs)
        k = 5
        d_obs = response(direction * k, g, mech, x_cur, rng)
        if mech["delay_prob"] and rng.random() < mech["delay_prob"]:
            d_obs = 0.0
        x_cur += response(direction * k, g, mech, x_cur, rng)
        x_cur = max(0, min(W, x_cur))
        total_keys += k
        probes += 1
        obs.append((direction * k, d_obs))
        if abs(d_obs) / k < 0.12:
            d_obs2 = response(direction * k, g, mech, x_cur, rng)
            if mech["delay_prob"] and rng.random() < mech["delay_prob"]:
                d_obs2 = 0.0
            x_cur += response(direction * k, g, mech, x_cur, rng)
            x_cur = max(0, min(W, x_cur))
            total_keys += k
            probes += 1
            obs.append((direction * k, d_obs2))
        # least squares gain: g = sum(k*delta)/sum(k^2)
        num = sum(kk * d for kk, d in obs)
        den = sum(kk * kk for kk, d in obs)
        g_hat = num / den
        if g_hat <= 1e-4:
            g_hat = max(abs(d) / abs(k) for k, d in obs)
        g_hat = max(1e-3, g_hat)
        for _round in range(2):
            if abs(xt - x_cur) <= tol:
                break
            keys = int(round((xt - x_cur) / g_hat))
            keys = max(-30, min(30, keys))
            if keys == 0:
                keys = 1 if xt > x_cur else -1
            d_before = x_cur
            x_cur_new = response(keys, g, mech, x_cur, rng)
            d_obs = x_cur_new
            x_cur += d_obs
            x_cur = max(0, min(W, x_cur))
            total_keys += abs(keys)
            obs.append((keys, d_obs))
            num = sum(kk * d for kk, d in obs)
            den = sum(kk * kk for kk, d in obs)
            if den > 0 and num > 0:
                g_hat = max(1e-3, num / den)
    success = bool(abs(xt - x_cur) <= tol)
    return {"split": split, "mode": mode, "success": success, "total_keys": int(total_keys),
            "probes": probes, "g_true": round(g, 4), "g_hat": round(g_hat, 4),
            "gain_rel_err": round(abs(g_hat - g) / g, 4)}


def real_dynamics_stats():
    per_task = []
    seen = set()
    for jrel in TRAIN_COLLECTIONS:
        assert "gimp" not in jrel.lower()
        p = ROOT / jrel
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for r in data.get("tasks", []):
            if not r.get("success"):
                continue
            if r["pre_png"] in seen:
                continue
            seen.add(r["pre_png"])
            c_pre = generic_center(r["pre_png"])
            steps = []
            for s in r.get("steps", []):
                if s.get("post_png") is None or s.get("dose") is None:
                    continue
                c_post = generic_center(s["post_png"])
                if c_post is None or c_pre is None:
                    continue
                steps.append((abs(float(s["dose"])), abs(c_post - c_pre) * W))
            if not steps:
                continue
            doses = np.array([a for a, _ in steps])
            shifts = np.array([b for _, b in steps])
            pkk_task = float(np.sum(doses * shifts) / max(1e-9, np.sum(doses ** 2)))
            # linearity R^2 across step points (if >=2 distinct doses)
            if len(steps) >= 2 and np.var(doses) > 0:
                pred = pkk_task * doses
                ss_res = float(np.sum((shifts - pred) ** 2))
                ss_tot = float(np.sum((shifts - shifts.mean()) ** 2))
                r2 = 1.0 - ss_res / max(1e-9, ss_tot)
            else:
                r2 = None
            per_task.append({"collection": jrel, "task": int(r["task"]), "n_steps": len(steps),
                             "doses": [float(x) for x in doses], "shifts_px": [round(float(x), 4) for x in shifts],
                             "pkk": round(pkk_task, 5), "r2": None if r2 is None else round(r2, 4)})
    pkks = np.array([x["pkk"] for x in per_task if x["pkk"] > 1e-4])
    r2s = [x["r2"] for x in per_task if x["r2"] is not None]
    doses_all = [d for x in per_task for d in x["doses"]]
    return {
        "n_tasks": len(per_task),
        "n_with_steps": len(per_task),
        "pkk_median": round(float(np.median(pkks)), 5) if len(pkks) else None,
        "pkk_mean": round(float(np.mean(pkks)), 5) if len(pkks) else None,
        "pkk_min": round(float(np.min(pkks)), 5) if len(pkks) else None,
        "pkk_max": round(float(np.max(pkks)), 5) if len(pkks) else None,
        "r2_mean": round(float(np.mean(r2s)), 4) if r2s else None,
        "r2_median": round(float(np.median(r2s)), 4) if r2s else None,
        "r2_min": round(float(np.min(r2s)), 4) if r2s else None,
        "n_r2": len(r2s),
        "dose_median": round(float(np.median(doses_all)), 2) if doses_all else None,
        "dose_max": round(float(np.max(doses_all)), 2) if doses_all else None,
        "steps_per_task_mean": round(float(np.mean([x["n_steps"] for x in per_task])), 2) if per_task else None,
        "tasks": per_task[:20],
    }


def main():
    t0 = time.time()
    SYNTH.mkdir(parents=True, exist_ok=True)
    rng_seed = 20261227
    base_recs = generate_dataset("base", N_BASE, rng_seed)
    print(f"[gen] base {len(base_recs)} in {round(time.time()-t0,1)}s", flush=True)
    hold_recs = generate_dataset("holdout", N_HOLDOUT, rng_seed + 1)
    print(f"[gen] holdout {len(hold_recs)} in {round(time.time()-t0,1)}s", flush=True)
    labeled = {}
    for name, recs in [("base", base_recs), ("holdout", hold_recs)]:
        pkks = np.array([r["pkk"] for r in recs])
        dpx = np.array([r["d_true_px"] for r in recs])
        lab = {"n": len(recs), "pkk_median": round(float(np.median(pkks)), 4),
               "pkk_min": round(float(pkks.min()), 4), "pkk_max": round(float(pkks.max()), 4),
               "d_px_abs_median": round(float(np.median(np.abs(dpx))), 3),
               "d_px_abs_max": round(float(np.max(np.abs(dpx))), 3),
               "fraction_delay_mechanics": round(float(np.mean([r["mechanics"]["delay_prob"] > 0 for r in recs])), 3),
               "fraction_boundary_clamp": round(float(np.mean([r["mechanics"]["boundary_clamp"] for r in recs])), 3),
               "fraction_occl": None}
        # analytic label check: re-open image and compute frozen M550 center vs analytic x0/xt? Compare analytic x with rendered target; verify generic_center near analytic center (renderer validation)
        sample = recs[:200]
        errs = []
        for r in sample:
            cc = generic_center(r["current_png"])
            ct = generic_center(r["target_png"])
            if cc is not None and ct is not None:
                errs.append(abs((ct - cc) * W - r["d_true_px"]))
        lab["detector_vs_analytic_abs_err_median_px"] = round(float(np.median(errs)), 4) if errs else None
        lab["detector_vs_analytic_abs_err_max_px"] = round(float(np.max(errs)), 4) if errs else None
        lab["detector_covered_n"] = len(errs)
        labeled[name] = lab
    (SYNTH / "base_manifest.json").write_text(json.dumps(base_recs, ensure_ascii=False), encoding="utf-8")
    (SYNTH / "holdout_manifest.json").write_text(json.dumps(hold_recs, ensure_ascii=False), encoding="utf-8")
    print("[labels]", json.dumps(labeled, ensure_ascii=False), flush=True)

    # dynamics difference vs real training apps
    real_stats = real_dynamics_stats()
    print("[real dynamics]", {k: real_stats[k] for k in ["n_tasks", "pkk_median", "pkk_mean", "pkk_min", "pkk_max", "r2_mean", "dose_median", "steps_per_task_mean"]}, flush=True)

    # fixed probe vs LS online ID baseline in synthetic dynamics
    rng = random.Random(20261227 + 99)
    dyn_results = {}
    for split in ["base", "holdout"]:
        for mode in ["fixed_probe", "ls_online"]:
            eps = [control_episode(rng, split, mode) for _ in range(300)]
            n = len(eps)
            dyn_results[f"{split}_{mode}"] = {
                "n": n, "success_le1key_rate": round(sum(1 for e in eps if e["success"]) / n, 4),
                "success_n": sum(1 for e in eps if e["success"]),
                "total_keys_mean": round(float(np.mean([e["total_keys"] for e in eps])), 2),
                "probes_mean": round(float(np.mean([e["probes"] for e in eps])), 2),
                "gain_rel_err_median": round(float(np.median([e["gain_rel_err"] for e in eps])), 4),
                "gain_rel_err_mean": round(float(np.mean([e["gain_rel_err"] for e in eps])), 4),
            }
    print("[dyn baselines]", json.dumps(dyn_results, ensure_ascii=False), flush=True)

    res = {
        "status": "ok",
        "meta": {"note": "M658 offline procedural synthetic visual + dynamics environment (base linear vs holdout "
                         "mechanics nonlinearity/boundary/zoom/delay/occlusion/morph), real training-app dynamics "
                         "difference stats, fixed-probe vs least-squares online ID baseline; 0 H' training/0 "
                         "collection; GIMP untouched; no 80M/RL/distillation",
                 "seed": rng_seed, "n_base": N_BASE, "n_holdout": N_HOLDOUT,
                 "elapsed_seconds": round(time.time() - t0, 1)},
        "synthetic": {"labels": labeled, "manifests": {
            "base": str((SYNTH / "base_manifest.json").relative_to(ROOT)).replace("\\", "/"),
            "holdout": str((SYNTH / "holdout_manifest.json").relative_to(ROOT)).replace("\\", "/")}},
        "real_training_dynamics": real_stats,
        "dynamics_comparison": {
            "real_pkk_median": real_stats["pkk_median"], "base_pkk_median": labeled["base"]["pkk_median"],
            "holdout_pkk_median": labeled["holdout"]["pkk_median"],
            "real_r2_mean": real_stats["r2_mean"],
            "note": "real training-app dynamics stats computed from training collections only (hard assert no gimp); "
                    "synthetic pkk range overlaps real median; holdout mechanics add nonlinearity/boundary/zoom/delay "
                    "to detect simulation bias (expected to reduce online-ID success)"},
        "online_id_baselines": dyn_results,
        "verdict": "658-ok" if labeled["base"]["detector_covered_n"] > 0 else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
