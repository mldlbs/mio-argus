"""M396: single-head v7 training on M395 explicit-fullscreen v5 dataset (expanded near-target targets).

Prereg: results/paper/M396_PREREG.md
Data: artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json (30 tasks/45 steps).
Holdout task%5==0; train other tasks; targets orig + x_before+-8/16/24/32/48 + near {-6,-4,-2,0,2,4,6}.
PixelPolicyInkscapeXOnly 127,009 params loss 1000*MSE(x/400) seed0 lr3e-4 cosine 400 epochs batch32 grad clip5.
0 collection; 1 training run counted 1.0 min (actual recorded).
"""
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m376_train_inkscape_pixel_policy_v2 import signed_dose, IMG_W, IMG_H, STEP, TOL  # noqa: E402
from m384_near_target_expansion import pair_targets  # noqa: E402
from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly, metrics  # noqa: E402

MAN = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json"
OUT = ROOT / "results/computer_use/m396_single_head_v7_fullscreen_v5.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/policy_single_head_v7_m396.pt"
EPOCHS = 400
SEED = 0
BATCH = 32
LR = 3e-4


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
                (val if tid % 5 == 0 else train).append(rec)
    return train, val


def main():
    t0 = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if not MAN.exists():
        raise SystemExit(f"missing M395 v5 manifest: {MAN}")
    man = json.loads(MAN.read_text(encoding="utf-8"))
    if man.get("summary", {}).get("verdict") not in ("collected-ok", "partial"):
        raise SystemExit(f"M395 v5 verdict unusable: {man.get('summary', {}).get('verdict')}")
    train_samples, val_samples = build_samples(man)
    print(f"[data] train_pairs={len(train_samples)} val_pairs={len(val_samples)}", flush=True)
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
    model = PixelPolicyInkscapeXOnly().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS, eta_min=1e-5)
    tx, ttf, tyx = tx.to(dev), ttf.to(dev), tyx.to(dev)
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(tx.shape[0], device=dev)
        tot = 0.0
        for i in range(0, tx.shape[0], BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad()
            px = model(tx[idx], ttf[idx])
            loss = 1000.0 * F.mse_loss(px, tyx[idx])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            tot += float(loss.item()) * len(idx)
        sched.step()
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 100 == 0:
            print(f"[epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
    train_s = round(time.time() - t_train, 2)
    model.eval()

    rows = []
    with torch.no_grad():
        for s in val_samples:
            x = get_img(s["png"]).unsqueeze(0).to(dev)
            tf = torch.tensor([[s["target_x"] / 400.0]], dtype=torch.float32, device=dev)
            px = model(x, tf)
            pred_x = float(px.item()) * 400.0
            pred_d = signed_dose(s["target_x"], pred_x)
            rows.append({**s, "pred_x": round(pred_x, 4), "pred_dose": pred_d,
                         "pred_dose_cls": None, "x_err": abs(pred_x - s["x_before"])})
    m = metrics(rows)
    x_mae = m["x_mae_units"]
    if x_mae is not None and x_mae <= 1.0 and m["dose_exact"] >= 0.80:
        verdict = "learnable"
    elif (x_mae is not None and x_mae <= 2.0) or m["dose_hit1"] >= 0.70:
        verdict = "partial"
    else:
        verdict = "fail_no_signal"
    res = {
        "status": "ok",
        "meta": {"note": "M396 single-head v7 training on M395 explicit fullscreen+'5' viewport v5 data "
                         "(30 tasks/45 steps); expanded old+near targets; fixed holdout task%5==0; 0 collection; "
                         "1 training run counted 1.0 min (actual recorded)",
                 "seconds": round(time.time() - t0, 1), "train_seconds": train_s, "device": str(dev),
                 "params": n_params, "epochs": EPOCHS, "lr": LR, "batch": BATCH, "seed": SEED,
                 "train_pairs": len(train_samples), "val_pairs": len(val_samples)},
        "heldout_metrics": m,
        "checks": {"heldout_x_mae_units": x_mae, "dose_exact": m["dose_exact"], "dose_hit1": m["dose_hit1"],
                   "near_target_exact": m["near_target_exact"], "no_op_precision": m["no_op_precision"],
                   "no_op_recall": m["no_op_recall"]},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    torch.save({"state_dict": model.state_dict(), "img_wh": [IMG_W, IMG_H], "step_per_key": STEP,
                "tol": TOL, "params": n_params, "x_norm": 400.0, "version": "inkscape_m396_single_v7"},
               CKPT)
    print(f"[params] {n_params} train_s={train_s}", flush=True)
    print(f"[heldout] x_mae={x_mae} dose_exact={m['dose_exact']} hit1={m['dose_hit1']} "
          f"near_exact={m['near_target_exact']} noop_prec={m['no_op_precision']} noop_rec={m['no_op_recall']} "
          f"zero_true/pred={m['zero_true_n']}/{m['zero_pred_n']}", flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
