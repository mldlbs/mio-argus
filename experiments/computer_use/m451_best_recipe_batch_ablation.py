"""M451: four-category best-recipe batch-size ablation -- batch 64 vs 32 (8 runs; 0 collect).

Prereg: results/paper/M451_PREREG.md
Dense pairs + AdamW wd0.1 + per-category best lr (Inkscape/Scribus/Blender 3e-4, GIMP 1e-3), fixed task%5==0
holdouts, expanded evaluation pairs; single-head PixelPolicyInkscapeXOnly 127,009 params loss 1000*MSE(x/x_norm)
seed0 cosine 400 epochs clip5 GPU; compare batch 64 vs batch 32 (both retrained same recipe). 0 collection,
8 training runs.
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

OUT = ROOT / "results/computer_use/m451_best_recipe_batch_ablation.json"
CKPT_DIR = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation"
EPOCHS = 400
SEED = 0
WD = 0.1
BS_LIST = [64, 32]
LR_PER_CAT = {"inkscape_v7": 3e-4, "scribus_v1": 3e-4, "blender_v1": 3e-4, "gimp_v1": 1e-3}


def train_single(cat, train_samples, dev, bs, lr):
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
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=WD)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS, eta_min=1e-5)
    tx, ttf, tyx = tx.to(dev), ttf.to(dev), tyx.to(dev)
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(tx.shape[0], device=dev)
        tot = 0.0
        for i in range(0, tx.shape[0], bs):
            idx = perm[i:i + bs]
            opt.zero_grad()
            px = model(tx[idx], ttf[idx])
            loss = 1000.0 * F.mse_loss(px, tyx[idx])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            tot += float(loss.item()) * len(idx)
        sched.step()
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 100 == 0:
            print(f"[{cat['name']}/bs{bs} epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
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
    results = {}
    for cat in CATS:
        man_path = ROOT / cat["manifest"]
        if not man_path.exists():
            raise SystemExit(f"missing manifest: {man_path}")
        man = json.loads(man_path.read_text(encoding="utf-8"))
        train_samples, val_samples = build_samples_mode(cat, man, "dense")
        lr = LR_PER_CAT[cat["name"]]
        cat_res = {"manifest": cat["manifest"], "unit": cat["unit"], "x_norm": cat["x_norm"],
                   "train_pairs": len(train_samples), "val_pairs": len(val_samples), "lr": lr, "batches": {}}
        for bs in BS_LIST:
            model, n_params, train_s = train_single(cat, train_samples, dev, bs, lr)
            rows = predict_single(cat, model, val_samples, dev)
            m = metrics(rows)
            tag = str(bs)
            m.update({"params": n_params, "train_seconds": train_s, "batch": bs, "lr": lr})
            cat_res["batches"][tag] = m
            ck = CKPT_DIR / f"{cat['name']}_dense_wd01_bestlr_bs{tag}_m451.pt"
            torch.save({"state_dict": model.state_dict(), "img_wh": [392, 248], "x_norm": cat["x_norm"],
                        "step": cat["step"], "max_keys": cat["max_keys"], "params": n_params, "batch": bs,
                        "lr": lr, "weight_decay": WD, "mode": "dense",
                        "version": f"m451_{cat['name']}_dense_wd01_bestlr_bs{tag}"}, ck)
            print(f"[{cat['name']}/bs{tag}] train_pairs={len(train_samples)} val_pairs={len(val_samples)} "
                  f"params={n_params} train_s={train_s} x_mae={m['x_mae']} exact={m['dose_exact']} "
                  f"hit1={m['dose_hit1']} near={m['near_target_exact']} "
                  f"noop={m['no_op_precision']}/{m['no_op_recall']}", flush=True)
        results[cat["name"]] = cat_res
    total_train_s = round(sum(results[c["name"]]["batches"][str(b)]["train_seconds"]
                              for c in CATS for b in BS_LIST), 2)
    res = {
        "status": "ok",
        "meta": {"note": "M451 four-category best-recipe batch-size ablation: batch 64 vs 32; dense pairs + AdamW "
                         "wd0.1 + per-category best lr (Inkscape/Scribus/Blender 3e-4, GIMP 1e-3), holdout always "
                         "expanded pairs; single-head PixelPolicyInkscapeXOnly 127,009 params seed0 cosine 400 "
                         "epochs clip5 GPU; both retrained; 0 collection, 8 training runs",
                 "seconds": round(time.time() - t_all, 1), "total_train_seconds": total_train_s,
                 "total_train_minutes": round(total_train_s / 60.0, 2), "device": str(dev),
                 "epochs": EPOCHS, "bs_list": BS_LIST, "weight_decay": WD,
                 "lr_per_category": LR_PER_CAT, "seed": SEED, "n_runs": 8},
        "categories": results,
        "verdict": "451-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps({k: {e: [v["batches"][e]["x_mae"], v["batches"][e]["dose_exact"],
                                        v["batches"][e]["near_target_exact"], v["batches"][e]["train_seconds"]]
                                        for e in ("64", "32") if e in v["batches"]}
                                   for k, v in results.items()}, ensure_ascii=False), flush=True)
    print(f"[total_train] {total_train_s}s ({round(total_train_s/60.0,2)} min) elapsed {round(time.time()-t_all,1)}s", flush=True)
    print("[verdict]", res["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
