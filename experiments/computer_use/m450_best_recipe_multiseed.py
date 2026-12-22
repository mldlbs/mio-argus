"""M450: four-category per-category best-recipe multi-seed replication (seeds 1 and 2; 8 runs; 0 collect).

Prereg: results/paper/M450_PREREG.md
Dense pairs + AdamW wd0.1 + per-category best lr (Inkscape/Scribus/Blender 3e-4, GIMP 1e-3), fixed task%5==0
holdouts, expanded evaluation pairs; single-head PixelPolicyInkscapeXOnly 127,009 params loss 1000*MSE(x/x_norm)
cosine 400 epochs batch32 clip5 GPU; seeds 1 and 2; seed0 from M449 reused; per-seed + mean/std. 0 collection.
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

OUT = ROOT / "results/computer_use/m450_best_recipe_multiseed.json"
M449_JSON = ROOT / "results/computer_use/m449_dense_wd01_lr_ablation.json"
CKPT_DIR = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation"
EPOCHS = 400
BATCH = 32
WD = 0.1
SEEDS = [1, 2]
LR_PER_CAT = {"inkscape_v7": (3e-4, "3e-4"), "scribus_v1": (3e-4, "3e-4"),
              "blender_v1": (3e-4, "3e-4"), "gimp_v1": (1e-3, "1e-3")}


def train_single(seed, cat, train_samples, dev, lr):
    torch.manual_seed(seed)
    np.random.seed(seed)
    random.seed(seed)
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
            print(f"[{cat['name']}/bestlr/s{seed} epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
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
    m449 = json.loads(M449_JSON.read_text(encoding="utf-8")) if M449_JSON.exists() else {}
    results = {}
    for cat in CATS:
        man_path = ROOT / cat["manifest"]
        if not man_path.exists():
            raise SystemExit(f"missing manifest: {man_path}")
        man = json.loads(man_path.read_text(encoding="utf-8"))
        train_samples, val_samples = build_samples_mode(cat, man, "dense")
        lr, lr_tag = LR_PER_CAT[cat["name"]]
        cat_res = {"manifest": cat["manifest"], "unit": cat["unit"], "x_norm": cat["x_norm"],
                   "train_pairs": len(train_samples), "val_pairs": len(val_samples), "lr": lr, "seeds": {}}
        seed0 = m449.get("categories", {}).get(cat["name"], {}).get("lrs", {}).get(lr_tag)
        if seed0:
            cat_res["seeds"]["0"] = {k: seed0[k] for k in ("x_mae", "dose_exact", "dose_hit1",
                                                           "near_target_exact", "no_op_precision",
                                                           "no_op_recall", "params", "train_seconds") if k in seed0}
        for seed in SEEDS:
            model, n_params, train_s = train_single(seed, cat, train_samples, dev, lr)
            rows = predict_single(cat, model, val_samples, dev)
            m = metrics(rows)
            m.update({"params": n_params, "train_seconds": train_s})
            cat_res["seeds"][str(seed)] = m
            ck = CKPT_DIR / f"{cat['name']}_dense_wd01_bestlr_s{seed}_m450.pt"
            torch.save({"state_dict": model.state_dict(), "img_wh": [392, 248], "x_norm": cat["x_norm"],
                        "step": cat["step"], "max_keys": cat["max_keys"], "params": n_params, "seed": seed,
                        "lr": lr, "weight_decay": WD, "mode": "dense",
                        "version": f"m450_{cat['name']}_dense_wd01_bestlr_s{seed}"}, ck)
            print(f"[{cat['name']}/bestlr/s{seed}] lr={lr} params={n_params} train_s={train_s} "
                  f"x_mae={m['x_mae']} exact={m['dose_exact']} hit1={m['dose_hit1']} "
                  f"near={m['near_target_exact']} noop={m['no_op_precision']}/{m['no_op_recall']}", flush=True)
        agg = {}
        for key in ("x_mae", "dose_exact", "dose_hit1", "near_target_exact", "no_op_precision", "no_op_recall"):
            vals = [v[key] for v in cat_res["seeds"].values() if v.get(key) is not None]
            if vals:
                agg[key] = {"mean": round(float(np.mean(vals)), 4),
                            "std": round(float(np.std(vals)), 4),
                            "values": [round(float(x), 4) for x in vals]}
        cat_res["seed_aggregate"] = agg
        results[cat["name"]] = cat_res
    total_train_s = round(sum(results[c["name"]]["seeds"][str(s)]["train_seconds"]
                              for c in CATS for s in SEEDS), 2)
    res = {
        "status": "ok",
        "meta": {"note": "M450 four-category per-category best-recipe multi-seed replication (seeds 1 and 2; 8 "
                         "training runs) on same M446 dense pairs/fixed task%5==0 holdouts/expanded evaluation; "
                         "PixelPolicyInkscapeXOnly 127,009 params loss 1000*MSE(x/x_norm) dense + AdamW wd0.1 + "
                         "per-category lr (Inkscape/Scribus/Blender 3e-4, GIMP 1e-3) cosine 400 epochs batch32 "
                         "clip5 GPU; seed0 from M449 reused; 0 collection",
                 "seconds": round(time.time() - t_all, 1), "total_train_seconds": total_train_s,
                 "total_train_minutes": round(total_train_s / 60.0, 2), "device": str(dev),
                 "epochs": EPOCHS, "batch": BATCH, "weight_decay": WD,
                 "lr_per_category": {k: v[0] for k, v in LR_PER_CAT.items()},
                 "seeds_run": SEEDS, "n_runs": 8},
        "categories": results,
        "verdict": "450-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps({k: {kk: vv for kk, vv in v["seed_aggregate"].items()
                                       if kk in ("x_mae", "dose_exact", "near_target_exact")}
                                   for k, v in results.items()}, ensure_ascii=False), flush=True)
    print(f"[total_train] {total_train_s}s ({round(total_train_s/60.0,2)} min) elapsed {round(time.time()-t_all,1)}s", flush=True)
    print("[verdict]", res["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
