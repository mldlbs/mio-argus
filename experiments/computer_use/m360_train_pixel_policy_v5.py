"""M360: pixel policy v5 offline training on canonical + real multi-extent centers (E1-E3 + E5-E11).

Prereg: results/paper/M360_PREREG.md
Train: canonical 24 tasks/42 steps + E1-E3 15 imgs x5 targets=75 + E5-E11 35 imgs x5=175 -> 292 samples.
Hold out entire extents E4 and E12 (5 imgs x5 targets=25 each). No synthetic augmentation.
0 collection; training counted 1.0 min.
"""
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
MAN_CANON = ROOT / "artifacts/computer_use/m5v/sprint1/manifest.json"
MAN_MULTI = ROOT / "artifacts/computer_use/m5v/sprint_multi_extent/manifest.json"
MAN_MULTI2 = ROOT / "artifacts/computer_use/m5v/sprint_multi_extent2/manifest.json"
OUT = ROOT / "results/computer_use/m360_pixel_policy_v5.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint1/policy_v5.pt"
BASE_SCALE = 318059.1985124024
ZOOM_PER_SCROLL = 1.00833
IMG_W, IMG_H = 196, 124
EPOCHS = 120
SEED = 0
BATCH = 32
HELDOUT_E4 = "E4_shift_lat_wide1.20"
HELDOUT_E12 = "E12_116.8_39.0_b1.35"
TARGET_FACTORS = [0.78, 0.82, 0.88, 0.92, 0.97]


class PixelPolicyV4(nn.Module):
    def __init__(self):
        super().__init__()
        self.cnn = nn.Sequential(
            nn.Conv2d(3, 16, 5, 2, 2), nn.ReLU(),
            nn.Conv2d(16, 32, 3, 2, 1), nn.ReLU(),
            nn.Conv2d(32, 64, 3, 2, 1), nn.ReLU(),
            nn.Conv2d(64, 64, 3, 2, 1), nn.ReLU(),
            nn.AdaptiveAvgPool2d((4, 4)),
        )
        self.fc = nn.Sequential(nn.Flatten(), nn.Linear(64 * 4 * 4 + 1, 64), nn.ReLU())
        self.log_head = nn.Linear(64, 1)
        self.dose_head = nn.Linear(64, 15)

    def forward(self, img, tf):
        h = self.cnn(img).flatten(1)
        h = torch.cat([h, tf], dim=1)
        h = self.fc(h)
        return self.log_head(h).squeeze(-1), self.dose_head(h)


def load_img(path):
    im = Image.open(path).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1)


def dose_from_log(log_scale, factor):
    target_log = math.log(factor)
    d = (log_scale - target_log) / math.log(ZOOM_PER_SCROLL)
    return int(min(15, max(1, round(d))))


def main():
    t0 = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    man_c = json.loads(MAN_CANON.read_text(encoding="utf-8"))
    base_scale = man_c.get("base_scale", BASE_SCALE)
    canon_samples = []
    for t in man_c["tasks"]:
        for st in t["steps"]:
            canon_samples.append({
                "task": t["task"], "task_idx": int(t["task"][1:]), "factor": float(t["factor"]),
                "png": st["png"], "dose": int(st["action_scroll_units"]),
                "log_scale": math.log(float(st["scale_before"]) / base_scale),
                "target_scale": float(st["target_scale"]),
            })
    canon_train = [s for s in canon_samples if s["task_idx"] % 5 != 0]
    canon_val = [s for s in canon_samples if s["task_idx"] % 5 == 0]

    man_m = json.loads(MAN_MULTI.read_text(encoding="utf-8"))
    man_m2 = json.loads(MAN_MULTI2.read_text(encoding="utf-8"))
    multi_all = man_m.get("tasks", []) + man_m2.get("tasks", [])
    multi_train = [r for r in multi_all if r.get("valid") and r.get("extent_id") not in (HELDOUT_E4, HELDOUT_E12)]
    multi_e4 = [r for r in multi_all if r.get("valid") and r.get("extent_id") == HELDOUT_E4]
    multi_e12 = [r for r in multi_all if r.get("valid") and r.get("extent_id") == HELDOUT_E12]
    print(f"[data] canon_train={len(canon_train)} canon_val={len(canon_val)} "
          f"multi_train_imgs={len(multi_train)} holdout_E4_imgs={len(multi_e4)} "
          f"holdout_E12_imgs={len(multi_e12)}", flush=True)

    # image cache
    imgs = {}
    def get_img(p):
        if p not in imgs:
            imgs[p] = load_img(ROOT / p)
        return imgs[p]

    # build training tensors
    tx, ttf, tylog, tydose = [], [], [], []
    for s in canon_train:
        tx.append(get_img(s["png"]))
        ttf.append([s["factor"]])
        tylog.append(s["log_scale"])
        tydose.append(s["dose"] - 1)
    for r in multi_train:
        img = get_img(r["png"])
        ls = float(r["log_scale"])
        for f in TARGET_FACTORS:
            tx.append(img)
            ttf.append([f])
            tylog.append(ls)
            tydose.append(dose_from_log(ls, f) - 1)
    tx = torch.stack(tx)
    ttf = torch.tensor(ttf, dtype=torch.float32)
    tylog = torch.tensor(tylog, dtype=torch.float32)
    tydose = torch.tensor(tydose, dtype=torch.long)
    print(f"[train_tensors] n={tx.shape[0]}", flush=True)

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = PixelPolicyV4().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    tx, ttf, tylog, tydose = tx.to(dev), ttf.to(dev), tylog.to(dev), tydose.to(dev)
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(tx.shape[0], device=dev)
        tot = 0.0
        for i in range(0, tx.shape[0], BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad()
            pl, pcls = model(tx[idx], ttf[idx])
            loss = F.mse_loss(pl, tylog[idx]) + F.cross_entropy(pcls, tydose[idx])
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 30 == 0:
            print(f"[epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
    train_s = round(time.time() - t_train, 2)
    model.eval()

    # canonical validation (same metrics as M349)
    with torch.no_grad():
        xv = torch.stack([get_img(s["png"]) for s in canon_val]).to(dev)
        tfv = torch.tensor([[s["factor"]] for s in canon_val], dtype=torch.float32, device=dev)
        plv, pcv = model(xv, tfv)
        plv_np, pcv_np = plv.cpu().numpy(), pcv.argmax(dim=1).cpu().numpy() + 1
    c_rows = []
    for k, s in enumerate(canon_val):
        pred_log = float(plv_np[k])
        target_log = math.log(s["target_scale"] / base_scale)
        dose_log = dose_from_log(pred_log, s["factor"])
        dose_cls = int(pcv_np[k])
        c_rows.append({"task": s["task"], "true_dose": s["dose"], "dose_log": dose_log, "dose_cls": dose_cls,
                       "log_abs_err": round(abs(pred_log - s["log_scale"]), 5),
                       "err_log": abs(dose_log - s["dose"]), "err_cls": abs(dose_cls - s["dose"])})
    canon_log_mae = round(float(np.mean([r["log_abs_err"] for r in c_rows])), 5)
    def mm(rows, key):
        e = np.array([r[key] for r in rows], dtype=float)
        return {"mae": round(float(e.mean()), 3), "hit_1": round(float((e <= 1).mean()), 4),
                "hit_2": round(float((e <= 2).mean()), 4)}
    canon_metrics = {"log_scale_mae": canon_log_mae,
                     "dose_loghead": mm(c_rows, "err_log"), "dose_clshead": mm(c_rows, "err_cls"),
                     "rows": c_rows}

    # held-out extents E4 and E12: each 5 imgs x5 target factors=25 combos
    def eval_holdout(rows):
        e_rows, log_errs = [], []
        with torch.no_grad():
            for img_row in rows:
                ls = float(img_row["log_scale"])
                x = get_img(img_row["png"]).unsqueeze(0).to(dev)
                for f in TARGET_FACTORS:
                    tf = torch.tensor([[f]], dtype=torch.float32, device=dev)
                    pl, pc = model(x, tf)
                    pred_log = float(pl.item())
                    dose_cls = int(pc.argmax(dim=1).item()) + 1
                    true_dose = dose_from_log(ls, f)
                    pred_dose_log = dose_from_log(pred_log, f)
                    log_errs.append(abs(pred_log - ls))
                    e_rows.append({"png": img_row["png"], "extent": img_row["extent_id"], "factor": f,
                                   "true_log_scale": round(ls, 5), "pred_log_scale": round(pred_log, 5),
                                   "log_abs_err": round(abs(pred_log - ls), 5),
                                   "oracle_dose": true_dose, "dose_loghead": pred_dose_log,
                                   "dose_clshead": dose_cls,
                                   "err_log": abs(pred_dose_log - true_dose),
                                   "err_cls": abs(dose_cls - true_dose)})
        return {"n_imgs": len(rows), "n_combos": len(e_rows),
                "log_scale_mae": round(float(np.mean(log_errs)), 5) if log_errs else None,
                "dose_loghead": mm(e_rows, "err_log") if e_rows else None,
                "dose_clshead": mm(e_rows, "err_cls") if e_rows else None,
                "rows": e_rows}

    e4_metrics = eval_holdout(multi_e4)
    e12_metrics = eval_holdout(multi_e12)
    e4_hit2_log = e4_metrics["dose_loghead"]["hit_2"] if e4_metrics["dose_loghead"] else 0.0
    e12_hit2_log = e12_metrics["dose_loghead"]["hit_2"] if e12_metrics["dose_loghead"] else 0.0
    e4_mae = e4_metrics["log_scale_mae"]
    e12_mae = e12_metrics["log_scale_mae"]
    if (canon_log_mae <= 0.10 and e4_mae is not None and e12_mae is not None and
            e4_mae <= 0.10 and e12_mae <= 0.10 and e4_hit2_log >= 0.70 and e12_hit2_log >= 0.70):
        verdict = "learnable"
    elif ((e4_mae is not None and e12_mae is not None and e4_mae <= 0.15 and e12_mae <= 0.15) or
          e4_hit2_log >= 0.40 or e12_hit2_log >= 0.40):
        verdict = "partial"
    else:
        verdict = "fail_no_signal"
    res = {
        "status": "ok",
        "meta": {"note": "M360 pixel policy v5 offline training on canonical 24 tasks/42 steps + real multi-extent "
                         "E1-E3 (75) + E5-E11 (175) = 292 samples; held-out entire extents E4 and E12 (5 imgs x5 "
                         "targets=25 each); no synthetic aug; 0 collection; training counted 1.0 min",
                 "seconds": round(time.time() - t0, 1), "train_seconds": train_s, "device": str(dev),
                 "params": n_params, "epochs": EPOCHS, "batch": BATCH, "img_wh": [IMG_W, IMG_H],
                 "heldout_extents": [HELDOUT_E4, HELDOUT_E12], "target_factors": TARGET_FACTORS,
                 "n_train_samples": int(tx.shape[0])},
        "dataset": {"canon_train_steps": len(canon_train), "canon_val_steps": len(canon_val),
                    "multi_train_imgs": len(multi_train), "holdout_E4_imgs": len(multi_e4),
                    "holdout_E12_imgs": len(multi_e12)},
        "canon_val_metrics": canon_metrics,
        "heldout_E4_metrics": e4_metrics,
        "heldout_E12_metrics": e12_metrics,
        "checks": {"canon_log_mae": canon_log_mae, "E4_log_mae": e4_mae, "E12_log_mae": e12_mae,
                   "E4_loghead_hit2": e4_hit2_log, "E12_loghead_hit2": e12_hit2_log,
                   "E4_clshead_hit2": e4_metrics["dose_clshead"]["hit_2"] if e4_metrics["dose_clshead"] else None,
                   "E12_clshead_hit2": e12_metrics["dose_clshead"]["hit_2"] if e12_metrics["dose_clshead"] else None},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "img_wh": [IMG_W, IMG_H], "base_scale": base_scale,
                "zoom_per_scroll": ZOOM_PER_SCROLL, "params": n_params, "version": "v5"}, CKPT)
    print(f"[params] {n_params} train_s={train_s} device={dev}", flush=True)
    print(f"[canon_val] log_mae={canon_log_mae} dose_log={canon_metrics['dose_loghead']} "
          f"cls={canon_metrics['dose_clshead']}", flush=True)
    print(f"[E4_holdout] log_mae={e4_mae} dose_log={e4_metrics['dose_loghead']} "
          f"cls={e4_metrics['dose_clshead']}", flush=True)
    print(f"[E12_holdout] log_mae={e12_mae} dose_log={e12_metrics['dose_loghead']} "
          f"cls={e12_metrics['dose_clshead']}", flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}")


if __name__ == "__main__":
    main()
