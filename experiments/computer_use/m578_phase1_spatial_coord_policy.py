"""M578: H' Phase-2 coordinate-aware spatial architecture. Phase1SpatialNet: siamese shared conv trunk
(per-frame 3x248x392 -> 768x8x13, NO global average pooling), coordinate-preserving flatten head
(79,872 -> FC256 -> FC1 -> sigmoid x in [0,1]) per frame; output (x_tgt - x_cur)*100 = d_c_norm*100.
Trained on same combined 387 samples (seed60+61+62, 3 train apps only; GIMP NEVER in training, hard
assert no gimp); same protocol seed0/Batch16/LR3e-4/400ep/MSE. Evaluate GIMP holdout 20 tasks offline.
Prereg: results/paper/M578_PREREG.md. 1 training run (~12min GPU), 0 collection, no app launches.
"""
import json
import random
import sys
import time
from pathlib import Path

import torch
import torch.nn as nn

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m552_phase1_train_prep import IMG_W, IMG_H, SEED, BATCH, LR, MAX_DOSE  # noqa: E402
from m574_option_a_retrain_seed62 import (  # noqa: E402
    build_combined_samples, load_pair, generic_center, GIMP_JSON, M565_JSON, SOURCES, SCALE,
)

EPOCHS = 400
OUT = ROOT / "results/computer_use/m578_phase1_spatial_coord_policy.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_spatial_m578.pt"


class Phase1SpatialNet(nn.Module):
    def __init__(self):
        super().__init__()

        def cbr(cin, cout, stride=1):
            return nn.Sequential(
                nn.Conv2d(cin, cout, 3, stride=stride, padding=1, bias=False),
                nn.BatchNorm2d(cout),
                nn.ReLU(inplace=True),
            )

        self.features = nn.Sequential(
            cbr(3, 64, 2),      # 124x196
            cbr(64, 128, 2),    # 62x98
            cbr(128, 128, 1),
            cbr(128, 256, 2),   # 31x49
            cbr(256, 256, 1),
            cbr(256, 512, 2),   # 16x25
            cbr(512, 512, 1),
            cbr(512, 768, 2),   # 8x13
            cbr(768, 768, 1),
        )
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.Linear(768 * 8 * 13, 256),
            nn.ReLU(inplace=True),
            nn.Linear(256, 1),
        )

    def coord(self, frames):
        f = self.features(frames)
        return torch.sigmoid(self.head(f)).squeeze(-1)

    def forward(self, x):
        cur = x[:, :3]
        tpl = x[:, 3:]
        x_cur = self.coord(cur)
        x_tgt = self.coord(tpl)
        return (x_tgt - x_cur) * SCALE


def clamp_dose(v):
    return int(max(-MAX_DOSE, min(MAX_DOSE, int(round(v)))))


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np_seed = SEED
    import numpy as np
    np.random.seed(np_seed)
    random.seed(SEED)
    samples, per_app = build_combined_samples()
    assert len(samples) == 387, len(samples)
    assert not any("gimp" in json.dumps(s).lower() for s in samples)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = Phase1SpatialNet().to(dev)
    n_params = sum(int(p.numel()) for p in model.parameters())
    assert 1e7 <= n_params <= 1e8, n_params
    print(f"[data] n={len(samples)} per_app={per_app} params={n_params} dev={dev}", flush=True)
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
    torch.save({"state_dict": model.state_dict(), "arch": "Phase1SpatialNet", "n_params": n_params,
                "input": "[B,6,248,392] dotted siamese", "scale": SCALE, "seed": SEED,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m578_spatial_siamese"},
               CKPT)
    model.eval()

    def predict(cur_rel_or_abs, tpl_rel_or_abs):
        with torch.no_grad():
            if isinstance(cur_rel_or_abs, str):
                x = load_pair(cur_rel_or_abs, tpl_rel_or_abs)
            else:
                x = load_pair(str(cur_rel_or_abs), str(tpl_rel_or_abs))
            out = float(model(x.unsqueeze(0).to(dev)).item())
        return out / SCALE

    # GIMP holdout 20 tasks offline eval (same metric pipeline as M574 pixel-shift policy)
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
        grow.append({
            "task": tid, "d_true": round(d_true, 6), "d_pred": round(d_pred, 6),
            "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
            "pred_keys": round(pred_keys, 3), "true_keys": true_keys,
            "abs_key_err_raw": round(abs(pred_keys - true_keys), 3),
            "abs_key_err_clamped": abs(clamp_dose(pred_keys) - clamp_dose(true_keys)),
            "le1key": bool(err_keys <= 1.0),
        })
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
    # train apps combined
    train_eval = {}
    for src in SOURCES:
        app = src["app"]
        step = float(src["step"])
        pkk = float(src["px_per_key"])
        rows = [s for s in samples if s["app"] == app]
        pe = []
        for s in rows:
            d_pred = predict(s["current_png"], s["target_png"])
            err_px = abs(d_pred - float(s["d_norm"])) * IMG_W
            true_keys = (s["target_x"] - s["x_cur"]) / step
            pred_keys = d_pred * IMG_W / pkk
            pe.append({"err_px": err_px, "err_keys": err_px / pkk,
                       "clamp": abs(clamp_dose(pred_keys) - clamp_dose(true_keys)),
                       "raw": abs(pred_keys - true_keys), "le1": err_px / pkk <= 1.0})
        na = len(rows)
        train_eval[app] = {
            "n_samples": na,
            "visual_err_px_mae": round(sum(x["err_px"] for x in pe) / na, 4),
            "visual_err_keys_mae": round(sum(x["err_keys"] for x in pe) / na, 3),
            "visual_le1key_rate": round(sum(1 for x in pe if x["le1"]) / na, 4),
            "key_mae_clamped15": round(sum(x["clamp"] for x in pe) / na, 3),
            "key_mae_unclamped": round(sum(x["raw"] for x in pe) / na, 3),
        }
    res = {
        "status": "ok",
        "meta": {"note": "M578 H' Phase-2 coordinate-aware spatial architecture Phase1SpatialNet: siamese shared conv "
                         "trunk (NO global avg pool) + coordinate-preserving flatten head (79,872->256->1 sigmoid x "
                         "per frame), output (x_tgt-x_cur)*100=d_c_norm*100; trained on same 387 combined seed60+61+62 "
                         "samples (3 train apps only; GIMP never loaded in training); same 400ep protocol; GIMP "
                         "holdout 20 tasks offline eval-only; 1 train run, 0 collect",
                 "device": str(dev), "params": n_params, "params_10e7_10e8": bool(1e7 <= n_params <= 1e8),
                 "seed": SEED, "epochs": EPOCHS, "batch": BATCH, "lr": LR, "n_samples": len(samples),
                 "per_app_samples": per_app, "load_seconds": load_s, "train_seconds": train_s,
                 "train_minutes": round(train_s / 60.0, 2), "elapsed_seconds": round(time.time() - t_all, 1),
                 "final_loss": hist[-1]["loss"], "loss_history": hist,
                 "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/")},
        "holdout_gimp_eval": gimp_eval,
        "train_apps_eval": train_eval,
        "verdict": "578-train-ok" if (CKPT.exists() and gimp_eval["n"] == 20) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[gimp]", json.dumps({k: v for k, v in gimp_eval.items() if k != "rows"}, ensure_ascii=False), flush=True)
    print("[train]", json.dumps(train_eval, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "train_s", train_s, "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
