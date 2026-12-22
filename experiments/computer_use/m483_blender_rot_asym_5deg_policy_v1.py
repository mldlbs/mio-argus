"""M483: Blender rotation v2 asymmetric-object 5-deg grid pixel policy v1 -- 127,009 params single-head, dense pairs, holdout task%5==0.

Prereg: results/paper/M483_PREREG.md
Data: artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym_5deg/manifest.json (asymmetric ProbeCube + blue child
markers hide_select; x_norm 180, step 5 deg, max_keys 8, bounds [-150,150] deg). Same pair spec/recipe as M479;
compare against M479 15-deg dataset to test the small-data bottleneck. 1 training run, 0 collection.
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
from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly  # noqa: E402
from m376_train_inkscape_pixel_policy_v2 import load_img  # noqa: E402

MANIFEST = ROOT / "artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym_5deg/manifest.json"
OUT = ROOT / "results/computer_use/m483_blender_rot_asym_5deg_policy_v1.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym_5deg/policy_blender_rot_asym_5deg_v1_m483.pt"

X_NORM = 180.0
STEP = 5.0
MAX_KEYS = 8
X_MIN, X_MAX = -150.0, 150.0
OLD_KEYS = [-8, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 8]
NEAR_KEYS = [-2, -1, 0, 1, 2]
EXTRA_KEYS = [-7, 7]
NEAR_THRESH = 2.0 * STEP
EPOCHS = 400
BATCH = 32
LR = 3e-4
WD = 0.1
SEED = 0


def dose_for(target, cur):
    d = int(round((target - cur) / STEP))
    return int(max(-MAX_KEYS, min(MAX_KEYS, d)))


def pairs_for(cur, orig_target, mode):
    ts = [float(orig_target)]
    keys = OLD_KEYS + NEAR_KEYS + (EXTRA_KEYS if mode == "dense" else [])
    for k in keys:
        t = cur + k * STEP
        if X_MIN <= t <= X_MAX and all(abs(t - u) > 1e-6 for u in ts):
            ts.append(float(t))
    return [{"target": t, "dose": dose_for(t, cur), "is_near": abs(t - cur) <= NEAR_THRESH + 1e-9} for t in ts]


def build_samples(man):
    train, val = [], []
    for t in man["tasks"]:
        if not (t.get("reset_ok") and t.get("selection", {}).get("selected")
                and t.get("success") is True and t.get("error") is None):
            continue
        tid = int(t["task"])
        tgt = float(t["target_deg"])
        eval_fold = (tid % 5 == 0)
        for st in t.get("steps", []):
            if not st.get("png"):
                continue
            cur = float(st["deg_before"])
            for pr in pairs_for(cur, tgt, "expanded" if eval_fold else "dense"):
                rec = {"task": tid, "step": int(st["step"]), "png": st["png"], "deg_before": cur,
                       "target_deg": float(pr["target"]), "dose": int(pr["dose"]), "is_near": bool(pr["is_near"])}
                (val if eval_fold else train).append(rec)
    return train, val


def metrics(rows):
    pred = np.array([r["pred_dose"] for r in rows])
    true = np.array([r["dose"] for r in rows])
    xerr = np.array([r["x_err"] for r in rows])
    near = np.array([r["is_near"] for r in rows])
    zt, zp = true == 0, pred == 0
    return {"n_pairs": len(rows),
            "x_mae": round(float(xerr.mean()), 4) if len(rows) else None,
            "dose_exact": round(float((pred == true).mean()), 4) if len(rows) else None,
            "dose_hit1": round(float((np.abs(pred - true) <= 1).mean()), 4) if len(rows) else None,
            "near_target_n": int(near.sum()),
            "near_target_exact": round(float((pred[near] == true[near]).mean()), 4) if near.any() else None,
            "zero_true": int(zt.sum()), "zero_pred": int(zp.sum()),
            "no_op_precision": round(float((zp & zt).sum() / zp.sum()), 4) if zp.any() else None,
            "no_op_recall": round(float((zp & zt).sum() / zt.sum()), 4) if zt.any() else None}


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    train, val = build_samples(man)
    print(f"[data] train_pairs={len(train)} val_pairs={len(val)}", flush=True)
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    imgs = {}

    def get_img(p):
        if p not in imgs:
            imgs[p] = load_img(ROOT / p)
        return imgs[p]

    tx = torch.stack([get_img(s["png"]) for s in train])
    ttf = torch.tensor([[s["target_deg"] / X_NORM] for s in train], dtype=torch.float32)
    tdc = torch.tensor([s["deg_before"] / X_NORM for s in train], dtype=torch.float32)
    model = PixelPolicyInkscapeXOnly().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WD)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS, eta_min=1e-5)
    tx, ttf, tdc = tx.to(dev), ttf.to(dev), tdc.to(dev)
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(tx.shape[0], device=dev)
        tot = 0.0
        for i in range(0, tx.shape[0], BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad()
            pd = model(tx[idx], ttf[idx])
            loss = 1000.0 * F.mse_loss(pd, tdc[idx])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            tot += float(loss.item()) * len(idx)
        sched.step()
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 100 == 0:
            print(f"[rot/{SEED} epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
    train_s = round(time.time() - t_train, 2)
    model.eval()
    rows = []
    with torch.no_grad():
        for s in val:
            x = get_img(s["png"]).unsqueeze(0).to(dev)
            tf = torch.tensor([[s["target_deg"] / X_NORM]], dtype=torch.float32, device=dev)
            pd = model(x, tf)
            pred_deg = float(pd.item()) * X_NORM
            rows.append({**s, "pred_deg": round(pred_deg, 4),
                         "pred_dose": dose_for(s["target_deg"], pred_deg),
                         "x_err": abs(pred_deg - s["deg_before"])})
    m = metrics(rows)
    m.update({"params": n_params, "train_seconds": train_s})
    torch.save({"state_dict": model.state_dict(), "img_wh": [392, 248], "x_norm": X_NORM, "step": STEP,
                "max_keys": MAX_KEYS, "params": n_params, "axis": "rotation_z_deg_asym_5deg",
                "task_template": "rotation_z_asym_5deg", "version": "m483_blender_rot_asym_5deg_v1"}, CKPT)
    res = {"status": "ok",
           "meta": {"note": "M483 Blender rotation v2 asymmetric-object 5-deg grid pixel policy v1: 127,009 params "
                            "single-head, dense train pairs / expanded holdout pairs task%5==0, AdamW wd0.1 lr3e-4 "
                            "cosine 400 epochs batch32 clip5 GPU seed0; x_norm 180 step 5 deg max_keys 8 bounds "
                            "[-150,150]; 1 training run, 0 collection",
                    "seconds": round(time.time() - t_all, 1), "device": str(dev),
                    "train_pairs": len(train), "val_pairs": len(val), "epochs": EPOCHS,
                    "lr": LR, "weight_decay": WD, "batch": BATCH, "seed": SEED},
           "holdout": m,
           "m479_15deg_ref": {"x_mae": 11.4045, "dose_exact": 0.6951, "dose_hit1": 0.8659,
                              "near_target_exact": 0.6667, "no_op_precision": 0.667, "no_op_recall": 0.667},
           "verdict": "483-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[holdout] params={n_params} train_s={train_s} x_mae={m['x_mae']} exact={m['dose_exact']} "
          f"hit1={m['dose_hit1']} near={m['near_target_exact']} noop={m['no_op_precision']}/{m['no_op_recall']}",
          flush=True)
    print("[verdict]", res["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
