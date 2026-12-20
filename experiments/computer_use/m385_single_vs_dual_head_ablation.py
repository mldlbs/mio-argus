"""M385: Sprint 3C single-head vs dual-head ablation on expanded near-target pairs (fixed M375 holdout).

Prereg: results/paper/M385_PREREG.md
Data: M375 v4 real screenshots + M384 expanded target pairs (old orig+-8..48 + near {-6,-4,-2,0,2,4,6});
train 21 tasks/28 steps, fixed holdout 6 tasks/10 steps (task%5==0).
Dual: PixelPolicyInkscapeV2 129,024 params loss 1000*MSE+CE; Single: same CNN+FC64 x-only 127,009 params
loss 1000*MSE. Both seed0 Adam lr3e-4 cosine 400 epochs batch32 grad clip5 GPU.
Reports x MAE, dose exact/hit1, near_target_exact, no_op_precision/recall, per-pair/per-screenshot/per-task/
distance-bin metrics. 2 training runs counted 2.0 min, 0 collection.
"""
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m376_train_inkscape_pixel_policy_v2 import (  # noqa: E402
    PixelPolicyInkscapeV2, signed_dose, IMG_W, IMG_H, STEP, TOL, DOSE_OFFSET)
from m384_near_target_expansion import pair_targets  # noqa: E402

MAN_V4 = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/manifest.json"
OUT = ROOT / "results/computer_use/m385_single_vs_dual_head_ablation.json"
CKPT_DUAL = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_dual_head_m385.pt"
CKPT_SINGLE = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_single_head_m385.pt"
EPOCHS = 400
SEED = 0
BATCH = 32
LR = 3e-4


class PixelPolicyInkscapeXOnly(nn.Module):
    def __init__(self):
        super().__init__()
        self.cnn = nn.Sequential(
            nn.Conv2d(3, 16, 5, 2, 2), nn.ReLU(),
            nn.Conv2d(16, 32, 3, 2, 1), nn.ReLU(),
            nn.Conv2d(32, 64, 3, 2, 1), nn.ReLU(),
            nn.Conv2d(64, 64, 3, 2, 1), nn.ReLU(),
            nn.AdaptiveAvgPool2d((4, 4)),
        )
        self.fc = nn.Sequential(nn.Flatten(), nn.Linear(64 * 4 * 4 + 1, 64), nn.ReLU())
        self.x_head = nn.Linear(64, 1)

    def forward(self, img, tf):
        h = self.cnn(img).flatten(1)
        h = torch.cat([h, tf], dim=1)
        h = self.fc(h)
        return self.x_head(h).squeeze(-1)


def load_img(path):
    im = Image.open(path).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1)


def build_samples(man):
    train, val = [], []
    for t in man["tasks"]:
        if not t.get("valid"):
            continue
        tid = int(t["task"])
        tx = float(t["target_x"])
        for st in t.get("steps", []):
            xb = float(st["x_before"])
            pairs, _ = pair_targets(xb, tx)
            for pr in pairs:
                rec = {"task": tid, "step": int(st["step"]), "png": st["png"], "x_before": xb,
                       "target_x": float(pr["target_x"]), "delta": float(pr["delta_units"]),
                       "dose": int(pr["dose"]), "is_near": bool(pr["is_near"])}
                if tid % 5 == 0:
                    val.append(rec)
                else:
                    train.append(rec)
    return train, val


def train_model(kind, train_samples, dev):
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    imgs = {}

    def get_img(p):
        if p not in imgs:
            imgs[p] = load_img(ROOT / p)
        return imgs[p]

    tx = torch.stack([get_img(s["png"]) for s in train_samples])
    ttf = torch.tensor([[s["target_x"] / 400.0] for s in train_samples], dtype=torch.float32)
    tyx = torch.tensor([s["x_before"] / 400.0 for s in train_samples], dtype=torch.float32)
    tyd = torch.tensor([s["dose"] + DOSE_OFFSET for s in train_samples], dtype=torch.long)
    if kind == "dual":
        model = PixelPolicyInkscapeV2().to(dev)
    else:
        model = PixelPolicyInkscapeXOnly().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS, eta_min=1e-5)
    tx, ttf, tyx, tyd = tx.to(dev), ttf.to(dev), tyx.to(dev), tyd.to(dev)
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(tx.shape[0], device=dev)
        tot = 0.0
        for i in range(0, tx.shape[0], BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad()
            if kind == "dual":
                px, pd = model(tx[idx], ttf[idx])
                loss = 1000.0 * F.mse_loss(px, tyx[idx]) + F.cross_entropy(pd, tyd[idx])
            else:
                px = model(tx[idx], ttf[idx])
                loss = 1000.0 * F.mse_loss(px, tyx[idx])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            tot += float(loss.item()) * len(idx)
        sched.step()
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 100 == 0:
            print(f"[{kind} epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
    return model, n_params, round(time.time() - t_train, 2), len(train_samples)


def predict(model, kind, val_samples, dev):
    imgs = {}

    def get_img(p):
        if p not in imgs:
            imgs[p] = load_img(ROOT / p)
        return imgs[p]
    model.eval()
    rows = []
    with torch.no_grad():
        for s in val_samples:
            x = get_img(s["png"]).unsqueeze(0).to(dev)
            tf = torch.tensor([[s["target_x"] / 400.0]], dtype=torch.float32, device=dev)
            if kind == "dual":
                px, pd = model(x, tf)
                cls_d = int(pd.argmax(dim=1).item()) - DOSE_OFFSET
            else:
                px = model(x, tf)
                cls_d = None
            pred_x = float(px.item()) * 400.0
            pred_d = signed_dose(s["target_x"], pred_x)
            rows.append({**s, "pred_x": round(pred_x, 4), "pred_dose": pred_d,
                         "pred_dose_cls": cls_d, "x_err": abs(pred_x - s["x_before"])})
    return rows


def metrics(rows):
    n = len(rows)
    x_err = np.array([r["x_err"] for r in rows])
    pred_d = np.array([r["pred_dose"] for r in rows])
    true_d = np.array([r["dose"] for r in rows])
    near_mask = np.array([r["is_near"] for r in rows])
    zero_true = true_d == 0
    zero_pred = pred_d == 0
    pred_zero_n = int(zero_pred.sum())
    true_zero_n = int(zero_true.sum())
    noop_prec = round(float((zero_pred & zero_true).sum() / pred_zero_n), 4) if pred_zero_n else None
    noop_rec = round(float((zero_pred & zero_true).sum() / true_zero_n), 4) if true_zero_n else None
    near_exact = round(float((pred_d[near_mask] == true_d[near_mask]).mean()), 4) if near_mask.any() else None
    out = {"n_pairs": n, "x_mae_units": round(float(x_err.mean()), 4),
           "dose_exact": round(float((pred_d == true_d).mean()), 4),
           "dose_hit1": round(float((np.abs(pred_d - true_d) <= 1).mean()), 4),
           "near_target_n": int(near_mask.sum()), "near_target_exact": near_exact,
           "zero_true_n": true_zero_n, "zero_pred_n": pred_zero_n,
           "no_op_precision": noop_prec, "no_op_recall": noop_rec}
    # per screenshot
    shots = {}
    for r in rows:
        key = f"t{r['task']:02d}_s{r['step']:02d}"
        shots.setdefault(key, []).append(r)
    out["per_screenshot"] = {k: {"n": len(v), "x_mae_units": round(float(np.mean([r["x_err"] for r in v])), 3),
                                 "dose_exact": round(float(np.mean([r["pred_dose"] == r["dose"] for r in v])), 3),
                                 "near_exact": round(float(np.mean([r["pred_dose"] == r["dose"] for r in v if r["is_near"]])), 3) if any(r["is_near"] for r in v) else None,
                                 "zero_true": sum(1 for r in v if r["dose"] == 0),
                                 "zero_pred": sum(1 for r in v if r["pred_dose"] == 0)}
                             for k, v in sorted(shots.items())}
    # per task
    tasks = {}
    for r in rows:
        tasks.setdefault(str(r["task"]), []).append(r)
    out["per_task"] = {}
    for k, v in sorted(tasks.items()):
        sub = metrics_simple(v)
        out["per_task"][k] = sub
    # distance bins
    bins = {}
    for r in rows:
        ad = abs(r["delta"])
        b = "0" if ad == 0 else ("1-2" if ad <= 2 else ("3-6" if ad <= 6 else ("7-16" if ad <= 16 else ("17-32" if ad <= 32 else "33-48"))))
        bins.setdefault(b, []).append(r)
    out["distance_bins"] = {b: metrics_simple(v) for b, v in bins.items()}
    return out


def metrics_simple(rows):
    pred = np.array([r["pred_dose"] for r in rows])
    true = np.array([r["dose"] for r in rows])
    xerr = np.array([r["x_err"] for r in rows])
    near = np.array([r["is_near"] for r in rows])
    zt, zp = true == 0, pred == 0
    return {"n": len(rows), "x_mae_units": round(float(xerr.mean()), 3),
            "dose_exact": round(float((pred == true).mean()), 3),
            "dose_hit1": round(float((np.abs(pred - true) <= 1).mean()), 3),
            "near_target_exact": round(float((pred[near] == true[near]).mean()), 3) if near.any() else None,
            "zero_true": int(zt.sum()), "zero_pred": int(zp.sum()),
            "no_op_precision": round(float((zp & zt).sum() / zp.sum()), 3) if zp.any() else None}


def main():
    t0 = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if not MAN_V4.exists():
        raise SystemExit(f"missing M375 manifest: {MAN_V4}")
    man = json.loads(MAN_V4.read_text(encoding="utf-8"))
    if man.get("summary", {}).get("verdict") not in ("collected-ok", "partial"):
        raise SystemExit(f"M375 v4 verdict unusable: {man.get('summary', {}).get('verdict')}")
    train_samples, val_samples = build_samples(man)
    print(f"[data] train_pairs={len(train_samples)} val_pairs={len(val_samples)}", flush=True)
    results = {}
    for kind in ("dual", "single"):
        model, n_params, train_s, n_train = train_model(kind, train_samples, dev)
        rows = predict(model, kind, val_samples, dev)
        m = metrics(rows)
        m.update({"params": n_params, "train_seconds": train_s, "n_train_pairs": n_train})
        results[kind] = m
        ck = CKPT_DUAL if kind == "dual" else CKPT_SINGLE
        torch.save({"state_dict": model.state_dict(), "img_wh": [IMG_W, IMG_H], "step_per_key": STEP,
                    "tol": TOL, "params": n_params, "x_norm": 400.0, "version": f"inkscape_m385_{kind}"}, ck)
        print(f"[{kind}] params={n_params} train_s={train_s} x_mae={m['x_mae_units']} dose_exact={m['dose_exact']} "
              f"hit1={m['dose_hit1']} near_exact={m['near_target_exact']} noop_prec={m['no_op_precision']} "
              f"noop_rec={m['no_op_recall']}", flush=True)
    single_pref = (results["single"]["x_mae_units"] <= results["dual"]["x_mae_units"]
                   and (results["single"]["near_target_exact"] or 0) >= (results["dual"]["near_target_exact"] or 0))
    res = {
        "status": "ok",
        "meta": {"note": "M385 Sprint 3C single-head vs dual-head ablation on M375 real screenshots with M384 "
                         "expanded near-target target pairs; fixed M375 holdout task%5==0; 0 collection; 2 training "
                         "runs counted 2.0 min",
                 "seconds": round(time.time() - t0, 1), "device": str(dev), "epochs": EPOCHS, "lr": LR,
                 "batch": BATCH, "seed": SEED,
                 "train_pairs": len(train_samples), "val_pairs": len(val_samples)},
        "dual_head": results["dual"],
        "single_head": results["single"],
        "comparison": {"preferred": "single_head" if single_pref else "dual_head",
                       "rule": "single preferred if x_mae<=dual and near_target_exact>=dual else dual",
                       "delta_x_mae_single_minus_dual": round(results["single"]["x_mae_units"] - results["dual"]["x_mae_units"], 4),
                       "delta_near_exact_single_minus_dual": round((results["single"]["near_target_exact"] or 0) - (results["dual"]["near_target_exact"] or 0), 4),
                       "delta_dose_exact_single_minus_dual": round(results["single"]["dose_exact"] - results["dual"]["dose_exact"], 4)},
        "verdict": "3c-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[preferred]", res["comparison"]["preferred"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
