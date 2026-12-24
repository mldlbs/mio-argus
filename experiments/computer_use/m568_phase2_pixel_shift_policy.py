"""M568: H' Phase-2 Option B (representation/action reconstitution): same 129-sample cross-app protocol and
same Phase1DualFrameNet 13.7M architecture, but regress scale-invariant normalized target-center displacement
d_c_norm = c_target - c_current (generic M550 border-ignore detector, no labels/oracle) instead of app-specific
key dose. GIMP holdout evaluation-only (never loaded in training). Prereg: results/paper/M568_PREREG.md.
1 training run (~6min GPU), 0 collection, no app launches.
"""
import argparse
import json
import random
import time
from pathlib import Path
import sys

import cv2
import numpy as np
import torch
import torch.nn as nn

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m552_phase1_train_prep import build_model, TRAIN_APPS, HOLDOUT_APP, IMG_W, IMG_H, SEED, BATCH, LR  # noqa: E402

EPOCHS = 400
SCALE = 100.0  # y = d_c_norm * SCALE (keeps regression target O(1-13))
OUT = ROOT / "results/computer_use/m568_phase2_pixel_shift_policy.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_m568.pt"
GIMP_JSON = ROOT / "results/computer_use/m551_phase1_gimp_collection.json"
M565_JSON = ROOT / "results/computer_use/m565_gimp_robust_visual_servoing_live.json"
APP_PX_PER_KEY = {"scribus_v1": 0.296, "inkscape_v7": 1.096, "blender_v1": 3.537}  # M561 generic detector medians


def generic_center(rel):
    """Frozen M550 border-ignore saturated-foreground detector center (normalized width)."""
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


def load_pair(cur_rel, tpl_rel):
    a = cv2.imread(str(ROOT / cur_rel))
    b = cv2.imread(str(ROOT / tpl_rel))
    if a is None or b is None:
        raise RuntimeError(f"missing image {cur_rel} or {tpl_rel}")
    a = cv2.cvtColor(a, cv2.COLOR_BGR2RGB)
    b = cv2.cvtColor(b, cv2.COLOR_BGR2RGB)
    if a.shape[:2] != (IMG_H, IMG_W):
        a = cv2.resize(a, (IMG_W, IMG_H))
    if b.shape[:2] != (IMG_H, IMG_W):
        b = cv2.resize(b, (IMG_W, IMG_H))
    x = np.concatenate([a, b], axis=2).astype(np.float32) / 255.0
    return torch.from_numpy(np.transpose(x, (2, 0, 1)))


def build_labeled_samples():
    """Same 129 samples as M552/M555 (pre + post states from 3 train apps); label = generic detector center diff."""
    samples, per_app = [], {}
    n_per_app_expected = {"inkscape_v7": 44, "scribus_v1": 45, "blender_v1": 40}
    for app in TRAIN_APPS:
        assert "gimp" not in json.dumps(app).lower()
        data = json.loads((ROOT / app["json"]).read_text(encoding="utf-8"))
        cnt_pre = cnt_post = 0
        for r in data.get("tasks", []):
            if not r.get("success"):
                continue
            assert app["name"] in json.dumps(r.get("pre_png", "")), r.get("pre_png")
            assert "gimp" not in json.dumps(r).lower(), "GIMP reference found in training task row"
            start_x, target_x = float(r["start_x"]), float(r["target_x"])
            step = float(app["step_per_key"])
            c_tpl = generic_center(r["target_template_png"])
            if r.get("pre_png") and r.get("target_template_png"):
                c_cur = generic_center(r["pre_png"])
                assert c_cur is not None and c_tpl is not None, r.get("pre_png")
                samples.append({"app": app["name"], "task": int(r["task"]), "frame_kind": "pre", "step": step,
                                "current_png": r["pre_png"], "target_png": r["target_template_png"],
                                "c_cur": c_cur, "c_tgt": c_tpl, "d_norm": c_tpl - c_cur,
                                "x_cur": start_x, "target_x": target_x})
                cnt_pre += 1
            for s in r.get("steps", []):
                xa = s.get("x_after")
                if s.get("post_png") and r.get("target_template_png") and xa is not None:
                    c_cur = generic_center(s["post_png"])
                    assert c_cur is not None, s["post_png"]
                    samples.append({"app": app["name"], "task": int(r["task"]), "frame_kind": f"post{s.get('step')}",
                                    "step": step, "current_png": s["post_png"],
                                    "target_png": r["target_template_png"],
                                    "c_cur": c_cur, "c_tgt": c_tpl, "d_norm": c_tpl - c_cur,
                                    "x_cur": float(xa), "target_x": target_x})
                    cnt_post += 1
        per_app[app["name"]] = {"n_pre": cnt_pre, "n_post": cnt_post, "n_total": cnt_pre + cnt_post}
    assert len(samples) == 129, len(samples)
    for k, v in n_per_app_expected.items():
        assert per_app[k]["n_total"] == v, (k, per_app[k], v)
    return samples, per_app


def predict_norm(model, cur_rel, tpl_rel, dev):
    model.eval()
    with torch.no_grad():
        x = load_pair(cur_rel, tpl_rel).unsqueeze(0).to(dev)
        return float(model(x).item()) / SCALE


def clamp_dose(v):
    return int(max(-15, min(15, int(round(v)))))


def eval_samples(model, samples, dev, pkk_map, holdout=False):
    rows = []
    for s in samples:
        d_pred = predict_norm(model, s["current_png"], s["target_png"], dev)
        d_true = float(s["d_norm"])
        pkk = float(pkk_map[s["app"]]) if isinstance(pkk_map, dict) else 0.202
        err_px = abs(d_pred - d_true) * IMG_W
        err_keys = err_px / pkk
        pred_keys = d_pred * IMG_W / pkk
        true_keys = (s["target_x"] - s["x_cur"]) / s["step"]
        rows.append({"app": s["app"], "task": s["task"], "frame_kind": s["frame_kind"],
                     "d_true": round(d_true, 6), "d_pred": round(d_pred, 6),
                     "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                     "pred_keys": round(pred_keys, 3), "true_keys": round(true_keys, 3),
                     "abs_key_err_raw": round(abs(pred_keys - true_keys), 3),
                     "abs_key_err_clamped": abs(clamp_dose(pred_keys) - clamp_dose(true_keys)),
                     "le1key": bool(err_keys <= 1.0)})
    n = len(rows)
    if n == 0:
        return {"n": 0}
    exact_c = sum(1 for r in rows if r["abs_key_err_clamped"] == 0) / n
    hit1_c = sum(1 for r in rows if r["abs_key_err_clamped"] <= 1) / n
    mae_c = sum(r["abs_key_err_clamped"] for r in rows) / n
    mae_raw = sum(r["abs_key_err_raw"] for r in rows) / n
    le1 = sum(1 for r in rows if r["le1key"]) / n
    return {"n": n, "holdout": bool(holdout),
            "visual_err_px_mae": round(sum(r["err_px"] for r in rows) / n, 4),
            "visual_err_px_max": round(max(r["err_px"] for r in rows), 4),
            "visual_err_keys_mae": round(sum(r["err_keys"] for r in rows) / n, 3),
            "visual_le1key_rate": round(le1, 4),
            "key_mae_unclamped": round(mae_raw, 3),
            "key_dose_exact_clamped15": round(exact_c, 4),
            "key_dose_hit1_clamped15": round(hit1_c, 4),
            "key_mae_clamped15": round(mae_c, 3),
            "rows": rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    samples, per_app = build_labeled_samples()
    assert not any("gimp" in json.dumps(s).lower() for s in samples)
    print(f"[samples] n={len(samples)} per_app={per_app}", flush=True)
    if args.dry_run:
        print("[dry-run] skip training; label stats d_norm min/max:",
              min(s["d_norm"] for s in samples), max(s["d_norm"] for s in samples), flush=True)
        return
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, n_params = build_model()
    model = model.to(dev)
    xs = torch.stack([load_pair(s["current_png"], s["target_png"]) for s in samples])
    ys = torch.tensor([s["d_norm"] * SCALE for s in samples], dtype=torch.float32)
    xs, ys = xs.to(dev), ys.to(dev)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    loss_fn = nn.MSELoss()
    hist = []
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(xs.shape[0], device=dev)
        tot = 0.0
        nb = 0
        for i in range(0, xs.shape[0], BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad()
            pred = model(xs[idx])
            loss = loss_fn(pred, ys[idx])
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        if ep == 0 or (ep + 1) % 10 == 0 or ep == EPOCHS - 1:
            avg = round(tot / nb, 6)
            hist.append({"epoch": ep + 1, "loss": avg})
            print(f"[epoch {ep+1}/{EPOCHS}] loss={avg}", flush=True)
    train_s = round(time.time() - t_train, 2)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "Phase1DualFrameNet",
                "n_params": n_params, "input": "[B,6,248,392]", "scale": SCALE,
                "output": "d_c_norm*100 (normalized target-center displacement)",
                "seed": SEED, "epochs": EPOCHS, "batch": BATCH, "lr": LR,
                "version": "m568_phase2_pixelshift_400ep"}, CKPT)
    # GIMP holdout eval (20 tasks, evaluation-only, px_per_key from M565 generic robust probes)
    gdata = json.loads(GIMP_JSON.read_text(encoding="utf-8"))
    m565 = json.loads(M565_JSON.read_text(encoding="utf-8"))
    pkk_gimp = {int(t["task"]): float(t["px_per_key"]) for t in m565["tasks"] if t.get("px_per_key")}
    gsamples = []
    for r in gdata["tasks"]:
        if not r.get("success"):
            continue
        c_pre = generic_center(r["pre_png"])
        c_tpl = generic_center(r["target_template_png"])
        if c_pre is None or c_tpl is None:
            continue
        tid = int(r["task"])
        gsamples.append({"app": "gimp_v1", "task": tid, "frame_kind": "pre",
                         "step": 1.0, "current_png": r["pre_png"], "target_png": r["target_template_png"],
                         "c_cur": c_pre, "c_tgt": c_tpl, "d_norm": c_tpl - c_pre,
                         "x_cur": float(r["start_x"]), "target_x": float(r["target_x"]),
                         "pkk": pkk_gimp.get(tid, 0.202)})
    # per-task pkk handling inside eval_samples requires map by task; do manual loop here
    g_rows = []
    for s in gsamples:
        d_pred = predict_norm(model, s["current_png"], s["target_png"], dev)
        d_true = float(s["d_norm"])
        pkk = float(s["pkk"])
        err_px = abs(d_pred - d_true) * IMG_W
        err_keys = err_px / pkk
        pred_keys = d_pred * IMG_W / pkk
        true_keys = (s["target_x"] - s["x_cur"]) / s["step"]
        zero_err_px = abs(0.0 - d_true) * IMG_W
        zero_err_keys = zero_err_px / pkk
        g_rows.append({"task": s["task"], "start_x": s["x_cur"], "target_x": s["target_x"],
                       "px_per_key": pkk, "d_true": round(d_true, 6), "d_pred": round(d_pred, 6),
                       "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                       "pred_keys": round(pred_keys, 3), "true_keys": round(true_keys, 3),
                       "abs_key_err_raw": round(abs(pred_keys - true_keys), 3),
                       "abs_key_err_clamped": abs(clamp_dose(pred_keys) - clamp_dose(true_keys)),
                       "zero_err_keys": round(zero_err_keys, 3),
                       "le1key": bool(err_keys <= 1.0)})
    n = len(g_rows)
    gimp_eval = {
        "n": n, "holdout": True,
        "visual_err_px_mae": round(sum(r["err_px"] for r in g_rows) / n, 4),
        "visual_err_px_max": round(max(r["err_px"] for r in g_rows), 4),
        "visual_err_keys_mae": round(sum(r["err_keys"] for r in g_rows) / n, 3),
        "visual_le1key_rate": round(sum(1 for r in g_rows if r["le1key"]) / n, 4),
        "key_mae_unclamped": round(sum(r["abs_key_err_raw"] for r in g_rows) / n, 3),
        "key_dose_exact_clamped15": round(sum(1 for r in g_rows if r["abs_key_err_clamped"] == 0) / n, 4),
        "key_dose_hit1_clamped15": round(sum(1 for r in g_rows if r["abs_key_err_clamped"] <= 1) / n, 4),
        "key_mae_clamped15": round(sum(r["abs_key_err_clamped"] for r in g_rows) / n, 3),
        "zero_dose_baseline_mae_clamped15": round(sum(abs(clamp_dose(r["true_keys"])) for r in g_rows) / n, 3),
        "zero_visual_error_keys_mae": round(sum(r["zero_err_keys"] for r in g_rows) / n, 3),
        "rows": g_rows,
    }
    train_evals = {}
    for app in TRAIN_APPS:
        asamp = [s for s in samples if s["app"] == app["name"]]
        train_evals[app["name"]] = eval_samples(model, asamp, dev, APP_PX_PER_KEY, holdout=False)
    final_loss = hist[-1]["loss"] if hist else None
    res = {
        "status": "ok",
        "meta": {"note": "M568 H' Phase-2 Option B: same 129-sample cross-app protocol + same Phase1DualFrameNet "
                         "13.7M architecture as M555, ONLY output changed from app-specific key dose to "
                         "scale-invariant normalized target-center displacement d_c_norm (generic M550 border-ignore "
                         "detector labels, no oracle); GIMP holdout evaluation-only; 1 train run, 0 collection",
                 "device": str(dev), "params": n_params, "seed": SEED, "epochs": EPOCHS, "batch": BATCH, "lr": LR,
                 "n_samples": len(samples), "per_app_samples": per_app,
                 "scale": SCALE, "train_seconds": train_s, "train_minutes": round(train_s / 60.0, 2),
                 "elapsed_seconds": round(time.time() - t_all, 1), "final_loss": final_loss,
                 "loss_history": hist, "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/")},
        "holdout_gimp_eval": gimp_eval,
        "train_apps_eval": train_evals,
        "verdict": "568-ok" if CKPT.exists() and gimp_eval.get("n") == 20 else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[gimp_eval]", json.dumps({k: v for k, v in gimp_eval.items() if k != "rows"}, ensure_ascii=False), flush=True)
    print("[train_eval]", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "rows"} for k, v in train_evals.items()}, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "train_s", train_s, "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
