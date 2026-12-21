"""M447: four-category dense + AdamW wd0.1 vs dense + Adam wd0 (8 runs; 0 collect).

Prereg: results/paper/M447_PREREG.md
Dense pairs (same as M446: expanded + extra intermediate offsets), fixed task%5==0 holdouts, expanded evaluation
pairs; single-head PixelPolicyInkscapeXOnly 127,009 params loss 1000*MSE(x/x_norm) seed0 lr3e-4 cosine 400 epochs
batch32 clip5 GPU; compare dense + AdamW wd=0.1 vs dense + Adam wd=0 (both retrained same recipe). 0 collection.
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
from m437_four_category_ablation import CATS, dose_for, metrics  # noqa: E402
from m446_dense_offset_ablation import build_samples_mode  # noqa: E402

OUT = ROOT / "results/computer_use/m447_dense_wd01_ablation.json"
M446_JSON = ROOT / "results/computer_use/m446_dense_offset_ablation.json"
CKPT_DIR = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation"
EPOCHS = 400
BATCH = 32
LR = 3e-4
SEED = 0
CONFIGS = [("adam", 0.0), ("wd01", 0.1)]


def train_single(cat, train_samples, dev, tag, wd):
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    imgs = {}

    def get_img(p):
        if p not in imgs:
            imgs[p] = load_img(ROOT / p)
        return imgs[p]

    xn = cat["x_norm"]
    tx = torch.stack([get_img(s["png"]) for s in train_samples])
    ttf = torch.tensor([[s["target_x"] / xn] for s in train_samples], dtype=torch.float32)
    tyx = torch.tensor([s["x_before"] / xn for s in train_samples], dtype=torch.float32)
    model = PixelPolicyInkscapeXOnly().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    if wd > 0:
        opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=wd)
    else:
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
            print(f"[{cat['name']}/dense/{tag} epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
    return model, n_params, round(time.time() - t_train, 2)


def predict_single(cat, model, val_samples, dev):
    xn = cat["x_norm"]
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
            tf = torch.tensor([[s["target_x"] / xn]], dtype=torch.float32, device=dev)
            px = model(x, tf)
            pred_x = float(px.item()) * xn
            pred_d = dose_for(cat, s["target_x"], pred_x)
            rows.append({**s, "pred_x": round(pred_x, 4), "pred_dose": pred_d,
                         "x_err": abs(pred_x - s["x_before"])})
    return rows


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    CKPT_DIR.mkdir(parents=True, exist_ok=True)
    m446 = json.loads(M446_JSON.read_text(encoding="utf-8")) if M446_JSON.exists() else {}
    results = {}
    for cat in CATS:
        man_path = ROOT / cat["manifest"]
        if not man_path.exists():
            raise SystemExit(f"missing manifest: {man_path}")
        man = json.loads(man_path.read_text(encoding="utf-8"))
        train_samples, val_samples = build_samples_mode(cat, man, "dense")
        cat_res = {"manifest": cat["manifest"], "unit": cat["unit"], "x_norm": cat["x_norm"],
                   "train_pairs": len(train_samples), "val_pairs": len(val_samples), "configs": {}}
        prev = m446.get("categories", {}).get(cat["name"], {}).get("modes", {}).get("dense")
        if prev:
            cat_res["configs"]["dense_adam_m446_ref"] = {k: prev[k] for k in ("x_mae", "dose_exact", "dose_hit1",
                                                                              "near_target_exact", "no_op_precision",
                                                                              "no_op_recall", "train_seconds") if k in prev}
        for tag, wd in CONFIGS:
            model, n_params, train_s = train_single(cat, train_samples, dev, tag, wd)
            rows = predict_single(cat, model, val_samples, dev)
            m = metrics(rows)
            m.update({"params": n_params, "train_seconds": train_s, "weight_decay": wd})
            cat_res["configs"][tag] = m
            ck = CKPT_DIR / f"{cat['name']}_dense_{tag}_m447.pt"
            torch.save({"state_dict": model.state_dict(), "img_wh": [392, 248], "x_norm": cat["x_norm"],
                        "step": cat["step"], "max_keys": cat["max_keys"], "params": n_params,
                        "weight_decay": wd, "mode": "dense", "version": f"m447_{cat['name']}_dense_{tag}"}, ck)
            print(f"[{cat['name']}/dense/{tag}] train_pairs={len(train_samples)} val_pairs={len(val_samples)} "
                  f"params={n_params} train_s={train_s} x_mae={m['x_mae']} exact={m['dose_exact']} "
                  f"hit1={m['dose_hit1']} near={m['near_target_exact']} "
                  f"noop={m['no_op_precision']}/{m['no_op_recall']}", flush=True)
        results[cat["name"]] = cat_res
    total_train_s = round(sum(results[c["name"]]["configs"][t]["train_seconds"]
                              for c in CATS for t, _ in CONFIGS), 2)
    res = {
        "status": "ok",
        "meta": {"note": "M447 four-category dense + AdamW wd0.1 vs dense + Adam wd0: dense pairs same as M446, "
                         "holdout always expanded pairs; single-head PixelPolicyInkscapeXOnly 127,009 params seed0 "
                         "lr3e-4 cosine 400 epochs batch32 clip5 GPU; both retrained same recipe; 0 collection, "
                         "8 training runs",
                 "seconds": round(time.time() - t_all, 1), "total_train_seconds": total_train_s,
                 "total_train_minutes": round(total_train_s / 60.0, 2), "device": str(dev),
                 "epochs": EPOCHS, "lr": LR, "batch": BATCH, "seed": SEED, "configs": ["adam", "wd01"], "n_runs": 8},
        "categories": results,
        "verdict": "447-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps({k: {e: [v["configs"][e]["x_mae"], v["configs"][e]["dose_exact"],
                                        v["configs"][e]["near_target_exact"], v["configs"][e]["train_seconds"]]
                                        for e in ("adam", "wd01", "dense_adam_m446_ref") if e in v["configs"]}
                                   for k, v in results.items()}, ensure_ascii=False), flush=True)
    print(f"[total_train] {total_train_s}s ({round(total_train_s/60.0,2)} min) elapsed {round(time.time()-t_all,1)}s", flush=True)
    print("[verdict]", res["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
