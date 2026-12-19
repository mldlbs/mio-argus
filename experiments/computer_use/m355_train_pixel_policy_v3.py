"""M355: pixel policy v3 offline training with extended zoom-out + translation augmentation.

Prereg: results/paper/M355_PREREG.md
Same 24/6 task split; N_AUG=10 per real train step: original, pure translation +-12%,
and 8 variants with scale k in [0.68,1.15] (log_scale - ln k covers wide views up to ~+0.335)
+ translation +-12% (edge replicate fill). Held-out real screenshots un-augmented.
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
MANIFEST = ROOT / "artifacts/computer_use/m5v/sprint1/manifest.json"
OUT = ROOT / "results/computer_use/m355_pixel_policy_v3.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint1/policy_v3.pt"
BASE_SCALE = 318059.1985124024
ZOOM_PER_SCROLL = 1.00833
IMG_W, IMG_H = 196, 124
EPOCHS = 120
SEED = 0
BATCH = 32
N_AUG = 10
SHIFT_FRAC = 0.12
SCALE_MIN = 0.68
SCALE_MAX = 1.15


class PixelPolicyV1(nn.Module):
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


def load_img_arr(path):
    im = Image.open(path).convert("RGB").resize((IMG_W, IMG_H))
    return np.asarray(im, dtype=np.float32) / 255.0


def augment_img(arr, k):
    # arr: HxWx3 float 0-1; zoom by k (k>1 magnify via center crop; k<1 shrink + edge pad)
    h, w = arr.shape[:2]
    if abs(k - 1.0) < 1e-3:
        return arr.copy()
    if k > 1.0:
        ch, cw = int(round(h / k)), int(round(w / k))
        y0, x0 = (h - ch) // 2, (w - cw) // 2
        crop = arr[y0:y0 + ch, x0:x0 + cw]
        im = Image.fromarray((crop * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
        return np.asarray(im, dtype=np.float32) / 255.0
    # k < 1: shrink and pad edges
    nh, nw = max(8, int(round(h * k))), max(8, int(round(w * k)))
    im = Image.fromarray((arr * 255).astype(np.uint8)).resize((nw, nh), Image.BILINEAR)
    small = np.asarray(im, dtype=np.float32) / 255.0
    out = np.empty_like(arr)
    out[:, :] = np.pad(small, ((0, h - nh), (0, w - nw), (0, 0)), mode="edge")[:h, :w] if nh <= h and nw <= w \
        else np.resize(small, (h, w, 3))
    return out


def translate_img(arr, dx, dy):
    if dx == 0 and dy == 0:
        return arr
    h, w = arr.shape[:2]
    pad = max(abs(dx), abs(dy), 1)
    padded = np.pad(arr, ((pad, pad), (pad, pad), (0, 0)), mode="edge")
    y0 = pad + dy
    x0 = pad + dx
    return padded[y0:y0 + h, x0:x0 + w]


def dose_from_log(log_scale, target_factor):
    target_log = math.log(target_factor)
    d = (log_scale - target_log) / math.log(ZOOM_PER_SCROLL)
    return int(min(15, max(1, round(d))))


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
                "png": st["png"], "dose": int(st["action_scroll_units"]),
                "log_scale": math.log(float(st["scale_before"]) / base_scale),
                "target_scale": float(st["target_scale"]),
            })
    train = [s for s in samples if s["task_idx"] % 5 != 0]
    val = [s for s in samples if s["task_idx"] % 5 == 0]
    arrs = {}
    for s in samples:
        if s["png"] not in arrs:
            arrs[s["png"]] = load_img_arr(ROOT / s["png"])
    # fixed augmented training tensors (N_AUG variants per sample; variant 0 = original)
    rng = random.Random(20261219)
    tx_list, ttf_list, tylog_list, tydose_list = [], [], [], []
    for s in train:
        arr = arrs[s["png"]]
        variants = [(1.0, 0, 0)]
        for vi in range(1, N_AUG):
            dx = int(round(rng.uniform(-SHIFT_FRAC, SHIFT_FRAC) * IMG_W))
            dy = int(round(rng.uniform(-SHIFT_FRAC, SHIFT_FRAC) * IMG_H))
            if vi == 1:
                variants.append((1.0, dx, dy))
            else:
                k = rng.uniform(SCALE_MIN, SCALE_MAX)
                variants.append((k, dx, dy))
        for k, dx, dy in variants:
            a = augment_img(arr, k)
            a = translate_img(a, dx, dy)
            ls = s["log_scale"] - math.log(k)
            dose = dose_from_log(ls, s["factor"])
            tx_list.append(torch.from_numpy(np.clip(a, 0, 1)).permute(2, 0, 1))
            ttf_list.append([s["factor"]])
            tylog_list.append(ls)
            tydose_list.append(dose - 1)  # class index 0..14
    tx = torch.stack(tx_list)
    ttf = torch.tensor(ttf_list, dtype=torch.float32)
    tylog = torch.tensor(tylog_list, dtype=torch.float32)
    tydose = torch.tensor(tydose_list, dtype=torch.long)
    print(f"[data] train_real={len(train)} aug_total={len(train)*N_AUG} val={len(val)} "
          f"({len(set(s['task'] for s in val))} tasks)", flush=True)

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = PixelPolicyV1().to(dev)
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
        if ep == 0 or ep == EPOCHS - 1 or (ep + 1) % 20 == 0:
            print(f"[epoch {ep+1}/{EPOCHS}] loss={tot/tx.shape[0]:.5f}", flush=True)
    train_s = round(time.time() - t_train, 2)

    model.eval()

    def evaluate(items):
        x = torch.stack([torch.from_numpy(arrs[s["png"]]).permute(2, 0, 1) for s in items]).to(dev)
        tf = torch.tensor([[s["factor"]] for s in items], dtype=torch.float32, device=dev)
        with torch.no_grad():
            pl, pcls = model(x, tf)
            pl_np = pl.cpu().numpy()
            pcls_np = pcls.argmax(dim=1).cpu().numpy() + 1  # 1..15
        log_mae = float(np.mean([abs(float(pl_np[k]) - items[k]["log_scale"]) for k in range(len(items))]))
        rows = []
        for k, s in enumerate(items):
            pred_log = float(pl_np[k])
            target_log = math.log(s["target_scale"] / base_scale)
            dose_log = dose_from_int(pred_log, target_log)
            dose_cls = int(pcls_np[k])
            true_dose = int(s["dose"])
            rows.append({
                "task": s["task"], "png": s["png"], "true_dose": true_dose,
                "pred_log_scale": round(pred_log, 5), "true_log_scale": round(s["log_scale"], 5),
                "log_abs_err": round(abs(pred_log - s["log_scale"]), 5),
                "dose_loghead": dose_log, "dose_clshead": dose_cls,
                "err_loghead": abs(dose_log - true_dose), "err_clshead": abs(dose_cls - true_dose),
            })

        def m(key):
            e = np.array([r[key] for r in rows], dtype=float)
            return {"mae": round(float(e.mean()), 3), "hit_1": round(float((e <= 1).mean()), 4),
                    "hit_2": round(float((e <= 2).mean()), 4)}

        task_ids = sorted(set(s["task"] for s in items))
        proxy = {"cls": {"success": 0, "tasks": []}, "log": {"success": 0, "tasks": []}}
        for tid in task_ids:
            ts = [s for s in items if s["task"] == tid]
            target_scale = ts[0]["target_scale"]
            target_log = math.log(target_scale / base_scale)
            for mode in ("cls", "log"):
                sim = base_scale
                doses = []
                for s in ts:
                    row = next(r for r in rows if r["png"] == s["png"])
                    dose = row["dose_clshead"] if mode == "cls" else row["dose_loghead"]
                    doses.append(dose)
                    sim = sim / (ZOOM_PER_SCROLL ** dose)
                ok = abs(sim - target_scale) / target_scale <= 0.03
                proxy[mode]["success"] += int(ok)
                proxy[mode]["tasks"].append({"task": tid, "doses": doses,
                                             "sim_scale_end": round(sim, 2),
                                             "target_scale": round(target_scale, 2),
                                             "rel_err": round(abs(sim - target_scale) / target_scale, 4),
                                             "ok": bool(ok)})
        for mode in ("cls", "log"):
            proxy[mode]["n_tasks"] = len(task_ids)
            proxy[mode]["rate"] = round(proxy[mode]["success"] / max(1, len(task_ids)), 4)
        return {"n_steps": len(items), "n_tasks": len(task_ids), "log_scale_mae": round(log_mae, 5),
                "dose_clshead": m("err_clshead"), "dose_loghead": m("err_loghead"),
                "proxy_closed_loop": proxy, "rows": rows}

    def dose_from_int(pred_log, target_log):
        d = (pred_log - target_log) / math.log(ZOOM_PER_SCROLL)
        return int(min(15, max(1, round(d))))

    m_train = evaluate(train)
    m_val = evaluate(val)
    prim_hit2 = m_val["dose_clshead"]["hit_2"]
    prim_hit2_log = m_val["dose_loghead"]["hit_2"]
    log_mae = m_val["log_scale_mae"]
    if prim_hit2 >= 0.70 and log_mae <= 0.10:
        verdict = "learnable"
    elif prim_hit2 >= 0.40 or prim_hit2_log >= 0.40 or log_mae <= 0.15:
        verdict = "partial"
    else:
        verdict = "fail_no_signal"
    res = {
        "status": "ok",
        "meta": {"note": "M355 pixel policy v3 offline training: extended zoom-out scale k[0.68,1.15] + "
                         "translation +-12% augmentation train only + 15-class dose CE head + log-scale MSE; "
                         "same held-out 6 tasks real screenshots; 0 collection; training counted 1.0 min",
                 "seconds": round(time.time() - t0, 1), "train_seconds": train_s,
                 "device": str(dev), "params": n_params, "epochs": EPOCHS, "batch": BATCH,
                 "n_aug_per_sample": N_AUG, "img_wh": [IMG_W, IMG_H],
                 "base_scale": base_scale, "zoom_per_scroll": ZOOM_PER_SCROLL,
                 "data_split": "held-out task_idx % 5 == 0"},
        "dataset": {"n_train_real_steps": len(train), "n_train_aug_total": len(train) * N_AUG,
                    "n_train_tasks": len(set(s["task"] for s in train)),
                    "n_val_steps": len(val), "n_val_tasks": len(set(s["task"] for s in val))},
        "train_metrics": m_train,
        "val_metrics": m_val,
        "checks": {"val_clshead_hit2": prim_hit2, "val_loghead_hit2": prim_hit2_log,
                   "val_log_scale_mae": log_mae,
                   "val_clshead_mae": m_val["dose_clshead"]["mae"],
                   "val_proxy_cls_success": m_val["proxy_closed_loop"]["cls"]["success"],
                   "val_proxy_log_success": m_val["proxy_closed_loop"]["log"]["success"]},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "img_wh": [IMG_W, IMG_H], "base_scale": base_scale,
                "zoom_per_scroll": ZOOM_PER_SCROLL, "params": n_params, "version": "v3"}, CKPT)
    print(f"[params] {n_params} train_s={train_s} device={dev}", flush=True)
    print(f"[train] cls_hit2={m_train['dose_clshead']['hit_2']} log_hit2={m_train['dose_loghead']['hit_2']} "
          f"log_mae={m_train['log_scale_mae']} proxy_cls={m_train['proxy_closed_loop']['cls']['rate']}", flush=True)
    print(f"[val] cls_hit2={prim_hit2} cls_mae={m_val['dose_clshead']['mae']} "
          f"loghead_hit2={prim_hit2_log} log_mae={log_mae} "
          f"proxy_cls={m_val['proxy_closed_loop']['cls']['success']}/6 "
          f"proxy_log={m_val['proxy_closed_loop']['log']['success']}/6", flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}")


if __name__ == "__main__":
    main()
