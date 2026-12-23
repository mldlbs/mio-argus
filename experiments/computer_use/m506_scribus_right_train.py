"""M506: train combined-data Scribus 127,009-param policy (original 30 tasks + right-region 15 tasks) with M451 best recipe.
Prereg: results/paper/M506_PREREG.md. 0 collection, 1 training run.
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

OUT = ROOT / "results/computer_use/m506_scribus_right_train.json"
OLD_CKPT = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation/scribus_v1_dense_wd01_bestlr_bs64_m451.pt"
NEW_CKPT = ROOT / "artifacts/computer_use/m5v/sprint4_scribus_right_v1/policy_scribus_right_v1_m506.pt"
ORIG_MAN = ROOT / "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json"
RIGHT_MAN = ROOT / "artifacts/computer_use/m5v/sprint4_scribus_right_v1/manifest.json"
EPOCHS = 400
BATCH = 64
LR = 3e-4
WD = 0.1
SEED = 0
X_MIN, X_MAX = 12.0, 236.0


def make_cat():
    c = dict([x for x in CATS if x["name"] == "scribus_v1"][0])
    c["x_min"] = X_MIN
    c["x_max"] = X_MAX
    return c


def build(cat, orig_man, right_man):
    train, val = [], []

    def add_manifest(man, png_prefix, right=False):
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
                mode = "dense" if right else ("expanded" if tid % 5 == 0 else "dense")
                for pr in pairs_for_mode(cat, xb, tx, mode):
                    rec = {"manifest": "right" if right else "orig",
                           "task": tid, "step": int(st["step"]), "png": st["png"],
                           "x_before": xb, "target_x": float(pr["target_x"]),
                           "delta": float(pr["delta"]), "dose": int(pr["dose"]),
                           "is_near": bool(pr["is_near"])}
                    if (not right) and tid % 5 == 0:
                        val.append(rec)
                    else:
                        train.append(rec)

    add_manifest(orig_man, "", right=False)
    add_manifest(right_man, "", right=True)
    return train, val


def train_model(cat, train_samples, dev):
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
    opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WD)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS, eta_min=1e-5)
    tx, ttf, tyx = tx.to(dev), ttf.to(dev), tyx.to(dev)
    t_train = time.time()
    last_loss = None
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
        last_loss = round(tot / tx.shape[0], 5)
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 100 == 0:
            print(f"[epoch {ep+1}/{EPOCHS}] loss={last_loss:.5f}", flush=True)
    return model, n_params, round(time.time() - t_train, 2), last_loss


def encode_img(p):
    return load_img(ROOT / p)


def eval_orig_targets(cat, model, man, dev, right=False):
    imgs = {}
    rows = []
    model.eval()
    with torch.no_grad():
        for t in man["tasks"]:
            valid = bool(t.get("valid") is True or (
                t.get("reset_ok") and t.get("selection", {}).get("selected")
                and (t.get("success") is True or t.get("reached") is True) and t.get("error") is None))
            if not valid:
                continue
            tx = float(t["target_x"])
            for st in t.get("steps", []):
                if not st.get("png"):
                    continue
                xb = float(st["x_before"])
                if st["png"] not in imgs:
                    imgs[st["png"]] = encode_img(st["png"])
                x = imgs[st["png"]].unsqueeze(0).to(dev)
                tf = torch.tensor([[tx / cat["x_norm"]]], dtype=torch.float32, device=dev)
                px = float(model(x, tf).item()) * cat["x_norm"]
                pd = dose_for(cat, tx, px)
                td = dose_for(cat, tx, xb)
                rows.append({"manifest": "right" if right else "orig", "task": int(t["task"]),
                             "step": int(st["step"]), "x_before": xb, "target_x": tx,
                             "pred_x": round(px, 3), "pred_dose": pd, "true_dose": td,
                             "x_bias": round(px - xb, 3), "near_right": bool(xb >= 190.0),
                             "gt203": bool(xb > 203.0)})
    return rows


def summarize(rows):
    if not rows:
        return {"n": 0}
    n = len(rows)
    return {"n": n,
            "x_bias_mean": round(sum(r["x_bias"] for r in rows) / n, 3),
            "x_mae": round(sum(abs(r["x_bias"]) for r in rows) / n, 3),
            "dose_exact": round(sum(1 for r in rows if r["pred_dose"] == r["true_dose"]) / n, 4),
            "dose_hit1": round(sum(1 for r in rows if abs(r["pred_dose"] - r["true_dose"]) <= 1) / n, 4),
            "mae_keys": round(sum(abs(r["pred_dose"] - r["true_dose"]) for r in rows) / n, 3)}


def eval_pred_samples(cat, model, samples, dev):
    imgs = {}
    model.eval()
    rows = []
    with torch.no_grad():
        for s in samples:
            if s["png"] not in imgs:
                imgs[s["png"]] = encode_img(s["png"])
            x = imgs[s["png"]].unsqueeze(0).to(dev)
            tf = torch.tensor([[s["target_x"] / cat["x_norm"]]], dtype=torch.float32, device=dev)
            px = float(model(x, tf).item()) * cat["x_norm"]
            pd = dose_for(cat, s["target_x"], px)
            rows.append({**s, "pred_x": round(px, 4), "pred_dose": pd,
                         "x_err": abs(px - s["x_before"])})
    return rows


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    cat = make_cat()
    orig_man = json.loads(ORIG_MAN.read_text(encoding="utf-8"))
    right_man = json.loads(RIGHT_MAN.read_text(encoding="utf-8"))
    train_samples, val_samples = build(cat, orig_man, right_man)
    n_train_orig = sum(1 for s in train_samples if s["manifest"] == "orig")
    n_train_right = sum(1 for s in train_samples if s["manifest"] == "right")
    print(f"[data] train_pairs={len(train_samples)} (orig={n_train_orig} right={n_train_right}) "
          f"val_pairs={len(val_samples)}", flush=True)
    model, n_params, train_s, last_loss = train_model(cat, train_samples, dev)

    # offline eval: original holdout expanded pairs + orig-target all steps (orig & right)
    val_rows = eval_pred_samples(cat, model, val_samples, dev)
    val_m = metrics(val_rows)
    orig_steps = eval_orig_targets(cat, model, orig_man, dev, right=False)
    right_steps = eval_orig_targets(cat, model, right_man, dev, right=True)
    right_gt203 = [r for r in right_steps if r["gt203"]]

    # old checkpoint comparison on right orig-target steps
    ck_old = torch.load(OLD_CKPT, map_location="cpu", weights_only=False)
    old_model = PixelPolicyInkscapeXOnly()
    old_model.load_state_dict(ck_old["state_dict"])
    old_model.eval()
    old_model = old_model.to(dev)
    old_right_steps = eval_orig_targets(cat, old_model, right_man, dev, right=True)
    old_right_gt203 = [r for r in old_right_steps if r["gt203"]]

    NEW_CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "img_wh": [392, 248], "x_norm": cat["x_norm"],
                "step": cat["step"], "max_keys": cat["max_keys"], "params": n_params,
                "batch": BATCH, "lr": LR, "weight_decay": WD, "epochs": EPOCHS,
                "mode": "dense", "version": "m506_scribus_combined_orig_plus_right_v1"}, NEW_CKPT)
    res = {
        "status": "ok",
        "meta": {"note": "M506 combined-data Scribus policy training: orig sprint3_scribus_v1 (30 tasks, task%5==0 "
                         "holdout val) + right sprint4_scribus_right_v1 (15 tasks all train); dense pairs; AdamW "
                         "wd0.1 lr3e-4 bs64 400 epochs seed0; target bounds [12,236]; 0 collect, 1 train run",
                 "seconds": round(time.time() - t_all, 1), "train_seconds": train_s,
                 "train_minutes": round(train_s / 60.0, 2), "device": str(dev),
                 "epochs": EPOCHS, "batch": BATCH, "lr": LR, "weight_decay": WD, "seed": SEED,
                 "params": n_params, "final_loss": last_loss,
                 "n_train_pairs": len(train_samples), "n_train_orig": n_train_orig,
                 "n_train_right": n_train_right, "n_val_pairs": len(val_samples),
                 "checkpoint": str(NEW_CKPT.relative_to(ROOT)).replace("\\", "/")},
        "summary": {
            "orig_holdout_expanded_pairs": val_m,
            "orig_steps_orig_target_new_model": summarize(orig_steps),
            "right_steps_orig_target_new_model": summarize(right_steps),
            "right_gt203_new_model": summarize(right_gt203),
            "right_steps_orig_target_old_model": summarize(old_right_steps),
            "right_gt203_old_model": summarize(old_right_gt203),
        },
        "rows": {"val": val_rows, "orig_steps_new": orig_steps, "right_steps_new": right_steps,
                 "right_steps_old": old_right_steps},
        "verdict": "506-train-ok" if NEW_CKPT.exists() and len(right_gt203) > 0 else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "train_s", train_s, "elapsed", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
