"""M467: Blender x+z joint multi-template single-policy probe (1 training run; 0 collect).

Prereg: results/paper/M467_PREREG.md
Merge Blender x template (M411 manifest, bounds [-8,8]) and z template (M464 manifest, bounds [-6,6]) dense train
pairs; holdout task%5==0 evaluated with expanded pairs per template separately. Single PixelPolicyInkscapeXOnly
127,009 params, loss 1000*MSE, x_norm 20, step 1.0, max_keys 8, AdamW wd0.1 lr3e-4 cosine 400 epochs batch32 clip5
GPU seed0. 1 training run, 0 collection.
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

X_MAN = ROOT / "artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json"
Z_MAN = ROOT / "artifacts/computer_use/m5v/sprint3_blender_z_v1/manifest.json"
OUT = ROOT / "results/computer_use/m467_blender_xz_joint_policy.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint3_blender_v1/policy_blender_xz_joint_m467.pt"

X_NORM = 20.0
STEP = 1.0
MAX_KEYS = 8
OLD = [-8.0, -6.0, -4.0, -3.0, 3.0, 4.0, 6.0, 8.0]
NEAR = [-2.0, -1.0, 0.0, 1.0, 2.0]
EXTRA = [-7.0, -5.0, 5.0, 7.0]
NEAR_THRESH = 2.0
EPOCHS = 400
BATCH = 32
LR = 3e-4
WD = 0.1
SEED = 0


def dose_for(target, cur):
    d = int(round((target - cur) / STEP))
    return int(max(-MAX_KEYS, min(MAX_KEYS, d)))


def pairs_for(cur, orig_target, mode, lo, hi):
    ts = [float(orig_target)]
    offs = OLD + NEAR + (EXTRA if mode == "dense" else [])
    for off in offs:
        t = cur + off
        if lo <= t <= hi and all(abs(t - u) > 1e-6 for u in ts):
            ts.append(float(t))
    return [{"target": t, "dose": dose_for(t, cur), "is_near": abs(t - cur) <= NEAR_THRESH + 1e-9} for t in ts]


def build_template(man_path, template, lo, hi, skey, tkey):
    man = json.loads(man_path.read_text(encoding="utf-8"))
    train, val = [], []
    for t in man["tasks"]:
        if not (t.get("reset_ok") and t.get("selection", {}).get("selected")
                and t.get("success") is True and t.get("error") is None):
            continue
        tid = int(t["task"])
        tgt = float(t[tkey])
        eval_fold = (tid % 5 == 0)
        for st in t.get("steps", []):
            if not st.get("png"):
                continue
            cur = float(st[skey])
            for pr in pairs_for(cur, tgt, "expanded" if eval_fold else "dense", lo, hi):
                rec = {"template": template, "task": tid, "step": int(st["step"]), "png": st["png"],
                       "cur": cur, "target": float(pr["target"]), "dose": int(pr["dose"]),
                       "is_near": bool(pr["is_near"])}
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
    x_tr, x_va = build_template(X_MAN, "x", -8.0, 8.0, "x_before", "target_x")
    z_tr, z_va = build_template(Z_MAN, "z", -6.0, 6.0, "z_before", "target_z")
    train = x_tr + z_tr
    print(f"[data] x train/val {len(x_tr)}/{len(x_va)}; z train/val {len(z_tr)}/{len(z_va)}; merged train {len(train)}",
          flush=True)
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    imgs = {}

    def get_img(p):
        if p not in imgs:
            imgs[p] = load_img(ROOT / p)
        return imgs[p]

    tx = torch.stack([get_img(s["png"]) for s in train])
    ttf = torch.tensor([[s["target"] / X_NORM] for s in train], dtype=torch.float32)
    tyc = torch.tensor([s["cur"] / X_NORM for s in train], dtype=torch.float32)
    model = PixelPolicyInkscapeXOnly().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WD)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS, eta_min=1e-5)
    tx, ttf, tyc = tx.to(dev), ttf.to(dev), tyc.to(dev)
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(tx.shape[0], device=dev)
        tot = 0.0
        for i in range(0, tx.shape[0], BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad()
            pc = model(tx[idx], ttf[idx])
            loss = 1000.0 * F.mse_loss(pc, tyc[idx])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            tot += float(loss.item()) * len(idx)
        sched.step()
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 100 == 0:
            print(f"[joint epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
    train_s = round(time.time() - t_train, 2)
    model.eval()

    def predict(val):
        rows = []
        with torch.no_grad():
            for s in val:
                x = get_img(s["png"]).unsqueeze(0).to(dev)
                tf = torch.tensor([[s["target"] / X_NORM]], dtype=torch.float32, device=dev)
                pc = model(x, tf)
                pred = float(pc.item()) * X_NORM
                rows.append({**s, "pred": round(pred, 4), "pred_dose": dose_for(s["target"], pred),
                             "x_err": abs(pred - s["cur"])})
        return rows

    xm = metrics(predict(x_va))
    zm = metrics(predict(z_va))
    xm.update({"params": n_params, "train_seconds": train_s})
    zm.update({"params": n_params, "train_seconds": train_s})
    torch.save({"state_dict": model.state_dict(), "img_wh": [392, 248], "x_norm": X_NORM, "step": STEP,
                "max_keys": MAX_KEYS, "params": n_params, "templates": ["blender_x", "blender_z"],
                "version": "m467_blender_xz_joint"}, CKPT)
    res = {"status": "ok",
           "meta": {"note": "M467 Blender x+z joint multi-template single-policy probe: one 127,009-param "
                            "PixelPolicyInkscapeXOnly trained on merged dense train pairs from M411 x template and "
                            "M464 z template; evaluated separately on each holdout task%5==0 expanded pairs; AdamW "
                            "wd0.1 lr3e-4 cosine 400 epochs batch32 clip5 GPU seed0; 1 training run, 0 collection",
                    "seconds": round(time.time() - t_all, 1), "device": str(dev),
                    "x_train_pairs": len(x_tr), "z_train_pairs": len(z_tr), "merged_train_pairs": len(train),
                    "x_val_pairs": len(x_va), "z_val_pairs": len(z_va),
                    "epochs": EPOCHS, "lr": LR, "weight_decay": WD, "batch": BATCH, "seed": SEED},
           "x_holdout": xm, "z_holdout": zm,
           "separate_refs": {"x_m447": {"x_mae": 0.0003, "dose_exact": 1.0, "near_target_exact": 1.0},
                             "z_m465": {"x_mae": 0.0004, "dose_exact": 1.0, "near_target_exact": 1.0}},
           "verdict": "467-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[x_holdout] params={n_params} train_s={train_s} x_mae={xm['x_mae']} exact={xm['dose_exact']} "
          f"hit1={xm['dose_hit1']} near={xm['near_target_exact']} noop={xm['no_op_precision']}/{xm['no_op_recall']}",
          flush=True)
    print(f"[z_holdout] x_mae={zm['x_mae']} exact={zm['dose_exact']} hit1={zm['dose_hit1']} "
          f"near={zm['near_target_exact']} noop={zm['no_op_precision']}/{zm['no_op_recall']}", flush=True)
    print("[verdict]", res["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
