"""M382: Inkscape pixel policy v4 - merge M374 v3 + M375 v4 fullscreen 392x248 valid trajectories, fixed M375 holdout.

Prereg: results/paper/M382_PREREG.md
Train pool: M374 v3 valid fullscreen tasks + M375 v4 valid non-holdout tasks; val fixed M375 task%5==0.
Same recipe as M377: normalized x/400, paired targets orig +-8/16/24/32/48, loss 1000*MSE+CE,
Adam lr 3e-4 cosine 400 epochs batch32 grad clip5 seed0 GPU. 1.0 train min, 0 collection.
"""
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m376_train_inkscape_pixel_policy_v2 import (  # noqa: E402
    PixelPolicyInkscapeV2, load_img, signed_dose, IMG_W, IMG_H, STEP, TOL, X_MIN, X_MAX, DOSE_OFFSET)

MAN_V3 = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3/manifest.json"
MAN_V4 = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/manifest.json"
OUT = ROOT / "results/computer_use/m382_inkscape_pixel_policy_v4.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_inkscape_v4.pt"
EPOCHS = 400
SEED = 0
BATCH = 32
LR = 3e-4
OFFSETS = (-48.0, -32.0, -24.0, -16.0, -8.0, 8.0, 16.0, 24.0, 32.0, 48.0)


def target_set_v4(x_before, orig_target):
    ts = [float(orig_target)]
    for off in OFFSETS:
        t = x_before + off
        if X_MIN <= t <= X_MAX and abs(t - x_before) >= STEP:
            ts.append(float(t))
    out = []
    for t in ts:
        if all(abs(t - u) > 1e-6 for u in out):
            out.append(t)
    return out


def fullscreen_valid_tasks(path, exclude_holdout=False):
    if not path.exists():
        return []
    man = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for t in man.get("tasks", []):
        if not t.get("valid"):
            continue
        wr = t.get("window_rect") or [0, 0, 0, 0]
        if wr[2] < 2000:
            continue
        if exclude_holdout and int(t["task"]) % 5 == 0:
            continue
        out.append(t)
    return out


def main():
    t0 = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    if not MAN_V3.exists() or not MAN_V4.exists():
        raise SystemExit(f"missing manifests: {MAN_V3} {MAN_V4}")
    v3_all = json.loads(MAN_V3.read_text(encoding="utf-8"))
    v4_all = json.loads(MAN_V4.read_text(encoding="utf-8"))
    # M374 v3 overall verdict was fail (20/30 valid), but its fullscreen valid trajectories are usable as
    # extra real training data; require enough fullscreen valid tasks/steps instead of overall verdict.
    train_tasks_v3 = fullscreen_valid_tasks(MAN_V3, exclude_holdout=False)
    train_tasks_v4 = fullscreen_valid_tasks(MAN_V4, exclude_holdout=True)
    val_tasks_v4 = [t for t in fullscreen_valid_tasks(MAN_V4, exclude_holdout=False) if int(t["task"]) % 5 == 0]
    n_v3_steps = sum(len(t.get("steps", [])) for t in train_tasks_v3)
    if len(train_tasks_v3) < 10 or n_v3_steps < 15:
        raise SystemExit(f"too few M374 v3 fullscreen valid tasks/steps: {len(train_tasks_v3)}/{n_v3_steps}")
    if not train_tasks_v4 or not val_tasks_v4:
        raise SystemExit("missing M375 v4 train/val tasks")

    def expand(tasks, group):
        out = []
        for t in tasks:
            for st in t.get("steps", []):
                out.append({"group": group, "task": int(t["task"]), "png": st["png"],
                            "x_before": float(st["x_before"]), "target_x": float(t["target_x"])})
        return out

    train_steps = expand(train_tasks_v3, "v3") + expand(train_tasks_v4, "v4")
    val_steps = expand(val_tasks_v4, "v4")
    print(f"[data] train v3_tasks={len(train_tasks_v3)} v4_tasks={len(train_tasks_v4)} "
          f"train_steps={len(train_steps)} val_tasks={len(val_tasks_v4)} val_steps={len(val_steps)}", flush=True)

    imgs = {}

    def get_img(p):
        if p not in imgs:
            imgs[p] = load_img(ROOT / p)
        return imgs[p]

    tx, ttf, tyx, tyd = [], [], [], []
    for s in train_steps:
        img = get_img(s["png"])
        for tgt in target_set_v4(s["x_before"], s["target_x"]):
            tx.append(img)
            ttf.append([tgt / 400.0])
            tyx.append(s["x_before"] / 400.0)
            tyd.append(signed_dose(tgt, s["x_before"]) + DOSE_OFFSET)
    tx = torch.stack(tx)
    ttf = torch.tensor(ttf, dtype=torch.float32)
    tyx = torch.tensor(tyx, dtype=torch.float32)
    tyd = torch.tensor(tyd, dtype=torch.long)
    print(f"[train_tensors] n={tx.shape[0]} shape={tuple(tx.shape)}", flush=True)

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = PixelPolicyInkscapeV2().to(dev)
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
            px, pd = model(tx[idx], ttf[idx])
            loss = 1000.0 * F.mse_loss(px, tyx[idx]) + F.cross_entropy(pd, tyd[idx])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            tot += float(loss.item()) * len(idx)
        sched.step()
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 50 == 0:
            print(f"[epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f} lr={sched.get_last_lr()[0]:.2e}", flush=True)
    train_s = round(time.time() - t_train, 2)
    model.eval()

    x_errs, dose_exact, cls_exact, cls_hit1 = [], [], [], []
    orig_rows = []
    with torch.no_grad():
        for s in val_steps:
            img = get_img(s["png"]).unsqueeze(0).to(dev)
            for tgt in target_set_v4(s["x_before"], s["target_x"]):
                tf = torch.tensor([[tgt / 400.0]], dtype=torch.float32, device=dev)
                px, pd = model(img, tf)
                pred_x = float(px.item()) * 400.0
                pred_d = signed_dose(tgt, pred_x)
                cls_d = int(pd.argmax(dim=1).item()) - DOSE_OFFSET
                true_d = signed_dose(tgt, s["x_before"])
                x_errs.append(abs(pred_x - s["x_before"]))
                dose_exact.append(abs(pred_d - true_d))
                cls_exact.append(abs(cls_d - true_d))
                cls_hit1.append(abs(cls_d - true_d))
                if abs(tgt - s["target_x"]) <= 1e-6:
                    orig_rows.append({"task": s["task"], "png": s["png"], "x_before": s["x_before"],
                                      "target_x": tgt, "pred_x": round(pred_x, 3),
                                      "true_dose": true_d, "pred_dose_xhead": pred_d,
                                      "pred_dose_cls": cls_d})

    def stats(errs):
        e = np.array(errs, dtype=float)
        return {"exact_hit": round(float((e == 0).mean()), 4),
                "hit_1": round(float((e <= 1).mean()), 4),
                "mae_dose": round(float(e.mean()), 3)}
    x_mae = round(float(np.mean(x_errs)), 4) if x_errs else None
    orig_x_mae = round(float(np.mean([abs(r["pred_x"] - r["x_before"]) for r in orig_rows])), 4) if orig_rows else None
    metrics = {"n_val_samples": len(x_errs), "x_mae_units": x_mae,
               "xhead_dose": stats(dose_exact), "clshead_dose": stats(cls_exact),
               "orig_target_subset": {"n": len(orig_rows), "x_mae_units": orig_x_mae, "rows": orig_rows}}
    if x_mae is not None and x_mae <= 1.0 and metrics["xhead_dose"]["exact_hit"] >= 0.80:
        verdict = "learnable"
    elif ((x_mae is not None and x_mae <= 2.0) or metrics["xhead_dose"]["hit_1"] >= 0.70):
        verdict = "partial"
    else:
        verdict = "fail_no_signal"
    res = {
        "status": "ok",
        "meta": {"note": "M382 Inkscape pixel policy v4 offline training on merged M374 v3 + M375 v4 fullscreen "
                         "392x248 trajectories; fixed M375 holdout task%5==0; paired targets orig +-8/16/24/32/48; "
                         "normalized x/400; loss 1000*MSE+CE; Adam lr 3e-4 cosine 400 epochs batch32 grad clip5; "
                         "0 collection; training counted 1.0 min",
                 "seconds": round(time.time() - t0, 1), "train_seconds": train_s, "device": str(dev),
                 "params": n_params, "epochs": EPOCHS, "batch": BATCH, "lr": LR, "img_wh": [IMG_W, IMG_H],
                 "n_train_samples": int(tx.shape[0]), "step_per_key": STEP, "tol": TOL},
        "dataset": {"train_v3_tasks": len(train_tasks_v3), "train_v4_tasks": len(train_tasks_v4),
                    "train_steps": len(train_steps), "val_tasks": len(val_tasks_v4), "val_steps": len(val_steps)},
        "heldout_metrics": metrics,
        "checks": {"heldout_x_mae_units": x_mae, "orig_x_mae_units": orig_x_mae,
                   "xhead_dose_exact": metrics["xhead_dose"]["exact_hit"],
                   "xhead_dose_hit1": metrics["xhead_dose"]["hit_1"],
                   "clshead_dose_exact": metrics["clshead_dose"]["exact_hit"]},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    torch.save({"state_dict": model.state_dict(), "img_wh": [IMG_W, IMG_H], "step_per_key": STEP,
                "tol": TOL, "x_range": [X_MIN, X_MAX], "params": n_params, "version": "inkscape_v4",
                "arch": "PixelPolicyInkscapeV2", "x_norm": 400.0}, CKPT)
    print(f"[params] {n_params} train_s={train_s} device={dev}", flush=True)
    print(f"[heldout] x_mae={x_mae} orig_x_mae={orig_x_mae} xhead_dose={metrics['xhead_dose']} "
          f"cls_dose={metrics['clshead_dose']}", flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
