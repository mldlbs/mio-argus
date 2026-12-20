"""M405: Scribus single-head pixel policy v1 offline training on M404 v1 dataset (expanded near-target pairs).

Prereg: results/paper/M405_PREREG.md
Data: artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json (30 tasks/46 steps/46 392x248 PNGs).
Holdout task%5==0 (6 tasks); train other 24 tasks; targets orig + x_before+-{6,12,18,24,30} + near {-6,-4,-2,0,2,4,6}
within [12,236]; dose=clamp(round(target-x),-15,15) at 1.0 pt/key.
Model PixelPolicyInkscapeXOnly 127,009 params loss 1000*MSE(x/400); seed0 lr3e-4 cosine 400 epochs batch32 clip5 GPU.
0 collection; 1 training run (actual GPU seconds recorded).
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
from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly, load_img  # noqa: E402

MAN = ROOT / "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json"
OUT = ROOT / "results/computer_use/m405_scribus_policy_v1.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint3_scribus_v1/policy_scribus_v1_m405.pt"
EPOCHS = 400
SEED = 0
BATCH = 32
LR = 3e-4
X_NORM = 400.0
STEP = 1.0
TOL = 1.0
MAX_KEYS = 15
X_MIN, X_MAX = 12.0, 236.0
OLD_OFFSETS = (-30.0, -24.0, -18.0, -12.0, -6.0, 6.0, 12.0, 18.0, 24.0, 30.0)
NEAR_OFFSETS = (-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0)


def dose_for(target_x, x_cur):
    d = int(round(target_x - x_cur))
    return int(max(-MAX_KEYS, min(MAX_KEYS, d)))


def pair_targets(x_before, orig_target):
    ts = []
    for off in (None,) + OLD_OFFSETS + NEAR_OFFSETS:
        t = float(orig_target) if off is None else x_before + off
        if not (X_MIN <= t <= X_MAX):
            continue
        ts.append(t)
    uniq = []
    for t in ts:
        if all(abs(t - u) > 1e-6 for u in uniq):
            uniq.append(t)
    pairs = []
    for t in uniq:
        pairs.append({"target_x": t, "delta_units": round(t - x_before, 4),
                      "dose": dose_for(t, x_before),
                      "is_near": abs(t - x_before) <= 6.0 + 1e-9,
                      "is_orig": abs(t - float(orig_target)) <= 1e-6})
    return pairs


def build_samples(man):
    train, val = [], []
    for t in man["tasks"]:
        valid = bool(t.get("reset_ok") and t.get("selection", {}).get("selected")
                     and t.get("success") and t.get("error") is None)
        if not valid:
            continue
        tid = int(t["task"])
        tx = float(t["target_x"])
        for st in t.get("steps", []):
            xb = float(st["x_before"])
            for pr in pair_targets(xb, tx):
                rec = {"task": tid, "step": int(st["step"]), "png": st["png"], "x_before": xb,
                       "target_x": float(pr["target_x"]), "delta": float(pr["delta_units"]),
                       "dose": int(pr["dose"]), "is_near": bool(pr["is_near"]), "is_orig": bool(pr["is_orig"])}
                (val if tid % 5 == 0 else train).append(rec)
    return train, val


def metrics_simple(rows):
    pred = np.array([r["pred_dose"] for r in rows])
    true = np.array([r["dose"] for r in rows])
    xerr = np.array([r["x_err"] for r in rows])
    near = np.array([r["is_near"] for r in rows])
    zt, zp = true == 0, pred == 0
    return {"n": len(rows), "x_mae_pt": round(float(xerr.mean()), 3),
            "dose_exact": round(float((pred == true).mean()), 3),
            "dose_hit1": round(float((np.abs(pred - true) <= 1).mean()), 3),
            "near_target_exact": round(float((pred[near] == true[near]).mean()), 3) if near.any() else None,
            "zero_true": int(zt.sum()), "zero_pred": int(zp.sum()),
            "no_op_precision": round(float((zp & zt).sum() / zp.sum()), 3) if zp.any() else None}


def metrics(rows):
    n = len(rows)
    x_err = np.array([r["x_err"] for r in rows])
    pred_d = np.array([r["pred_dose"] for r in rows])
    true_d = np.array([r["dose"] for r in rows])
    near_mask = np.array([r["is_near"] for r in rows])
    orig_mask = np.array([r["is_orig"] for r in rows])
    zero_true = true_d == 0
    zero_pred = pred_d == 0
    pred_zero_n = int(zero_pred.sum())
    true_zero_n = int(zero_true.sum())
    noop_prec = round(float((zero_pred & zero_true).sum() / pred_zero_n), 4) if pred_zero_n else None
    noop_rec = round(float((zero_pred & zero_true).sum() / true_zero_n), 4) if true_zero_n else None
    near_exact = round(float((pred_d[near_mask] == true_d[near_mask]).mean()), 4) if near_mask.any() else None
    out = {"n_pairs": n, "x_mae_pt": round(float(x_err.mean()), 4),
           "dose_exact": round(float((pred_d == true_d).mean()), 4),
           "dose_hit1": round(float((np.abs(pred_d - true_d) <= 1).mean()), 4),
           "near_target_n": int(near_mask.sum()), "near_target_exact": near_exact,
           "zero_true_n": true_zero_n, "zero_pred_n": pred_zero_n,
           "no_op_precision": noop_prec, "no_op_recall": noop_rec}
    shots = {}
    for r in rows:
        key = f"t{r['task']:02d}_s{r['step']:02d}"
        shots.setdefault(key, []).append(r)
    out["per_screenshot"] = {}
    for k, v in sorted(shots.items()):
        sub = metrics_simple(v)
        sub["near_target_exact"] = round(float(np.mean([r["pred_dose"] == r["dose"] for r in v if r["is_near"]])), 3) if any(r["is_near"] for r in v) else None
        out["per_screenshot"][k] = sub
    tasks = {}
    for r in rows:
        tasks.setdefault(str(r["task"]), []).append(r)
    out["per_task"] = {k: metrics_simple(v) for k, v in sorted(tasks.items())}
    bins = {}
    for r in rows:
        ad = abs(r["delta"])
        b = "0" if ad == 0 else ("1-4" if ad <= 4 else ("5-8" if ad <= 8 else ("9-16" if ad <= 16 else "17-30")))
        bins.setdefault(b, []).append(r)
    out["distance_bins"] = {b: metrics_simple(v) for b, v in sorted(bins.items())}
    if orig_mask.any():
        out["orig_only"] = metrics_simple([r for r in rows if r["is_orig"]])
    return out


def main():
    t0 = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if not MAN.exists():
        raise SystemExit(f"missing M404 manifest: {MAN}")
    man = json.loads(MAN.read_text(encoding="utf-8"))
    if man.get("summary", {}).get("verdict") not in ("collected-ok", "partial"):
        raise SystemExit(f"M404 verdict unusable: {man.get('summary', {}).get('verdict')}")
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
    ttf = torch.tensor([[s["target_x"] / X_NORM] for s in train_samples], dtype=torch.float32)
    tyx = torch.tensor([s["x_before"] / X_NORM for s in train_samples], dtype=torch.float32)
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
            tf = torch.tensor([[s["target_x"] / X_NORM]], dtype=torch.float32, device=dev)
            px = model(x, tf)
            pred_x = float(px.item()) * X_NORM
            pred_d = dose_for(s["target_x"], pred_x)
            rows.append({**s, "pred_x": round(pred_x, 4), "pred_dose": pred_d,
                         "x_err": abs(pred_x - s["x_before"])})
    m = metrics(rows)
    x_mae = m["x_mae_pt"]
    if x_mae <= 1.0 and m["dose_exact"] >= 0.80:
        verdict = "learnable"
    elif x_mae <= 2.0 or m["dose_hit1"] >= 0.70:
        verdict = "partial"
    else:
        verdict = "fail_no_signal"
    res = {
        "status": "ok",
        "meta": {"note": "M405 Scribus single-head pixel policy v1 offline training on M404 v1 dataset "
                         "(30 tasks/46 steps/46 392x248 PNGs); expanded orig+old+near target pairs; fixed "
                         "holdout task%5==0; 0 collection; 1 training run counted actual GPU min",
                 "seconds": round(time.time() - t0, 1), "train_seconds": train_s, "device": str(dev),
                 "params": n_params, "epochs": EPOCHS, "lr": LR, "batch": BATCH, "seed": SEED,
                 "x_norm": X_NORM, "step_pt": STEP, "tol_pt": TOL, "max_keys": MAX_KEYS,
                 "train_pairs": len(train_samples), "val_pairs": len(val_samples)},
        "heldout_metrics": m,
        "checks": {"heldout_x_mae_pt": x_mae, "dose_exact": m["dose_exact"], "dose_hit1": m["dose_hit1"],
                   "near_target_exact": m["near_target_exact"], "no_op_precision": m["no_op_precision"],
                   "no_op_recall": m["no_op_recall"]},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    torch.save({"state_dict": model.state_dict(), "img_wh": [392, 248], "step_per_key": STEP,
                "tol": TOL, "params": n_params, "x_norm": X_NORM, "max_keys": MAX_KEYS,
                "version": "scribus_m405_single_v1"}, CKPT)
    print(f"[params] {n_params} train_s={train_s}", flush=True)
    print(f"[heldout] x_mae_pt={x_mae} dose_exact={m['dose_exact']} hit1={m['dose_hit1']} "
          f"near_exact={m['near_target_exact']} noop_prec={m['no_op_precision']} noop_rec={m['no_op_recall']} "
          f"zero_true/pred={m['zero_true_n']}/{m['zero_pred_n']}", flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
