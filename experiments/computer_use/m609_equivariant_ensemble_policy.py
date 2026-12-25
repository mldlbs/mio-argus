"""M609: H' real experiment (route change from maintenance): M574 pixel-shift policy improvement via
horizontal-flip equivariant augmentation + 3-seed ensemble (seed0 = existing M574 checkpoint; train seed1,
seed2 on same 387 samples with on-the-fly hflip p=0.5 and label sign flip). Evaluate GIMP holdout 20
tasks offline with M574 metrics + TTA variants. Prereg: results/paper/M609_PREREG.md. 2 trains, 0 collect.
"""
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
from m552_phase1_train_prep import build_model, IMG_W, SEED, BATCH, LR, MAX_DOSE  # noqa: E402
from m574_option_a_retrain_seed62 import (  # noqa: E402
    build_combined_samples, load_pair, generic_center, GIMP_JSON, M565_JSON, SOURCES, SCALE,
)

EPOCHS = 400
OUT = ROOT / "results/computer_use/m609_equivariant_ensemble_policy.json"
CKPT_SEED0 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_seed62_m574.pt"
CKPT1 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m609_seed1.pt"
CKPT2 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m609_seed2.pt"


def clamp_dose(v):
    return int(max(-MAX_DOSE, min(MAX_DOSE, int(round(v)))))


def train_flip(seed, xs, ys, dev, ckpt, use_flip=True):
    torch.manual_seed(seed)
    np.random.seed(seed)
    random.seed(seed)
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
            xb = xs[idx]
            yb = y[idx]
            if use_flip:
                fm = torch.rand(xb.shape[0], device=dev) < 0.5
                if fm.any():
                    xb = xb.clone()
                    yb = yb.clone()
                    xb[fm] = torch.flip(xb[fm], dims=[-1])
                    yb[fm] = -yb[fm]
            opt.zero_grad()
            pred = model(xb)
            loss = loss_fn(pred, yb)
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        if ep == 0 or (ep + 1) % 20 == 0 or ep == EPOCHS - 1:
            avg = round(tot / nb, 6)
            hist.append({"epoch": ep + 1, "loss": avg})
            print(f"[seed{seed} epoch {ep+1}/{EPOCHS}] loss={avg}", flush=True)
    train_s = round(time.time() - t0, 2)
    ckpt.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "Phase1DualFrameNet", "n_params": n_params,
                "input": "[B,6,248,392]", "scale": SCALE, "seed": seed, "epochs": EPOCHS, "batch": BATCH,
                "lr": LR, "version": f"m609_pixelshift_flip_seed{seed}"}, ckpt)
    print(f"[seed{seed}] trained {train_s}s final_loss={hist[-1]['loss']}", flush=True)
    model.eval()
    return model, n_params, train_s, hist


def load_model_from(ckpt, dev):
    model, n_params = build_model()
    ck = torch.load(str(ckpt), map_location="cpu", weights_only=False)
    model.load_state_dict(ck["state_dict"])
    model.to(dev).eval()
    return model, n_params


def predict_raw(model, x_tensor, dev, flip_tta=False):
    with torch.no_grad():
        out = float(model(x_tensor.unsqueeze(0).to(dev)).item())
        if flip_tta:
            xf = torch.flip(x_tensor, dims=[-1])
            out2 = float(model(xf.unsqueeze(0).to(dev)).item())
            out = 0.5 * (out - out2)  # flip negates normalized displacement and raw scaled value
    return out / SCALE


def main():
    t_all = time.time()
    samples, per_app = build_combined_samples()
    assert len(samples) == 387, len(samples)
    assert not any("gimp" in json.dumps(s).lower() for s in samples)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    xs = torch.stack([load_pair(s["current_png"], s["target_png"]) for s in samples]).to(dev)
    ys = torch.tensor([s["d_norm"] * SCALE for s in samples], dtype=torch.float32).to(dev)
    print(f"[data] n={len(samples)} per_app={per_app} dev={dev}", flush=True)
    model1, n_params, s1, h1 = train_flip(1, xs, ys, dev, CKPT1, use_flip=True)
    model2, _, s2, h2 = train_flip(2, xs, ys, dev, CKPT2, use_flip=True)
    model0, _ = load_model_from(CKPT_SEED0, dev)
    xs_gpu = xs.to(dev) if False else xs  # keep CPU tensor for eval; each predict moves single item

    # GIMP holdout 20 tasks
    g = json.loads(GIMP_JSON.read_text(encoding="utf-8"))
    m565 = json.loads(M565_JSON.read_text(encoding="utf-8"))
    pkk_g = {int(t["task"]): float(t["px_per_key"]) for t in m565["tasks"] if t.get("px_per_key")}
    gitems = []
    for r in g["tasks"]:
        if not r.get("success"):
            continue
        tid = int(r["task"])
        c_pre = generic_center(r["pre_png"])
        c_tpl = generic_center(r["target_template_png"])
        if c_pre is None or c_tpl is None:
            continue
        x = load_pair(r["pre_png"], r["target_template_png"])
        gitems.append({"task": tid, "x": x, "d_true": c_tpl - c_pre, "pkk": pkk_g.get(tid, 0.202),
                       "true_keys": float(r["target_x"]) - float(r["start_x"])})
    n = len(gitems)

    def eval_variant(pred_fn):
        rows = []
        for it in gitems:
            d_pred = pred_fn(it["x"])
            err_px = abs(d_pred - it["d_true"]) * IMG_W
            err_keys = err_px / it["pkk"]
            pred_keys = d_pred * IMG_W / it["pkk"]
            rows.append({"task": it["task"], "d_true": round(it["d_true"], 6), "d_pred": round(d_pred, 6),
                         "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                         "pred_keys": round(pred_keys, 3), "true_keys": it["true_keys"],
                         "abs_key_err_raw": round(abs(pred_keys - it["true_keys"]), 3),
                         "abs_key_err_clamped": abs(clamp_dose(pred_keys) - clamp_dose(it["true_keys"])),
                         "le1key": bool(err_keys <= 1.0)})
        return {
            "n": n,
            "visual_err_px_mae": round(sum(r["err_px"] for r in rows) / n, 4),
            "visual_err_px_max": round(max(r["err_px"] for r in rows), 4),
            "visual_err_keys_mae": round(sum(r["err_keys"] for r in rows) / n, 3),
            "visual_le1key_rate": round(sum(1 for r in rows if r["le1key"]) / n, 4),
            "key_mae_unclamped": round(sum(r["abs_key_err_raw"] for r in rows) / n, 3),
            "key_dose_exact_clamped15": round(sum(1 for r in rows if r["abs_key_err_clamped"] == 0) / n, 4),
            "key_dose_hit1_clamped15": round(sum(1 for r in rows if r["abs_key_err_clamped"] <= 1) / n, 4),
            "key_mae_clamped15": round(sum(r["abs_key_err_clamped"] for r in rows) / n, 3),
            "zero_dose_baseline_mae_clamped15": round(sum(abs(clamp_dose(r["true_keys"])) for r in rows) / n, 3),
            "rows": rows,
        }

    variants = {}
    variants["seed0_m574_plain"] = eval_variant(lambda x: predict_raw(model0, x, dev, False))
    variants["seed0_flip_tta"] = eval_variant(lambda x: predict_raw(model0, x, dev, True))
    variants["seed1_flipaug_plain"] = eval_variant(lambda x: predict_raw(model1, x, dev, False))
    variants["seed2_flipaug_plain"] = eval_variant(lambda x: predict_raw(model2, x, dev, False))
    variants["ensemble3_plain"] = eval_variant(
        lambda x: (predict_raw(model0, x, dev, False) + predict_raw(model1, x, dev, False)
                   + predict_raw(model2, x, dev, False)) / 3.0)
    variants["ensemble3_tta"] = eval_variant(
        lambda x: sum(predict_raw(m, x, dev, True) for m in (model0, model1, model2)) / 3.0)

    # train app eval for ensemble3 plain
    train_eval = {}
    for src in SOURCES:
        app = src["app"]
        pkk = float(src["px_per_key"])
        rows = [s for s in samples if s["app"] == app]
        pe = []
        for s in rows:
            x = load_pair(s["current_png"], s["target_png"])
            d_pred = (predict_raw(model0, x, dev, False) + predict_raw(model1, x, dev, False)
                      + predict_raw(model2, x, dev, False)) / 3.0
            err_px = abs(d_pred - float(s["d_norm"])) * IMG_W
            true_keys = (s["target_x"] - s["x_cur"]) / float(src["step"])
            pred_keys = d_pred * IMG_W / pkk
            pe.append({"err_px": err_px, "err_keys": err_px / pkk,
                       "clamp": abs(clamp_dose(pred_keys) - clamp_dose(true_keys)), "le1": err_px / pkk <= 1.0})
        na = len(rows)
        train_eval[app] = {
            "n_samples": na,
            "visual_err_px_mae": round(sum(v["err_px"] for v in pe) / na, 4),
            "visual_err_keys_mae": round(sum(v["err_keys"] for v in pe) / na, 3),
            "visual_le1key_rate": round(sum(1 for v in pe if v["le1"]) / na, 4),
            "key_mae_clamped15": round(sum(v["clamp"] for v in pe) / na, 3),
        }

    res = {
        "status": "ok",
        "meta": {"note": "M609 H' real experiment: M574 13.7M pixel-shift policy + on-the-fly horizontal flip "
                         "equivariant augmentation (p=0.5, label sign flip) + 3-seed ensemble (seed0 existing M574 "
                         "checkpoint, seed1/2 newly trained) on 387 combined samples; GIMP holdout 20 tasks offline "
                         "eval-only; 2 new train runs, 0 collect",
                 "device": str(dev), "params_per_model": n_params, "ensemble_params": n_params * 3,
                 "seed0_checkpoint": str(CKPT_SEED0.relative_to(ROOT)).replace("\\", "/"),
                 "seed1_checkpoint": str(CKPT1.relative_to(ROOT)).replace("\\", "/"),
                 "seed2_checkpoint": str(CKPT2.relative_to(ROOT)).replace("\\", "/"),
                 "seed1_train_seconds": s1, "seed2_train_seconds": s2,
                 "seed1_minutes": round(s1 / 60.0, 2), "seed2_minutes": round(s2 / 60.0, 2),
                 "elapsed_seconds": round(time.time() - t_all, 1),
                 "seed1_final_loss": h1[-1]["loss"], "seed2_final_loss": h2[-1]["loss"],
                 "seed1_loss_history": h1, "seed2_loss_history": h2,
                 "n_samples": len(samples), "per_app_samples": per_app},
        "holdout_gimp_variants": variants,
        "train_apps_ensemble3_eval": train_eval,
        "verdict": "609-ok" if (CKPT1.exists() and CKPT2.exists() and n == 20) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in variants.items():
        print(f"[{k}]", json.dumps({kk: vv for kk, vv in v.items() if kk != "rows"}, ensure_ascii=False), flush=True)
    print("[train ensemble3]", json.dumps(train_eval, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
