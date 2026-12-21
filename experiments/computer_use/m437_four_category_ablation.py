"""M437: batch training ablation sprint -- single-head vs dual-head across 4 non-map categories (8 runs).

Prereg: results/paper/M437_PREREG.md
For each category (Inkscape v5, Scribus v1, Blender v1, GIMP v1): fixed holdout task%5==0, train 24 tasks with
expanded target pairs; train PixelPolicyInkscapeXOnly (127,009 params, 1000*MSE) and PixelPolicyInkscapeV2
(129,024 params, 1000*MSE+CE) seed0 lr3e-4 cosine 400 epochs batch32 clip5 GPU; evaluate heldout x MAE native
units, dose exact/hit+-1, near_target_exact, no_op precision/recall. 0 collection, 8 training runs.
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
from m376_train_inkscape_pixel_policy_v2 import PixelPolicyInkscapeV2, load_img, DOSE_OFFSET  # noqa: E402

OUT = ROOT / "results/computer_use/m437_four_category_ablation.json"
CKPT_DIR = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation"
EPOCHS = 400
SEED = 0
BATCH = 32
LR = 3e-4

CATS = [
    {"name": "inkscape_v7",
     "manifest": "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json",
     "x_norm": 400.0, "step": 2.0, "max_keys": 15, "x_min": 6.0, "x_max": 214.0,
     "old": [-48.0, -32.0, -24.0, -16.0, -8.0, 8.0, 16.0, 24.0, 32.0, 48.0],
     "near": [-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0], "near_thresh": 6.0, "unit": "svg_units"},
    {"name": "scribus_v1",
     "manifest": "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json",
     "x_norm": 400.0, "step": 1.0, "max_keys": 15, "x_min": 12.0, "x_max": 216.0,
     "old": [-30.0, -24.0, -18.0, -12.0, -6.0, 6.0, 12.0, 18.0, 24.0, 30.0],
     "near": [-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0], "near_thresh": 6.0, "unit": "pt"},
    {"name": "blender_v1",
     "manifest": "artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json",
     "x_norm": 20.0, "step": 1.0, "max_keys": 8, "x_min": -8.0, "x_max": 8.0,
     "old": [-8.0, -6.0, -4.0, -3.0, 3.0, 4.0, 6.0, 8.0],
     "near": [-2.0, -1.0, 0.0, 1.0, 2.0], "near_thresh": 2.0, "unit": "units"},
    {"name": "gimp_v1",
     "manifest": "artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json",
     "x_norm": 400.0, "step": 1.0, "max_keys": 15, "x_min": 12.0, "x_max": 216.0,
     "old": [-30.0, -24.0, -18.0, -12.0, -6.0, 6.0, 12.0, 18.0, 24.0, 30.0],
     "near": [-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0], "near_thresh": 6.0, "unit": "px"},
]


def dose_for(cat, target_x, x_cur):
    d = int(round((target_x - x_cur) / cat["step"]))
    return int(max(-cat["max_keys"], min(cat["max_keys"], d)))


def pair_targets(cat, x_before, orig_target):
    ts = []
    for off in [None] + cat["old"] + cat["near"]:
        t = float(orig_target) if off is None else x_before + off
        if not (cat["x_min"] <= t <= cat["x_max"]):
            continue
        ts.append(t)
    uniq = []
    for t in ts:
        if all(abs(t - u) > 1e-6 for u in uniq):
            uniq.append(t)
    pairs = []
    for t in uniq:
        pairs.append({"target_x": t, "delta": round(t - x_before, 4),
                      "dose": dose_for(cat, t, x_before),
                      "is_near": abs(t - x_before) <= cat["near_thresh"] + 1e-9})
    return pairs


def build_samples(cat, man):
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
            for pr in pair_targets(cat, xb, tx):
                rec = {"task": tid, "step": int(st["step"]), "png": st["png"], "x_before": xb,
                       "target_x": float(pr["target_x"]), "delta": float(pr["delta"]),
                       "dose": int(pr["dose"]), "is_near": bool(pr["is_near"])}
                (val if tid % 5 == 0 else train).append(rec)
    return train, val


def train_model(kind, cat, train_samples, dev):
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
    tyd = torch.tensor([s["dose"] + DOSE_OFFSET for s in train_samples], dtype=torch.long)
    model = (PixelPolicyInkscapeV2() if kind == "dual" else PixelPolicyInkscapeXOnly()).to(dev)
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
            if kind == "dual":
                px, pd = model(tx[idx], ttf[idx])
                loss = 1000.0 * F.mse_loss(px, tyx[idx]) + F.cross_entropy(pd, tyd[idx])
            else:
                px = model(tx[idx], ttf[idx])
                loss = 1000.0 * F.mse_loss(px, tyx[idx])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            tot += float(loss.item()) * len(idx)
        sched.step()
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 100 == 0:
            print(f"[{cat['name']}/{kind} epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
    return model, n_params, round(time.time() - t_train, 2)


def predict(kind, cat, model, val_samples, dev):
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
            if kind == "dual":
                px, pd = model(x, tf)
                cls_d = int(pd.argmax(dim=1).item()) - DOSE_OFFSET
            else:
                px = model(x, tf)
                cls_d = None
            pred_x = float(px.item()) * xn
            pred_d = dose_for(cat, s["target_x"], pred_x)
            rows.append({**s, "pred_x": round(pred_x, 4), "pred_dose": pred_d,
                         "pred_dose_cls": cls_d, "x_err": abs(pred_x - s["x_before"])})
    return rows


def metrics(rows):
    pred = np.array([r["pred_dose"] for r in rows])
    true = np.array([r["dose"] for r in rows])
    xerr = np.array([r["x_err"] for r in rows])
    near = np.array([r["is_near"] for r in rows])
    zt, zp = true == 0, pred == 0
    return {"n_pairs": len(rows),
            "x_mae": round(float(xerr.mean()), 4),
            "dose_exact": round(float((pred == true).mean()), 4),
            "dose_hit1": round(float((np.abs(pred - true) <= 1).mean()), 4),
            "near_target_n": int(near.sum()),
            "near_target_exact": round(float((pred[near] == true[near]).mean()), 4) if near.any() else None,
            "zero_true": int(zt.sum()), "zero_pred": int(zp.sum()),
            "no_op_precision": round(float((zp & zt).sum() / zp.sum()), 4) if zp.any() else None,
            "no_op_recall": round(float((zp & zt).sum() / zt.sum()), 4) if zt.any() else None}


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
        train_samples, val_samples = build_samples(cat, man)
        print(f"[data][{cat['name']}] train_pairs={len(train_samples)} val_pairs={len(val_samples)}", flush=True)
        cat_res = {"manifest": cat["manifest"], "unit": cat["unit"], "x_norm": cat["x_norm"],
                   "train_pairs": len(train_samples), "val_pairs": len(val_samples)}
        for kind in ("single", "dual"):
            model, n_params, train_s = train_model(kind, cat, train_samples, dev)
            rows = predict(kind, cat, model, val_samples, dev)
            m = metrics(rows)
            m.update({"params": n_params, "train_seconds": train_s})
            cat_res[kind] = m
            ck = CKPT_DIR / f"{cat['name']}_{kind}_m437.pt"
            torch.save({"state_dict": model.state_dict(), "img_wh": [392, 248], "x_norm": cat["x_norm"],
                        "step": cat["step"], "max_keys": cat["max_keys"], "params": n_params,
                        "version": f"m437_{cat['name']}_{kind}"}, ck)
            print(f"[{cat['name']}/{kind}] params={n_params} train_s={train_s} x_mae={m['x_mae']} "
                  f"exact={m['dose_exact']} hit1={m['dose_hit1']} near={m['near_target_exact']} "
                  f"noop={m['no_op_precision']}/{m['no_op_recall']}", flush=True)
        single = cat_res["single"]
        dual = cat_res["dual"]
        prefer = "single" if (single["x_mae"] <= dual["x_mae"]
                              and (single["near_target_exact"] or 0) >= (dual["near_target_exact"] or 0)) else "dual"
        cat_res["preferred"] = prefer
        cat_res["delta_x_mae_single_minus_dual"] = round(single["x_mae"] - dual["x_mae"], 4)
        cat_res["delta_dose_exact_single_minus_dual"] = round(single["dose_exact"] - dual["dose_exact"], 4)
        results[cat["name"]] = cat_res
    total_train_s = round(sum(results[c["name"]][k]["train_seconds"] for c in CATS for k in ("single", "dual")), 2)
    res = {
        "status": "ok",
        "meta": {"note": "M437 batch training ablation: single-head (127,009 params, 1000*MSE) vs dual-head "
                         "(129,024 params, 1000*MSE+CE) across 4 non-map categories on fixed task%5==0 holdouts; "
                         "8 training runs seed0 lr3e-4 cosine 400 epochs batch32 clip5 GPU; 0 collection",
                 "seconds": round(time.time() - t_all, 1), "total_train_seconds": total_train_s,
                 "total_train_minutes": round(total_train_s / 60.0, 2), "device": str(dev),
                 "epochs": EPOCHS, "lr": LR, "batch": BATCH, "seed": SEED, "n_runs": 8},
        "categories": results,
        "verdict": "437-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps({k: {"preferred": v["preferred"],
                                       "single": [v["single"]["x_mae"], v["single"]["dose_exact"], v["single"]["near_target_exact"]],
                                       "dual": [v["dual"]["x_mae"], v["dual"]["dose_exact"], v["dual"]["near_target_exact"]]}
                                   for k, v in results.items()}, ensure_ascii=False), flush=True)
    print(f"[total_train] {total_train_s}s ({round(total_train_s/60.0,2)} min) elapsed {round(time.time()-t_all,1)}s", flush=True)
    print("[verdict]", res["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
