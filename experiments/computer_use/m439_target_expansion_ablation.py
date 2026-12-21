"""M439: four-category target-expansion ablation -- expanded (orig+old+near) vs orig-only training (8 runs).

Prereg: results/paper/M439_PREREG.md
Same manifests/fixed task%5==0 holdouts as M437/M438; single-head PixelPolicyInkscapeXOnly 127,009 params
loss 1000*MSE(x/x_norm) seed0 lr3e-4 cosine 400 epochs batch32 clip5 GPU. Train pairs: expanded = orig+old+near
(same as M437); origonly = only task original target per step. Holdout evaluation always uses expanded pairs for
both recipes. 0 collection, 8 training runs.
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
from m437_four_category_ablation import CATS, pair_targets, dose_for, metrics  # noqa: E402

OUT = ROOT / "results/computer_use/m439_target_expansion_ablation.json"
CKPT_DIR = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation"
EPOCHS = 400
BATCH = 32
LR = 3e-4
SEED = 0
MODES = ["expanded", "origonly"]


def build_samples_mode(cat, man, train_mode):
    train, val = [], []
    for t in man["tasks"]:
        valid = bool(t.get("valid") is True or (
            t.get("reset_ok") and t.get("selection", {}).get("selected")
            and (t.get("success") is True or t.get("reached") is True) and t.get("error") is None))
        if not valid:
            continue
        tid = int(t["task"])
        tx = float(t["target_x"])
        for st in t.get("steps", []):
            if not st.get("png"):
                continue
            xb = float(st["x_before"])
            pairs = pair_targets(cat, xb, tx)
            for pr in pairs:
                rec = {"task": tid, "step": int(st["step"]), "png": st["png"], "x_before": xb,
                       "target_x": float(pr["target_x"]), "delta": float(pr["delta"]),
                       "dose": int(pr["dose"]), "is_near": bool(pr["is_near"])}
                if tid % 5 == 0:
                    val.append(rec)
                elif train_mode == "expanded":
                    train.append(rec)
                else:
                    if abs(float(pr["target_x"]) - tx) <= 1e-6:
                        train.append(rec)
    return train, val


def train_single(cat, train_samples, dev):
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
            print(f"[{cat['name']}/{train_mode_tag(cat)} epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
    return model, n_params, round(time.time() - t_train, 2)


def train_mode_tag(cat):
    return cat.get("_mode", "?")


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
        cat_res = {"manifest": cat["manifest"], "unit": cat["unit"], "x_norm": cat["x_norm"], "modes": {}}
        for mode in MODES:
            train_samples, val_samples = build_samples_mode(cat, man, mode)
            cat["_mode"] = mode
            model, n_params, train_s = train_single(cat, train_samples, dev)
            rows = predict_single(cat, model, val_samples, dev)
            m = metrics(rows)
            m.update({"params": n_params, "train_seconds": train_s,
                      "train_pairs": len(train_samples), "val_pairs": len(val_samples)})
            cat_res["modes"][mode] = m
            ck = CKPT_DIR / f"{cat['name']}_{mode}_m439.pt"
            torch.save({"state_dict": model.state_dict(), "img_wh": [392, 248], "x_norm": cat["x_norm"],
                        "step": cat["step"], "max_keys": cat["max_keys"], "params": n_params, "mode": mode,
                        "version": f"m439_{cat['name']}_{mode}"}, ck)
            print(f"[{cat['name']}/{mode}] train_pairs={len(train_samples)} val_pairs={len(val_samples)} "
                  f"params={n_params} train_s={train_s} x_mae={m['x_mae']} exact={m['dose_exact']} "
                  f"hit1={m['dose_hit1']} near={m['near_target_exact']} "
                  f"noop={m['no_op_precision']}/{m['no_op_recall']}", flush=True)
        exp = cat_res["modes"]["expanded"]
        ori = cat_res["modes"]["origonly"]
        cat_res["delta_expanded_minus_origonly"] = {
            "x_mae": round(exp["x_mae"] - ori["x_mae"], 4),
            "dose_exact": round(exp["dose_exact"] - ori["dose_exact"], 4),
            "dose_hit1": round(exp["dose_hit1"] - ori["dose_hit1"], 4),
            "near_target_exact": round((exp["near_target_exact"] or 0) - (ori["near_target_exact"] or 0), 4),
            "no_op_precision": round((exp["no_op_precision"] or 0) - (ori["no_op_precision"] or 0), 4),
            "no_op_recall": round((exp["no_op_recall"] or 0) - (ori["no_op_recall"] or 0), 4),
        }
        cat_res["expanded_better"] = bool(exp["x_mae"] <= ori["x_mae"]
                                          and (exp["near_target_exact"] or 0) >= (ori["near_target_exact"] or 0))
        results[cat["name"]] = cat_res
    total_train_s = round(sum(results[c["name"]]["modes"][m]["train_seconds"]
                              for c in CATS for m in MODES), 2)
    res = {
        "status": "ok",
        "meta": {"note": "M439 four-category target-expansion ablation: expanded (orig+old+near) vs origonly "
                         "(task original target only) training, single-head PixelPolicyInkscapeXOnly 127,009 "
                         "params loss 1000*MSE(x/x_norm) seed0 lr3e-4 cosine 400 epochs batch32 clip5 GPU; holdout "
                         "always expanded pairs; 0 collection, 8 training runs",
                 "seconds": round(time.time() - t_all, 1), "total_train_seconds": total_train_s,
                 "total_train_minutes": round(total_train_s / 60.0, 2), "device": str(dev),
                 "epochs": EPOCHS, "lr": LR, "batch": BATCH, "seed": SEED, "modes": MODES, "n_runs": 8},
        "categories": results,
        "verdict": "439-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps({k: {"expanded_better": v["expanded_better"],
                                       "expanded": [v["modes"]["expanded"]["x_mae"],
                                                    v["modes"]["expanded"]["dose_exact"],
                                                    v["modes"]["expanded"]["near_target_exact"]],
                                       "origonly": [v["modes"]["origonly"]["x_mae"],
                                                    v["modes"]["origonly"]["dose_exact"],
                                                    v["modes"]["origonly"]["near_target_exact"]]}
                                   for k, v in results.items()}, ensure_ascii=False), flush=True)
    print(f"[total_train] {total_train_s}s ({round(total_train_s/60.0,2)} min) elapsed {round(time.time()-t_all,1)}s", flush=True)
    print("[verdict]", res["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
