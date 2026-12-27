"""M660 Part A: synthetic closed-loop with realistic traditional vision + online system ID.
Uses M658 synthetic renderer/dynamics (base linear vs holdout mechanics). Vision measurements are
template_match / phase_correlation / M550 centroid on rendered frames (not analytic). Controller:
fixed probe vs least-squares online gain update, up to 3 closed-loop rounds.
0 training, 0 collection. Prereg: results/paper/M660_PREREG.md.
"""
import json
import math
import random
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(r"D:\work\code\nanoGPT")
import sys
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m658_synth_env import make_scene, draw_target, response, W, H  # noqa: E402

OUT = ROOT / "results/computer_use/m660_synth_closed_loop.json"
N_EP = 150


def bbox_center_rgb(arr):
    hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)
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
        touches = bool(x <= 0 or y <= 0 or x + ww >= W or y + hh >= H)
        cands.append((k, area, touches))
    if not cands:
        return None, None
    interior = [c for c in cands if not c[2]]
    pool = interior if interior else cands
    k = max(pool, key=lambda c: c[1])[0]
    x, y, ww, hh = [int(stats[k, i]) for i in range(4)]
    return float(cents[k][0]), (x, y, ww, hh)


def render(base_img, tgt, x_px, y_pos):
    im = base_img.copy()
    draw_target(im, tgt, x_px, y_pos)
    if tgt["blur"]:
        im = im.filter(ImageFilter.GaussianBlur(tgt["blur"]))
    a = np.asarray(im).astype(np.int16) + np.random.randint(-5, 6, size=(H, W, 3), dtype=np.int16)
    return np.clip(a, 0, 255).astype(np.uint8)


def phase_d_px(cur, tpl):
    a = cv2.cvtColor(cur, cv2.COLOR_RGB2GRAY).astype(np.float32)
    b = cv2.cvtColor(tpl, cv2.COLOR_RGB2GRAY).astype(np.float32)
    win = cv2.createHanningWindow((W, H), cv2.CV_32F)
    (dx, dy), _ = cv2.phaseCorrelate(a, b, win)
    return float(dx)


def template_d_px(cur, tpl):
    c_tpl, bbox = bbox_center_rgb(tpl)
    if bbox is None:
        return phase_d_px(cur, tpl), "phase_fallback"
    x, y, ww, hh = bbox
    m = 3
    x0, y0 = max(0, x - m), max(0, y - m)
    x1, y1 = min(W, x + ww + m), min(H, y + hh + m)
    tg = cv2.cvtColor(tpl, cv2.COLOR_RGB2GRAY)[y0:y1, x0:x1]
    cg = cv2.cvtColor(cur, cv2.COLOR_RGB2GRAY)
    res = cv2.matchTemplate(cg, tg, cv2.TM_CCOEFF_NORMED)
    _, maxv, _, maxloc = cv2.minMaxLoc(res)
    if maxv < 0.15:
        return phase_d_px(cur, tpl), "phase_fallback"
    mx, my = maxloc
    center_cur_px = mx + (x - x0) + ww / 2.0
    center_tpl_px = x + ww / 2.0
    return float(center_tpl_px - center_cur_px), "tm"


def centroid_d_px(cur, tpl):
    c_cur, _ = bbox_center_rgb(cur)
    c_tpl, _ = bbox_center_rgb(tpl)
    if c_cur is None or c_tpl is None:
        return None
    return float(c_tpl - c_cur)


def make_episode(rng, split):
    g = rng.uniform(0.10, 0.60) * (rng.uniform(0.6, 2.0) if split == "holdout" else 1.0)
    mech = {"p_nonlin": rng.uniform(0.7, 1.5) if split == "holdout" else 1.0,
            "boundary_clamp": (rng.random() < 0.25) if split == "holdout" else False,
            "delay_prob": rng.choice([0.0, 0.08, 0.15]) if split == "holdout" else 0.0}
    keys_true = rng.uniform(5, 40)
    sign = 1.0 if rng.random() < 0.5 else -1.0
    d_total = sign * g * keys_true
    x0 = rng.uniform(max(50.0, 40 - d_total), min(W - 50.0, W - 40 - d_total))
    xt = x0 + d_total
    base_img, tgt, tb_h = make_scene(rng)
    y_pos = rng.uniform(0.55, 0.75) * H
    return {"g": g, "mech": mech, "x0": x0, "xt": xt, "base": base_img, "tgt": tgt, "y": y_pos}


def run_episode(rng, split, vision, mode):
    ep = make_episode(rng, split)
    g, mech, xt, base_img, tgt, y_pos = ep["g"], ep["mech"], ep["xt"], ep["base"], ep["tgt"], ep["y"]
    x_cur = ep["x0"]
    tol_true = g * 1.0
    cur_img = render(base_img, tgt, x_cur, y_pos)
    tpl_img = render(base_img, tgt, xt, y_pos)
    if vision == "template_match":
        d_meas, _ = template_d_px(cur_img, tpl_img)
    elif vision == "phase_correlation":
        d_meas = phase_d_px(cur_img, tpl_img)
    else:
        d_meas = centroid_d_px(cur_img, tpl_img)
    if d_meas is None or not np.isfinite(d_meas):
        return {"success": False, "total_keys": 0, "rounds": 0, "probes": 0, "error": "vision_fail"}
    total_keys, probes, rounds = 0, 0, 0

    def do_action(keys):
        nonlocal x_cur, cur_img, d_meas, total_keys
        x_prev = x_cur
        x_cur = max(0.0, min(float(W), x_cur + response(keys, g, mech, x_cur, rng)))
        total_keys += abs(int(keys))
        # possible stale screenshot (delay mechanics)
        if mech["delay_prob"] and rng.random() < mech["delay_prob"]:
            obs_img = render(base_img, tgt, x_prev, y_pos)
        else:
            obs_img = render(base_img, tgt, x_cur, y_pos)
        cur_img = obs_img
        if vision == "template_match":
            d_new, _ = template_d_px(cur_img, tpl_img)
        elif vision == "phase_correlation":
            d_new = phase_d_px(cur_img, tpl_img)
        else:
            d_new = centroid_d_px(cur_img, tpl_img)
        old = d_meas
        d_meas = d_new
        return None if d_new is None else (old - d_new)

    # initial probe: k=5 direction sign(d_meas)
    direction = 1 if d_meas > 0 else -1
    obs = []  # (k_signed, delta_center_px)
    dc = do_action(direction * 5)
    probes += 1
    if dc is not None:
        obs.append((direction * 5, dc))
    if abs(dc if dc is not None else 0.0) < 0.6:
        dc2 = do_action(direction * 5)
        probes += 1
        if dc2 is not None:
            obs.append((direction * 5, dc2))
    num = sum(k * d for k, d in obs)
    den = sum(k * k for k, d in obs)
    g_hat = num / den if den > 0 and num > 1e-4 else max(1e-3, (abs(obs[-1][1]) / 5.0 if obs else 0.1))
    g_hat = max(1e-3, g_hat)
    for rnd in range(3):
        if d_meas is None:
            break
        if abs(d_meas) <= max(0.5, g_hat * 0.5):
            break
        keys = int(round(d_meas / g_hat))
        keys = max(-30, min(30, keys))
        if keys == 0:
            keys = 1 if d_meas > 0 else -1
        dc = do_action(keys)
        rounds += 1
        if mode == "ls_online" and dc is not None:
            obs.append((keys, dc))
            num = sum(k * d for k, d in obs)
            den = sum(k * k for k, d in obs)
            if den > 0 and num > 1e-4:
                g_hat = max(1e-3, num / den)
    success = bool(abs(xt - x_cur) <= tol_true)
    return {"success": success, "total_keys": int(total_keys), "rounds": rounds, "probes": int(probes),
            "g_true": round(g, 4), "g_hat": round(g_hat, 4),
            "gain_rel_err": round(abs(g_hat - g) / g, 4) if g > 0 else None}


def main():
    t0 = time.time()
    rng = random.Random(20261227 + 7)
    np.random.seed(20261227 + 7)
    out = {}
    for split in ["base", "holdout"]:
        for vision in ["template_match", "phase_correlation", "centroid_M550"]:
            for mode in ["fixed_probe", "ls_online"]:
                eps = [run_episode(rng, split, vision, mode) for _ in range(N_EP)]
                n = len(eps)
                k = f"{split}_{vision}_{mode}"
                out[k] = {
                    "n": n,
                    "success_le1key_rate": round(sum(1 for e in eps if e["success"]) / n, 4),
                    "success_n": sum(1 for e in eps if e["success"]),
                    "total_keys_mean": round(float(np.mean([e["total_keys"] for e in eps])), 2),
                    "rounds_mean": round(float(np.mean([e["rounds"] for e in eps])), 2),
                    "probes_mean": round(float(np.mean([e["probes"] for e in eps])), 2),
                    "gain_rel_err_median": round(float(np.median([e["gain_rel_err"] for e in eps if e.get("gain_rel_err") is not None])), 4),
                    "errors": sum(1 for e in eps if e.get("error")),
                }
                print(k, out[k], flush=True)
    res = {"status": "ok",
           "meta": {"note": "M660 synthetic closed-loop with realistic traditional vision measurements "
                            "(template_match/phase_correlation/centroid_M550 on rendered frames, not analytic) + "
                            "fixed-probe vs LS online ID, 150 episodes/config, M658 base vs holdout mechanics; "
                            "0 train/0 collect",
                    "n_episodes": N_EP, "elapsed_seconds": round(time.time() - t0, 1)},
           "results": out,
           "verdict": "660-synth-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[done]", round(time.time() - t0, 1), flush=True)
    print(f"[out] {OUT}")


if __name__ == "__main__":
    main()
