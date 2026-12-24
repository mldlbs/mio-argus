"""M574: H' Phase-2 Option A data-scale trend test. Combined seed60+seed61+seed62 training data (387 samples from
Scribus/Inkscape/Blender only; GIMP holdout NEVER loaded in training, hard assert no gimp). Same
Phase1DualFrameNet 13.7M architecture and protocol (seed0/Batch16/LR3e-4/400ep/MSE) as M555/M568; trains
two policies: (A) key-dose target (M555 protocol), (B) scale-invariant pixel-shift d_c_norm (M568 protocol,
labels via frozen M550 border-ignore generic detector). Evaluate both on GIMP holdout 20 tasks offline.
Prereg: results/paper/M574_PREREG.md. 2 training runs, 0 collection, no app launches.
"""
import json
import random
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m552_phase1_train_prep import build_model, IMG_W, IMG_H, SEED, BATCH, LR, MAX_DOSE  # noqa: E402

EPOCHS = 400
SCALE = 100.0
OUT = ROOT / "results/computer_use/m574_option_a_retrain_seed62.json"
CKPT_KEY = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_dualnet_seed62_m574.pt"
CKPT_PIX = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_seed62_m574.pt"
GIMP_JSON = ROOT / "results/computer_use/m551_phase1_gimp_collection.json"
M565_JSON = ROOT / "results/computer_use/m565_gimp_robust_visual_servoing_live.json"

SOURCES = [
    {"app": "scribus_v1", "step": 1.0, "px_per_key": 0.296,
     "jsons": ["results/computer_use/m545_phase1_scribus_collection.json",
               "results/computer_use/m570_scribus_seed61_collection.json",
               "results/computer_use/m573_scribus_seed62_collection.json"]},
    {"app": "inkscape_v7", "step": 2.0, "px_per_key": 1.096,
     "jsons": ["results/computer_use/m547_phase1_inkscape_collection.json",
               "results/computer_use/m570_inkscape_seed61_collection.json",
               "results/computer_use/m573_inkscape_seed62_collection.json"]},
    {"app": "blender_v1", "step": 1.0, "px_per_key": 3.537,
     "jsons": ["results/computer_use/m549_phase1_blender_collection.json",
               "results/computer_use/m570_blender_seed61_collection.json",
               "results/computer_use/m573_blender_seed62_collection.json"]},
]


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


def clamp_dose(v):
    return int(max(-MAX_DOSE, min(MAX_DOSE, int(round(v)))))


def build_combined_samples():
    samples = []
    per_app = {}
    for src in SOURCES:
        app = src["app"]
        step = float(src["step"])
        cnt_pre = cnt_post = 0
        for jrel in src["jsons"]:
            assert "gimp" not in jrel.lower()
            data = json.loads((ROOT / jrel).read_text(encoding="utf-8"))
            for r in data.get("tasks", []):
                if not r.get("success"):
                    continue
                assert "gimp" not in json.dumps(r).lower(), "GIMP reference in training task"
                assert app in json.dumps(r.get("pre_png", "")), r.get("pre_png")
                c_tpl = generic_center(r["target_template_png"])
                assert c_tpl is not None, r["target_template_png"]
                target_x = float(r["target_x"])
                # pre state
                c_cur = generic_center(r["pre_png"])
                assert c_cur is not None, r["pre_png"]
                x_cur = float(r["start_x"])
                samples.append({
                    "app": app, "source_json": jrel, "task": int(r["task"]), "frame_kind": "pre",
                    "current_png": r["pre_png"], "target_png": r["target_template_png"],
                    "x_cur": x_cur, "target_x": target_x, "step": step,
                    "dose_y": clamp_dose((target_x - x_cur) / step) / float(MAX_DOSE),
                    "d_norm": c_tpl - c_cur, "c_cur": c_cur, "c_tgt": c_tpl,
                })
                cnt_pre += 1
                # post states
                for s in r.get("steps", []):
                    xa = s.get("x_after")
                    if not s.get("post_png") or xa is None:
                        continue
                    c_post = generic_center(s["post_png"])
                    assert c_post is not None, s["post_png"]
                    samples.append({
                        "app": app, "source_json": jrel, "task": int(r["task"]),
                        "frame_kind": f"post{s.get('step')}",
                        "current_png": s["post_png"], "target_png": r["target_template_png"],
                        "x_cur": float(xa), "target_x": target_x, "step": step,
                        "dose_y": clamp_dose((target_x - float(xa)) / step) / float(MAX_DOSE),
                        "d_norm": c_tpl - c_post, "c_cur": c_post, "c_tgt": c_tpl,
                    })
                    cnt_post += 1
        per_app[app] = {"n_pre": cnt_pre, "n_post": cnt_post, "n_total": cnt_pre + cnt_post}
    return samples, per_app


def train_one(name, xs, ys, dev, ckpt):
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    model, n_params = build_model()
    model = model.to(dev)
    y = ys.to(dev)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    loss_fn = nn.MSELoss()
    hist = []
    t0 = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(xs.shape[0], device=dev)
        tot = 0.0
        nb = 0
        for i in range(0, xs.shape[0], BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad()
            pred = model(xs[idx])
            loss = loss_fn(pred, y[idx])
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        if ep == 0 or (ep + 1) % 20 == 0 or ep == EPOCHS - 1:
            avg = round(tot / nb, 6)
            hist.append({"epoch": ep + 1, "loss": avg})
            print(f"[{name} epoch {ep+1}/{EPOCHS}] loss={avg}", flush=True)
    train_s = round(time.time() - t0, 2)
    ckpt.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "Phase1DualFrameNet", "n_params": n_params,
                "input": "[B,6,248,392]", "seed": SEED, "epochs": EPOCHS, "batch": BATCH, "lr": LR,
                "version": f"m574_{name}_seed62"}, ckpt)
    print(f"[{name}] trained {train_s}s params={n_params} final_loss={hist[-1]['loss']}", flush=True)
    model.eval()
    return model, n_params, train_s, hist


def predict_raw(model, cur_rel, tpl_rel, dev):
    with torch.no_grad():
        x = load_pair(cur_rel, tpl_rel).unsqueeze(0).to(dev)
        return float(model(x).item())


def eval_policies(key_model, pix_model, dev):
    # -------- GIMP holdout 20 tasks (evaluation only, no tuning) --------
    g = json.loads(GIMP_JSON.read_text(encoding="utf-8"))
    m565 = json.loads(M565_JSON.read_text(encoding="utf-8"))
    pkk_g = {int(t["task"]): float(t["px_per_key"]) for t in m565["tasks"] if t.get("px_per_key")}
    grow = []
    for r in g["tasks"]:
        if not r.get("success"):
            continue
        tid = int(r["task"])
        c_pre = generic_center(r["pre_png"])
        c_tpl = generic_center(r["target_template_png"])
        assert c_pre is not None and c_tpl is not None
        d_true = c_tpl - c_pre
        pkk = pkk_g.get(tid, 0.202)
        start_x, target_x = float(r["start_x"]), float(r["target_x"])
        true_keys = target_x - start_x
        true_dose = clamp_dose(true_keys)
        # key-dose policy (M555 metric)
        raw_k = predict_raw(key_model, r["pre_png"], r["target_template_png"], dev)
        pred_dose = clamp_dose(raw_k * MAX_DOSE)
        # pixel-shift policy (M568 metric)
        raw_p = predict_raw(pix_model, r["pre_png"], r["target_template_png"], dev)
        d_pred = raw_p / SCALE
        err_px = abs(d_pred - d_true) * IMG_W
        err_keys = err_px / pkk
        pred_keys = d_pred * IMG_W / pkk
        grow.append({
            "task": tid, "start_x": start_x, "target_x": target_x, "px_per_key": pkk,
            "true_keys": round(true_keys, 3), "true_dose": true_dose,
            "key_pred_dose": pred_dose, "key_abs_err": abs(pred_dose - true_dose),
            "d_true": round(d_true, 6), "d_pred": round(d_pred, 6),
            "visual_err_px": round(err_px, 4), "visual_err_keys": round(err_keys, 3),
            "pix_pred_keys": round(pred_keys, 3),
            "pix_abs_key_err_raw": round(abs(pred_keys - true_keys), 3),
            "pix_abs_key_err_clamped": abs(clamp_dose(pred_keys) - true_dose),
            "pix_le1key": bool(err_keys <= 1.0),
        })
    n = len(grow)
    gimp_key = {
        "n": n, "holdout": True,
        "dose_exact": round(sum(1 for x in grow if x["key_abs_err"] == 0) / n, 4),
        "dose_hit1": round(sum(1 for x in grow if x["key_abs_err"] <= 1) / n, 4),
        "mae_keys": round(sum(x["key_abs_err"] for x in grow) / n, 3),
        "zero_dose_baseline_mae_keys": round(sum(abs(x["true_dose"]) for x in grow) / n, 3),
        "rows": grow,
    }
    gimp_pix = {
        "n": n, "holdout": True,
        "visual_err_px_mae": round(sum(x["visual_err_px"] for x in grow) / n, 4),
        "visual_err_px_max": round(max(x["visual_err_px"] for x in grow), 4),
        "visual_err_keys_mae": round(sum(x["visual_err_keys"] for x in grow) / n, 3),
        "visual_le1key_rate": round(sum(1 for x in grow if x["pix_le1key"]) / n, 4),
        "key_mae_unclamped": round(sum(x["pix_abs_key_err_raw"] for x in grow) / n, 3),
        "key_dose_exact_clamped15": round(sum(1 for x in grow if x["pix_abs_key_err_clamped"] == 0) / n, 4),
        "key_dose_hit1_clamped15": round(sum(1 for x in grow if x["pix_abs_key_err_clamped"] <= 1) / n, 4),
        "key_mae_clamped15": round(sum(x["pix_abs_key_err_clamped"] for x in grow) / n, 3),
        "zero_dose_baseline_mae_clamped15": round(sum(abs(x["true_dose"]) for x in grow) / n, 3),
    }
    # -------- train apps combined eval (both policies) --------
    samples, _ = build_combined_samples()
    train_eval = {}
    for src in SOURCES:
        app = src["app"]
        step = float(src["step"])
        pkk = float(src["px_per_key"])
        rows = [s for s in samples if s["app"] == app]
        ke, pe = [], []
        for s in rows:
            true_dose = clamp_dose((s["target_x"] - s["x_cur"]) / step)
            raw_k = predict_raw(key_model, s["current_png"], s["target_png"], dev)
            pred_dose = clamp_dose(raw_k * MAX_DOSE)
            raw_p = predict_raw(pix_model, s["current_png"], s["target_png"], dev)
            d_pred = raw_p / SCALE
            err_px = abs(d_pred - float(s["d_norm"])) * IMG_W
            true_keys = (s["target_x"] - s["x_cur"]) / step
            pred_keys = d_pred * IMG_W / pkk
            ke.append({"abs": abs(pred_dose - true_dose), "true": true_dose})
            pe.append({"err_px": err_px, "err_keys": err_px / pkk,
                       "clamp": abs(clamp_dose(pred_keys) - true_dose),
                       "raw": abs(pred_keys - true_keys), "le1": err_px / pkk <= 1.0})
        napp = len(rows)
        train_eval[app] = {
            "n_samples": napp,
            "key_dose": {"dose_exact": round(sum(1 for x in ke if x["abs"] == 0) / napp, 4),
                         "dose_hit1": round(sum(1 for x in ke if x["abs"] <= 1) / napp, 4),
                         "mae_keys": round(sum(x["abs"] for x in ke) / napp, 3)},
            "pixel_shift": {"visual_err_px_mae": round(sum(x["err_px"] for x in pe) / napp, 4),
                            "visual_err_keys_mae": round(sum(x["err_keys"] for x in pe) / napp, 3),
                            "visual_le1key_rate": round(sum(1 for x in pe if x["le1"]) / napp, 4),
                            "key_mae_clamped15": round(sum(x["clamp"] for x in pe) / napp, 3),
                            "key_mae_unclamped": round(sum(x["raw"] for x in pe) / napp, 3)},
        }
    return gimp_key, gimp_pix, train_eval


def main():
    t_all = time.time()
    samples, per_app = build_combined_samples()
    print(f"[data] combined samples={len(samples)} per_app={per_app}", flush=True)
    assert len(samples) == 387, len(samples)
    for s in samples:
        assert "gimp" not in json.dumps(s).lower()
        assert "gimp" not in s["current_png"].lower() and "gimp" not in s["target_png"].lower()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    t_load = time.time()
    xs = torch.stack([load_pair(s["current_png"], s["target_png"]) for s in samples]).to(dev)
    ys_key = torch.tensor([s["dose_y"] for s in samples], dtype=torch.float32).to(dev)
    ys_pix = torch.tensor([s["d_norm"] * SCALE for s in samples], dtype=torch.float32).to(dev)
    load_s = round(time.time() - t_load, 2)
    print(f"[data] tensor={tuple(xs.shape)} load_s={load_s}", flush=True)
    key_model, n_params, key_s, key_hist = train_one("keydose", xs, ys_key, dev, CKPT_KEY)
    pix_model, _, pix_s, pix_hist = train_one("pixelshift", xs, ys_pix, dev, CKPT_PIX)
    gimp_key, gimp_pix, train_eval = eval_policies(key_model, pix_model, dev)
    res = {
        "status": "ok",
        "meta": {"note": "M574 H' Phase-2 Option A data-scale test: combined seed60+seed61+seed62 387 samples from 3 train "
                         "apps (GIMP holdout never loaded in training); same 13.7M Phase1DualFrameNet protocol; two "
                         "policies trained: key-dose (M555 protocol) and pixel-shift d_c_norm (M568 protocol); GIMP "
                         "holdout 20 tasks offline eval-only; 2 train runs, 0 collect",
                 "device": str(dev), "params": n_params, "seed": SEED, "epochs": EPOCHS, "batch": BATCH, "lr": LR,
                 "n_samples": len(samples), "per_app_samples": per_app, "load_seconds": load_s,
                 "key_train_seconds": key_s, "key_train_minutes": round(key_s / 60.0, 2),
                 "pix_train_seconds": pix_s, "pix_train_minutes": round(pix_s / 60.0, 2),
                 "elapsed_seconds": round(time.time() - t_all, 1),
                 "key_final_loss": key_hist[-1]["loss"], "pix_final_loss": pix_hist[-1]["loss"],
                 "key_loss_history": key_hist, "pix_loss_history": pix_hist,
                 "checkpoint_key": str(CKPT_KEY.relative_to(ROOT)).replace("\\", "/"),
                 "checkpoint_pix": str(CKPT_PIX.relative_to(ROOT)).replace("\\", "/")},
        "holdout_gimp_eval": {"key_dose_policy": gimp_key, "pixel_shift_policy": gimp_pix},
        "train_apps_eval": train_eval,
        "verdict": "574-train-ok" if (CKPT_KEY.exists() and CKPT_PIX.exists() and gimp_key["n"] == 20) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[gimp key]", json.dumps({k: v for k, v in gimp_key.items() if k != "rows"}, ensure_ascii=False), flush=True)
    print("[gimp pix]", json.dumps(gimp_pix, ensure_ascii=False), flush=True)
    print("[train eval]", json.dumps(train_eval, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
