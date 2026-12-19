"""M370: Sprint 2 Inkscape pixel policy v1 offline training (wait for M369 data collection).

Prereg: results/paper/M370_PREREG.md
Data: artifacts/computer_use/m5v/sprint2_inkscape_arrow/manifest.json (M369).
Hold out tasks with task_idx%5==0; train others. Each collected step paired with target_x +
x_before+-16,+-32 (clamped [6,214]) -> regression x_before (SVG units) + 31-class signed dose.
0 collection; training counted 1.0 min when executed after data exists.
"""
import json
import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow"
MANIFEST = DATA_DIR / "manifest.json"
OUT = ROOT / "results/computer_use/m370_inkscape_pixel_policy_v1.json"
CKPT = DATA_DIR / "policy_inkscape_v1.pt"
STEP = 2.0
TOL = 2.0
X_MIN, X_MAX = 6.0, 214.0
IMG_W, IMG_H = 196, 124
EPOCHS = 120
SEED = 0
BATCH = 32
DOSE_N = 31          # signed -15..+15
DOSE_OFFSET = 15


class PixelPolicyInkscapeV1(nn.Module):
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
        self.dose_head = nn.Linear(64, DOSE_N)

    def forward(self, img, tf):
        h = self.cnn(img).flatten(1)
        h = torch.cat([h, tf], dim=1)
        h = self.fc(h)
        return self.x_head(h).squeeze(-1), self.dose_head(h)


def load_img(path):
    im = Image.open(path).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1)


def signed_dose(target_x, x_before):
    d = int(round((target_x - x_before) / STEP))
    return int(min(15, max(-15, d)))


def target_set(x_before, orig_target):
    ts = [float(orig_target)]
    for off in (-32.0, -16.0, 16.0, 32.0):
        t = x_before + off
        if X_MIN <= t <= X_MAX and abs(t - x_before) >= STEP:
            ts.append(float(t))
    # dedupe preserving order
    out = []
    for t in ts:
        if all(abs(t - u) > 1e-6 for u in out):
            out.append(t)
    return out


def main():
    t0 = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    if not MANIFEST.exists():
        raise SystemExit(f"missing M369 manifest (data not collected yet): {MANIFEST}")
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    verdict_data = man.get("summary", {}).get("verdict")
    if verdict_data not in ("collected-ok", "partial"):
        raise SystemExit(f"M369 data verdict not usable: {verdict_data}")
    tasks = man.get("tasks", [])
    train_steps, val_steps = [], []
    for t in tasks:
        idx = int(t["task"])
        row = t
        for st in t.get("steps", []):
            rec = {"task": idx, "png": st["png"], "x_before": float(st["x_before"]),
                   "target_x": float(t["target_x"]), "orig_dir": st.get("action_dir"),
                   "orig_d": int(st.get("action_d", 0))}
            if idx % 5 == 0:
                val_steps.append(rec)
            else:
                train_steps.append(rec)
    print(f"[data] train_steps={len(train_steps)} val_steps={len(val_steps)}", flush=True)

    imgs = {}

    def get_img(p):
        if p not in imgs:
            imgs[p] = load_img(ROOT / p)
        return imgs[p]

    tx, ttf, tyx, tyd = [], [], [], []
    for s in train_steps:
        img = get_img(s["png"])
        for tgt in target_set(s["x_before"], s["target_x"]):
            tx.append(img)
            ttf.append([tgt / 400.0])
            tyx.append(s["x_before"])
            tyd.append(signed_dose(tgt, s["x_before"]) + DOSE_OFFSET)
    tx = torch.stack(tx)
    ttf = torch.tensor(ttf, dtype=torch.float32)
    tyx = torch.tensor(tyx, dtype=torch.float32)
    tyd = torch.tensor(tyd, dtype=torch.long)
    print(f"[train_tensors] n={tx.shape[0]} shape={tuple(tx.shape)} targets_per_step~{tx.shape[0]/max(1,len(train_steps)):.1f}", flush=True)

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = PixelPolicyInkscapeV1().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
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
            loss = F.mse_loss(px, tyx[idx]) + F.cross_entropy(pd, tyd[idx])
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 40 == 0:
            print(f"[epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
    train_s = round(time.time() - t_train, 2)
    model.eval()

    # held-out validation across target sets
    x_errs, dose_exact, dose_hit1, cls_exact, cls_hit1 = [], [], [], [], []
    orig_rows = []
    with torch.no_grad():
        for s in val_steps:
            img = get_img(s["png"]).unsqueeze(0).to(dev)
            for tgt in target_set(s["x_before"], s["target_x"]):
                tf = torch.tensor([[tgt / 400.0]], dtype=torch.float32, device=dev)
                px, pd = model(img, tf)
                pred_x = float(px.item())
                pred_d = signed_dose(tgt, pred_x)
                cls_d = int(pd.argmax(dim=1).item()) - DOSE_OFFSET
                true_d = signed_dose(tgt, s["x_before"])
                x_errs.append(abs(pred_x - s["x_before"]))
                dose_exact.append(abs(pred_d - true_d))
                dose_hit1.append(abs(pred_d - true_d))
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
    if x_mae is not None and x_mae <= 2.0 and metrics["xhead_dose"]["exact_hit"] >= 0.80:
        verdict = "learnable"
    elif ((x_mae is not None and x_mae <= 6.0) or metrics["xhead_dose"]["hit_1"] >= 0.70):
        verdict = "partial"
    else:
        verdict = "fail_no_signal"
    res = {
        "status": "ok",
        "meta": {"note": "M370 Sprint 2 Inkscape pixel policy v1 offline training; 196x124 RGB + target_x/400 -> "
                         "x regression (SVG units) + 31-class signed dose head; paired targets orig +-16/32; "
                         "task holdout task_idx%5==0; no synthetic image aug; 0 collection; training counted 1.0 min",
                 "seconds": round(time.time() - t0, 1), "train_seconds": train_s, "device": str(dev),
                 "params": n_params, "epochs": EPOCHS, "batch": BATCH, "img_wh": [IMG_W, IMG_H],
                 "n_train_samples": int(tx.shape[0]), "step_per_key": STEP, "tol": TOL},
        "dataset": {"train_steps": len(train_steps), "val_steps": len(val_steps),
                    "data_verdict": verdict_data},
        "heldout_metrics": metrics,
        "checks": {"heldout_x_mae_units": x_mae, "orig_x_mae_units": orig_x_mae,
                   "xhead_dose_exact": metrics["xhead_dose"]["exact_hit"],
                   "xhead_dose_hit1": metrics["xhead_dose"]["hit_1"],
                   "clshead_dose_exact": metrics["clshead_dose"]["exact_hit"]},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    torch.save({"state_dict": model.state_dict(), "img_wh": [IMG_W, IMG_H], "step_per_key": STEP,
                "tol": TOL, "x_range": [X_MIN, X_MAX], "params": n_params, "version": "inkscape_v1",
                "arch": "PixelPolicyInkscapeV1"}, CKPT)
    print(f"[params] {n_params} train_s={train_s} device={dev}", flush=True)
    print(f"[heldout] x_mae={x_mae} orig_x_mae={orig_x_mae} xhead_dose={metrics['xhead_dose']} "
          f"cls_dose={metrics['clshead_dose']}", flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}")


if __name__ == "__main__":
    main()
