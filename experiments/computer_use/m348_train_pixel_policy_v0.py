"""M348: train small pixel policy v0 on Sprint1 54 samples and evaluate offline on held-out tasks.

Prereg: results/paper/M348_PREREG.md
Input: 196x124 RGB canvas screenshot + target_factor scalar; outputs: log(scale_before/base_scale)
and normalized dose. Fixed split held-out every 5th task. 0 collection; training counted 1.0 min.
"""
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
MANIFEST = ROOT / "artifacts/computer_use/m5v/sprint1/manifest.json"
OUT = ROOT / "results/computer_use/m348_pixel_policy_v0.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint1/policy_v0.pt"
BASE_SCALE = 318059.1985124024
ZOOM_PER_SCROLL = 1.00833
IMG_W, IMG_H = 196, 124
EPOCHS = 200
SEED = 0


class PixelPolicy(nn.Module):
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
        self.dose_head = nn.Linear(64, 1)

    def forward(self, img, tf):
        h = self.cnn(img).flatten(1)
        h = torch.cat([h, tf], dim=1)
        h = self.fc(h)
        return self.log_head(h).squeeze(-1), self.dose_head(h).squeeze(-1)


def load_img(path):
    im = Image.open(path).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1)


def main():
    t0 = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    base_scale = man.get("base_scale", BASE_SCALE)
    samples = []
    for t in man["tasks"]:
        for st in t["steps"]:
            samples.append({
                "task": t["task"], "task_idx": int(t["task"][1:]), "factor": float(t["factor"]),
                "png": st["png"], "dose": float(st["action_scroll_units"]),
                "log_scale": math.log(float(st["scale_before"]) / base_scale),
                "target_scale": float(st["target_scale"]),
            })
    train = [s for s in samples if s["task_idx"] % 5 != 0]
    val = [s for s in samples if s["task_idx"] % 5 == 0]
    print(f"[data] train={len(train)} ({len(set(s['task'] for s in train))} tasks) "
          f"val={len(val)} ({len(set(s['task'] for s in val))} tasks)", flush=True)

    imgs = {s["png"]: load_img(ROOT / s["png"]) for s in samples}

    def batchify(items):
        x = torch.stack([imgs[s["png"]] for s in items])
        tf = torch.tensor([[s["factor"]] for s in items], dtype=torch.float32)
        ylog = torch.tensor([s["log_scale"] for s in items], dtype=torch.float32)
        ydose = torch.tensor([s["dose"] / 15.0 for s in items], dtype=torch.float32)
        return x, tf, ylog, ydose

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = PixelPolicy().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    tx, ttf, tylog, tydose = batchify(train)
    tx, ttf, tylog, tydose = tx.to(dev), ttf.to(dev), tylog.to(dev), tydose.to(dev)
    loss_fn = nn.MSELoss()
    bs = 8
    t_train = time.time()
    for ep in range(EPOCHS):
        perm = torch.randperm(len(train))
        model.train()
        tot = 0.0
        for i in range(0, len(train), bs):
            idx = perm[i:i + bs]
            opt.zero_grad()
            pl, pd = model(tx[idx], ttf[idx])
            loss = loss_fn(pl, tylog[idx]) + loss_fn(pd, tydose[idx])
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 50 == 0:
            print(f"[epoch {ep+1}/{EPOCHS}] loss={tot/len(train):.5f}", flush=True)
    train_s = round(time.time() - t_train, 2)

    model.eval()

    def evaluate(items):
        with torch.no_grad():
            x, tf, ylog, ydose = batchify(items)
            pl, pd = model(x.to(dev), tf.to(dev))
            pl = pl.cpu().numpy()
            pd = pd.cpu().numpy()
        log_mae = float(np.mean(np.abs(pl - np.array([s["log_scale"] for s in items]))))
        rows = []
        for k, s in enumerate(items):
            pred_log = float(pl[k])
            target_log = math.log(s["target_scale"] / base_scale)
            dose_from_log = (pred_log - target_log) / math.log(ZOOM_PER_SCROLL)
            dose_log = int(min(15, max(1, round(dose_from_log))))
            dose_head = int(min(15, max(1, round(float(pd[k]) * 15.0))))
            true_dose = int(s["dose"])
            rows.append({"task": s["task"], "step_png": s["png"], "true_dose": true_dose,
                         "pred_log_scale": round(pred_log, 5), "true_log_scale": round(s["log_scale"], 5),
                         "dose_loghead": dose_log, "dose_dosehead": dose_head,
                         "log_scale_abs_err": round(abs(pred_log - s["log_scale"]), 5),
                         "dose_abs_err_loghead": abs(dose_log - true_dose),
                         "dose_abs_err_dosehead": abs(dose_head - true_dose)})
        arr = rows
        def metrics(key):
            errs = np.array([r[key] for r in arr], dtype=float)
            return {"mae": round(float(errs.mean()), 3), "hit_1": round(float((errs <= 1).mean()), 4),
                    "hit_2": round(float((errs <= 2).mean()), 4)}
        # proxy closed-loop per held-out task using recorded screenshots in order
        task_ids = sorted(set(s["task"] for s in items))
        sim_success = 0
        sim_rows = []
        for tid in task_ids:
            ts = [s for s in items if s["task"] == tid]
            target_scale = ts[0]["target_scale"]
            sim_scale = base_scale
            doses = []
            with torch.no_grad():
                for s in ts:
                    x = imgs[s["png"]].unsqueeze(0).to(dev)
                    tf = torch.tensor([[s["factor"]]], dtype=torch.float32, device=dev)
                    pl, _ = model(x, tf)
                    pred_log = float(pl.item())
                    target_log = math.log(target_scale / base_scale)
                    dose = int(min(15, max(1, round((pred_log - target_log) / math.log(ZOOM_PER_SCROLL)))))
                    doses.append(dose)
                    sim_scale = sim_scale / (ZOOM_PER_SCROLL ** dose)
            ok = abs(sim_scale - target_scale) / target_scale <= 0.03
            sim_success += int(ok)
            sim_rows.append({"task": tid, "factor": ts[0]["factor"], "doses": doses,
                             "sim_scale_end": round(sim_scale, 2), "target_scale": round(target_scale, 2),
                             "rel_err": round(abs(sim_scale - target_scale) / target_scale, 4), "ok": bool(ok)})
        return {"n_steps": len(items), "n_tasks": len(task_ids),
                "log_scale_mae": round(log_mae, 5),
                "dose_loghead": metrics("dose_abs_err_loghead"),
                "dose_dosehead": metrics("dose_abs_err_dosehead"),
                "proxy_closed_loop": {"n_tasks": len(task_ids), "success": sim_success,
                                      "rate": round(sim_success / max(1, len(task_ids)), 4),
                                      "tasks": sim_rows},
                "rows": rows}

    m_train = evaluate(train)
    m_val = evaluate(val)
    val_hit2 = m_val["dose_loghead"]["hit_2"]
    val_mae = m_val["dose_loghead"]["mae"]
    if val_hit2 >= 0.70 and m_val["log_scale_mae"] <= 0.10:
        verdict = "learnable"
    elif val_hit2 >= 0.40 or m_val["log_scale_mae"] <= 0.15:
        verdict = "partial"
    else:
        verdict = "fail_no_signal"
    res = {
        "status": "ok",
        "meta": {"note": "M348 small pixel policy v0 trained on Sprint1 54 samples (held-out every 5th task); "
                         "offline eval only, 0 collection; training counted 1.0 min",
                 "seconds": round(time.time() - t0, 1), "train_seconds": train_s,
                 "device": str(dev), "params": n_params, "epochs": EPOCHS, "img_wh": [IMG_W, IMG_H],
                 "base_scale": base_scale, "zoom_per_scroll": ZOOM_PER_SCROLL,
                 "data_split": "held-out task_idx % 5 == 0"},
        "dataset": {"n_train_steps": len(train), "n_val_steps": len(val),
                    "n_train_tasks": len(set(s["task"] for s in train)),
                    "n_val_tasks": len(set(s["task"] for s in val))},
        "train_metrics": m_train,
        "val_metrics": m_val,
        "checks": {"val_dose_hit2": val_hit2, "val_dose_mae": val_mae,
                   "val_log_scale_mae": m_val["log_scale_mae"],
                   "learnable_rule": verdict == "learnable"},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "img_wh": [IMG_W, IMG_H], "base_scale": base_scale,
                "zoom_per_scroll": ZOOM_PER_SCROLL, "params": n_params}, CKPT)
    print(f"[params] {n_params} train_s={train_s}s device={dev}", flush=True)
    print(f"[train] hit2={m_train['dose_loghead']['hit_2']} mae={m_train['dose_loghead']['mae']} "
          f"log_mae={m_train['log_scale_mae']} proxy={m_train['proxy_closed_loop']['rate']}", flush=True)
    print(f"[val] hit2={val_hit2} hit1={m_val['dose_loghead']['hit_1']} mae={val_mae} "
          f"log_mae={m_val['log_scale_mae']} dosehead_hit2={m_val['dose_dosehead']['hit_2']} "
          f"proxy={m_val['proxy_closed_loop']['rate']}", flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}")


if __name__ == "__main__":
    main()
