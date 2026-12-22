"""M459: independent-fold validation of recommended recipes -- holdout fold task%5==2 (4 training runs; 0 collect).

Prereg: results/paper/M459_PREREG.md
Dense train pairs (non-fold tasks), expanded eval pairs on fold2 tasks (task%5==2); fold0 tasks return to train.
Recommended recipes: dense + AdamW wd0.1 + per-category lr (Inkscape/Scribus/Blender 3e-4, GIMP 1e-3), seed0,
batch32, 400 epochs, clip5 GPU. Compare fold2 metrics vs fold0 (M451 batch32 same recipe). 4 runs, 0 collection.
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
from m446_dense_offset_ablation import pairs_for_mode  # noqa: E402

OUT = ROOT / "results/computer_use/m459_independent_fold_validation.json"
M451_JSON = ROOT / "results/computer_use/m451_best_recipe_batch_ablation.json"
CKPT_DIR = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation"
EPOCHS = 400
BATCH = 32
WD = 0.1
SEED = 0
FOLD = 2
LR_PER_CAT = {"inkscape_v7": 3e-4, "scribus_v1": 3e-4, "blender_v1": 3e-4, "gimp_v1": 1e-3}


def build_samples_fold(cat, man, fold):
    train, val = [], []
    for t in man["tasks"]:
        valid = bool(t.get("valid") is True or (
            t.get("reset_ok") and t.get("selection", {}).get("selected")
            and (t.get("success") is True or t.get("reached") is True) and t.get("error") is None))
        if not valid:
            continue
        tid = int(t["task"])
        tx = float(t["target_x"])
        eval_fold = (tid % 5 == fold)
        for st in t.get("steps", []):
            if not st.get("png"):
                continue
            xb = float(st["x_before"])
            for pr in pairs_for_mode(cat, xb, tx, "expanded" if eval_fold else "dense"):
                rec = {"task": tid, "step": int(st["step"]), "png": st["png"], "x_before": xb,
                       "target_x": float(pr["target_x"]), "delta": float(pr["delta"]),
                       "dose": int(pr["dose"]), "is_near": bool(pr["is_near"])}
                (val if eval_fold else train).append(rec)
    return train, val


def train_single(cat, train_samples, dev, lr):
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
            print(f"[{cat['name']}/fold{FOLD} epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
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
    m451 = json.loads(M451_JSON.read_text(encoding="utf-8")) if M451_JSON.exists() else {}
    results = {}
    for cat in CATS:
        man_path = ROOT / cat["manifest"]
        if not man_path.exists():
            raise SystemExit(f"missing manifest: {man_path}")
        man = json.loads(man_path.read_text(encoding="utf-8"))
        train_samples, val_samples = build_samples_fold(cat, man, FOLD)
        lr = LR_PER_CAT[cat["name"]]
        model, n_params, train_s = train_single(cat, train_samples, dev, lr)
        rows = predict_single(cat, model, val_samples, dev)
        m = metrics(rows)
        m.update({"params": n_params, "train_seconds": train_s, "lr": lr,
                  "train_pairs": len(train_samples), "val_pairs": len(val_samples)})
        ck = CKPT_DIR / f"{cat['name']}_fold2_bestlr_m459.pt"
        torch.save({"state_dict": model.state_dict(), "img_wh": [392, 248], "x_norm": cat["x_norm"],
                    "step": cat["step"], "max_keys": cat["max_keys"], "params": n_params, "lr": lr,
                    "weight_decay": WD, "mode": "dense", "fold": FOLD,
                    "version": f"m459_{cat['name']}_fold2_bestlr"}, ck)
        ref = m451.get("categories", {}).get(cat["name"], {}).get("batches", {}).get("32")
        ref_small = {k: ref[k] for k in ("x_mae", "dose_exact", "dose_hit1", "near_target_exact",
                                         "no_op_precision", "no_op_recall", "train_seconds") if k in ref} if ref else None
        results[cat["name"]] = {"manifest": cat["manifest"], "unit": cat["unit"], "x_norm": cat["x_norm"],
                                "fold2": m, "fold0_m451_ref": ref_small,
                                "delta_fold2_minus_fold0": {
                                    "x_mae": round(m["x_mae"] - ref["x_mae"], 4) if ref else None,
                                    "dose_exact": round(m["dose_exact"] - ref["dose_exact"], 4) if ref else None,
                                    "near_target_exact": round((m["near_target_exact"] or 0) - (ref["near_target_exact"] or 0), 4) if ref else None,
                                }}
        print(f"[{cat['name']}/fold2] train_pairs={len(train_samples)} val_pairs={len(val_samples)} lr={lr} "
              f"params={n_params} train_s={train_s} x_mae={m['x_mae']} exact={m['dose_exact']} "
              f"hit1={m['dose_hit1']} near={m['near_target_exact']} "
              f"noop={m['no_op_precision']}/{m['no_op_recall']} | fold0_ref x_mae={ref.get('x_mae') if ref else None}",
              flush=True)
    total_train_s = round(sum(results[c["name"]]["fold2"]["train_seconds"] for c in CATS), 2)
    res = {
        "status": "ok",
        "meta": {"note": "M459 independent-fold validation of recommended recipes: holdout fold task%5==2 (fold0 "
                         "back in train), dense train pairs, expanded eval pairs on fold2; single-head "
                         "PixelPolicyInkscapeXOnly 127,009 params dense + AdamW wd0.1 + per-category lr, seed0 "
                         "batch32 cosine 400 epochs clip5 GPU; compare fold2 vs fold0 (M451 batch32); 0 collection, "
                         "4 training runs",
                 "seconds": round(time.time() - t_all, 1), "total_train_seconds": total_train_s,
                 "total_train_minutes": round(total_train_s / 60.0, 2), "device": str(dev),
                 "fold": FOLD, "epochs": EPOCHS, "batch": BATCH, "weight_decay": WD,
                 "lr_per_category": LR_PER_CAT, "seed": SEED, "n_runs": 4},
        "categories": results,
        "verdict": "459-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps({k: {"fold2": [v["fold2"]["x_mae"], v["fold2"]["dose_exact"], v["fold2"]["near_target_exact"]],
                                       "fold0": [v["fold0_m451_ref"]["x_mae"], v["fold0_m451_ref"]["dose_exact"],
                                                 v["fold0_m451_ref"]["near_target_exact"]] if v["fold0_m451_ref"] else None}
                                   for k, v in results.items()}, ensure_ascii=False), flush=True)
    print(f"[total_train] {total_train_s}s ({round(total_train_s/60.0,2)} min) elapsed {round(time.time()-t_all,1)}s", flush=True)
    print("[verdict]", res["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
