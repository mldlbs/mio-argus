"""M585: H' Option B appearance-diversity test. Retrain M574 best 13.7M global-pool pixel-shift policy
(Phase1DualFrameNet output d_c_norm*100) on combined 436 samples = seed60+61+62 387 + color-diverse
Inkscape seed63 49 (5 colors). GIMP holdout NEVER in training (hard assert no gimp); same protocol
seed0/Batch16/LR3e-4/400ep/MSE. Evaluate GIMP holdout 20 tasks offline + per-color Inkscape train eval.
Prereg: results/paper/M585_PREREG.md. 1 training run (~13min GPU), 0 collection, no app launches.
"""
import copy
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m552_phase1_train_prep import build_model, IMG_W, IMG_H, SEED, BATCH, LR, MAX_DOSE  # noqa: E402
from m574_option_a_retrain_seed62 import (  # noqa: E402
    load_pair, generic_center, GIMP_JSON, M565_JSON, SOURCES as BASE_SOURCES, SCALE,
)

EPOCHS = 400
OUT = ROOT / "results/computer_use/m585_color_diverse_retrain_pixel_policy.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_colordiverse_m585.pt"
PALETTE = ["#d33a3a", "#3366cc", "#2e8b57", "#e07b00", "#8e44ad"]
COLOR_JSON = "results/computer_use/m583_inkscape_colordiverse_collection.json"

SOURCES = copy.deepcopy(BASE_SOURCES)
for s in SOURCES:
    if s["app"] == "inkscape_v7":
        s["jsons"].append(COLOR_JSON)
        s["color_source_json"] = COLOR_JSON


def clamp_dose(v):
    return int(max(-MAX_DOSE, min(MAX_DOSE, int(round(v)))))


def build_samples():
    samples = []
    per_app = {}
    per_app_color = {}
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
                assert "gimp" not in json.dumps(r).lower()
                assert app in json.dumps(r.get("pre_png", "")), r.get("pre_png")
                c_tpl = generic_center(r["target_template_png"])
                assert c_tpl is not None
                target_x = float(r["target_x"])
                is_color = (jrel == COLOR_JSON)
                if is_color:
                    per_app_color.setdefault(PALETTE[(int(r["task"]) - 1) % len(PALETTE)], {"pre": 0, "post": 0})
                c_cur = generic_center(r["pre_png"])
                assert c_cur is not None
                samples.append({
                    "app": app, "source_json": jrel, "task": int(r["task"]), "frame_kind": "pre",
                    "current_png": r["pre_png"], "target_png": r["target_template_png"],
                    "x_cur": float(r["start_x"]), "target_x": target_x, "step": step,
                    "d_norm": c_tpl - c_cur, "is_color": is_color,
                })
                cnt_pre += 1
                if is_color:
                    per_app_color[PALETTE[(int(r["task"]) - 1) % len(PALETTE)]]["pre"] += 1
                for st in r.get("steps", []):
                    xa = st.get("x_after")
                    if not st.get("post_png") or xa is None:
                        continue
                    c_post = generic_center(st["post_png"])
                    assert c_post is not None
                    samples.append({
                        "app": app, "source_json": jrel, "task": int(r["task"]),
                        "frame_kind": f"post{st.get('step')}",
                        "current_png": st["post_png"], "target_png": r["target_template_png"],
                        "x_cur": float(xa), "target_x": target_x, "step": step,
                        "d_norm": c_tpl - c_post, "is_color": is_color,
                    })
                    cnt_post += 1
                    if is_color:
                        per_app_color[PALETTE[(int(r["task"]) - 1) % len(PALETTE)]]["post"] += 1
        per_app[app] = {"n_pre": cnt_pre, "n_post": cnt_post, "n_total": cnt_pre + cnt_post}
    return samples, per_app, per_app_color


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    samples, per_app, per_app_color = build_samples()
    print(f"[data] n={len(samples)} per_app={per_app} color_sources={per_app_color}", flush=True)
    assert len(samples) == 436, len(samples)
    assert not any("gimp" in json.dumps(s).lower() for s in samples)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, n_params = build_model()
    model = model.to(dev)
    t_load = time.time()
    xs = torch.stack([load_pair(s["current_png"], s["target_png"]) for s in samples]).to(dev)
    ys = torch.tensor([s["d_norm"] * SCALE for s in samples], dtype=torch.float32).to(dev)
    load_s = round(time.time() - t_load, 2)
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
        if ep == 0 or (ep + 1) % 20 == 0 or ep == EPOCHS - 1:
            avg = round(tot / nb, 6)
            hist.append({"epoch": ep + 1, "loss": avg})
            print(f"[epoch {ep+1}/{EPOCHS}] loss={avg}", flush=True)
    train_s = round(time.time() - t_train, 2)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "Phase1DualFrameNet", "n_params": n_params,
                "input": "[B,6,248,392]", "scale": SCALE, "seed": SEED, "epochs": EPOCHS,
                "batch": BATCH, "lr": LR, "version": "m585_pixelshift_colordiverse"}, CKPT)
    model.eval()

    def predict(cur_rel, tpl_rel):
        with torch.no_grad():
            x = load_pair(cur_rel, tpl_rel).unsqueeze(0).to(dev)
            out = float(model(x).item())
        return out / SCALE

    # GIMP holdout eval (same metric pipeline as M574 pixel-shift policy, eval-only)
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
        if c_pre is None or c_tpl is None:
            continue
        d_true = c_tpl - c_pre
        pkk = pkk_g.get(tid, 0.202)
        d_pred = predict(r["pre_png"], r["target_template_png"])
        err_px = abs(d_pred - d_true) * IMG_W
        err_keys = err_px / pkk
        pred_keys = d_pred * IMG_W / pkk
        true_keys = float(r["target_x"]) - float(r["start_x"])
        grow.append({"task": tid, "d_true": round(d_true, 6), "d_pred": round(d_pred, 6),
                     "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                     "pred_keys": round(pred_keys, 3), "true_keys": true_keys,
                     "abs_key_err_raw": round(abs(pred_keys - true_keys), 3),
                     "abs_key_err_clamped": abs(clamp_dose(pred_keys) - clamp_dose(true_keys)),
                     "le1key": bool(err_keys <= 1.0)})
    n = len(grow)
    gimp_eval = {
        "n": n, "holdout": True,
        "visual_err_px_mae": round(sum(x["err_px"] for x in grow) / n, 4),
        "visual_err_px_max": round(max(x["err_px"] for x in grow), 4),
        "visual_err_keys_mae": round(sum(x["err_keys"] for x in grow) / n, 3),
        "visual_le1key_rate": round(sum(1 for x in grow if x["le1key"]) / n, 4),
        "key_mae_unclamped": round(sum(x["abs_key_err_raw"] for x in grow) / n, 3),
        "key_dose_exact_clamped15": round(sum(1 for x in grow if x["abs_key_err_clamped"] == 0) / n, 4),
        "key_dose_hit1_clamped15": round(sum(1 for x in grow if x["abs_key_err_clamped"] <= 1) / n, 4),
        "key_mae_clamped15": round(sum(x["abs_key_err_clamped"] for x in grow) / n, 3),
        "zero_dose_baseline_mae_clamped15": round(sum(abs(clamp_dose(x["true_keys"])) for x in grow) / n, 3),
        "rows": grow,
    }

    def agg(rows, step, pkk):
        pe = []
        for s in rows:
            d_pred = predict(s["current_png"], s["target_png"])
            err_px = abs(d_pred - float(s["d_norm"])) * IMG_W
            true_keys = (s["target_x"] - s["x_cur"]) / step
            pred_keys = d_pred * IMG_W / pkk
            pe.append({"err_px": err_px, "err_keys": err_px / pkk,
                       "clamp": abs(clamp_dose(pred_keys) - clamp_dose(true_keys)),
                       "raw": abs(pred_keys - true_keys), "le1": err_px / pkk <= 1.0})
        na = len(pe)
        return {
            "n_samples": na,
            "visual_err_px_mae": round(sum(x["err_px"] for x in pe) / na, 4),
            "visual_err_keys_mae": round(sum(x["err_keys"] for x in pe) / na, 3),
            "visual_le1key_rate": round(sum(1 for x in pe if x["le1"]) / na, 4),
            "key_mae_clamped15": round(sum(x["clamp"] for x in pe) / na, 3),
            "key_mae_unclamped": round(sum(x["raw"] for x in pe) / na, 3),
        }

    train_eval = {}
    for src in SOURCES:
        app = src["app"]
        rows = [s for s in samples if s["app"] == app]
        train_eval[app] = agg(rows, float(src["step"]), float(src["px_per_key"]))
        if app == "inkscape_v7":
            train_eval[app]["legacy_red_3seeds"] = agg([s for s in rows if not s["is_color"]],
                                                       float(src["step"]), float(src["px_per_key"]))
            train_eval[app]["colordiverse_seed63"] = agg([s for s in rows if s["is_color"]],
                                                         float(src["step"]), float(src["px_per_key"]))
            by_color = {}
            for c in PALETTE:
                crows = [s for s in rows if s["is_color"] and PALETTE[(s["task"] - 1) % len(PALETTE)] == c]
                by_color[c] = agg(crows, float(src["step"]), float(src["px_per_key"])) if crows else {"n_samples": 0}
            train_eval[app]["colordiverse_by_color"] = by_color
    res = {
        "status": "ok",
        "meta": {"note": "M585 H' Option B appearance-diversity test: retrain M574 13.7M global-pool pixel-shift "
                         "policy on 436 samples = seed60+61+62 387 + color-diverse Inkscape seed63 49 (5 colors); "
                         "GIMP holdout never loaded in training; same 400ep protocol; GIMP 20 tasks offline eval-only; "
                         "1 train run, 0 collect",
                 "device": str(dev), "params": n_params, "seed": SEED, "epochs": EPOCHS, "batch": BATCH,
                 "lr": LR, "n_samples": len(samples), "per_app_samples": per_app,
                 "colordiverse_samples_per_color": per_app_color,
                 "load_seconds": load_s, "train_seconds": train_s,
                 "train_minutes": round(train_s / 60.0, 2),
                 "elapsed_seconds": round(time.time() - t_all, 1),
                 "final_loss": hist[-1]["loss"], "loss_history": hist,
                 "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/")},
        "holdout_gimp_eval": gimp_eval,
        "train_apps_eval": train_eval,
        "verdict": "585-train-ok" if (CKPT.exists() and gimp_eval["n"] == 20) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[gimp]", json.dumps({k: v for k, v in gimp_eval.items() if k != "rows"}, ensure_ascii=False), flush=True)
    print("[train]", json.dumps(train_eval, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "train_s", train_s, "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
