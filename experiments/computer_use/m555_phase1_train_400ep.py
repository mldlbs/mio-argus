"""M555: H' Phase-1 extended training convergence check (M553 same pipeline except epochs 80->400).
Inkscape/Scribus/Blender only (GIMP holdout never loaded during training), then offline evaluate
on GIMP holdout 20 tasks. Prereg: results/paper/M553_PREREG.md. 1 train run, 0 collect.
"""
import json
import random
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn

ROOT = Path(r"D:\work\code\nanoGPT")
import sys
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m552_phase1_train_prep import build_model, build_samples, TRAIN_APPS, HOLDOUT_APP, IMG_W, IMG_H, MAX_DOSE, SEED, BATCH, LR  # noqa: E402
EPOCHS = 400

OUT = ROOT / "results/computer_use/m555_phase1_train_400ep.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_dualnet_m555.pt"
GIMP_JSON = ROOT / "results/computer_use/m551_phase1_gimp_collection.json"


def load_pair(cur_rel, tpl_rel):
    a = cv2.imread(str(ROOT / cur_rel))
    b = cv2.imread(str(ROOT / tpl_rel))
    if a is None or b is None:
        raise RuntimeError(f"missing image {cur_rel} or {tpl_rel}")
    a = cv2.cvtColor(a, cv2.COLOR_BGR2RGB)
    b = cv2.cvtColor(b, cv2.COLOR_BGR2RGB)
    if a.shape[:2] != (IMG_H, IMG_W):
        a = cv2.resize(a, (IMG_W, IMG_H))
    if b.shape[:2] != (IMG_H, IMG_W):
        b = cv2.resize(b, (IMG_W, IMG_H))
    x = np.concatenate([a, b], axis=2).astype(np.float32) / 255.0  # H,W,6
    x = np.transpose(x, (2, 0, 1))
    return torch.from_numpy(x)


def predict_dose(model, cur_rel, tpl_rel, dev):
    model.eval()
    with torch.no_grad():
        x = load_pair(cur_rel, tpl_rel).unsqueeze(0).to(dev)
        out = float(model(x).item())
    d = int(round(out * MAX_DOSE))
    return int(max(-MAX_DOSE, min(MAX_DOSE, d))), out


def eval_manifest(model, json_rel, dev, holdout=False):
    data = json.loads((ROOT / json_rel).read_text(encoding="utf-8"))
    bins = [a for a in TRAIN_APPS if a["json"] == json_rel]
    step = float(bins[0]["step_per_key"]) if bins else 1.0
    rows = []
    for r in data.get("tasks", []):
        if not r.get("success"):
            continue
        true_d = int(max(-MAX_DOSE, min(MAX_DOSE, round((float(r["target_x"]) - float(r["start_x"])) / step))))
        pred_d, raw = predict_dose(model, r["pre_png"], r["target_template_png"], dev)
        rows.append({"task": int(r["task"]), "start_x": float(r["start_x"]), "target_x": float(r["target_x"]),
                     "true_dose": true_d, "pred_dose": pred_d, "raw": round(raw, 4),
                     "abs_err": abs(pred_d - true_d)})
    n = len(rows)
    if n == 0:
        return {"n": 0}
    exact = sum(1 for x in rows if x["abs_err"] == 0) / n
    hit1 = sum(1 for x in rows if x["abs_err"] <= 1) / n
    mae = sum(x["abs_err"] for x in rows) / n
    zero_mae = sum(abs(x["true_dose"]) for x in rows) / n
    return {"n": n, "dose_exact": round(exact, 4), "dose_hit1": round(hit1, 4),
            "mae_keys": round(mae, 3), "zero_dose_baseline_mae_keys": round(zero_mae, 3),
            "rows": rows, "holdout": bool(holdout)}


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, n_params = build_model()
    model = model.to(dev)
    samples, per_app = build_samples()
    # training guard: no GIMP references in train samples
    assert not any("gimp" in json.dumps(s).lower() for s in samples)
    print(f"[train] device={dev} params={n_params} samples={len(samples)} per_app={per_app}", flush=True)
    t_load = time.time()
    xs = torch.stack([load_pair(s["current_png"], s["target_png"]) for s in samples])
    ys = torch.tensor([s["dose"] / float(MAX_DOSE) for s in samples], dtype=torch.float32)
    xs, ys = xs.to(dev), ys.to(dev)
    load_s = round(time.time() - t_load, 2)
    print(f"[data] loaded tensor {tuple(xs.shape)} in {load_s}s", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    loss_fn = nn.MSELoss()
    hist = []
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(xs.shape[0], device=dev)
        tot = 0.0
        nb = 0
        for i in range(0, xs.shape[0], BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad()
            pred = model(xs[idx])
            loss = loss_fn(pred, ys[idx])
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        if ep == 0 or (ep + 1) % 10 == 0 or ep == EPOCHS - 1:
            avg = round(tot / nb, 6)
            hist.append({"epoch": ep + 1, "loss": avg})
            print(f"[epoch {ep+1}/{EPOCHS}] loss={avg}", flush=True)
    train_s = round(time.time() - t_train, 2)
    final_loss = hist[-1]["loss"]
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "Phase1DualFrameNet", "n_params": n_params,
                "input": "[B,6,248,392]", "max_dose": MAX_DOSE, "seed": SEED, "epochs": EPOCHS,
                "batch": BATCH, "lr": LR, "version": "m555_phase1_dualnet_400ep"}, CKPT)
    # offline eval after training: GIMP holdout 20 tasks
    gimp_eval = eval_manifest(model, "results/computer_use/m551_phase1_gimp_collection.json", dev, holdout=True)
    train_evals = {}
    for app in TRAIN_APPS:
        train_evals[app["name"]] = eval_manifest(model, app["json"], dev, holdout=False)
    res = {
        "status": "ok",
        "meta": {"note": "M555 H' Phase-1 extended training run (only change vs M553: epochs 80->400): 13.7M Phase1DualFrameNet on 129 samples from "
                         "Inkscape/Scribus/Blender only (GIMP never loaded in training); offline eval on GIMP holdout "
                         "20 tasks; 1 training run, 0 collection",
                 "device": str(dev), "params": n_params, "seed": SEED, "epochs": EPOCHS, "batch": BATCH, "lr": LR,
                 "n_samples": len(samples), "per_app_samples": per_app, "load_seconds": load_s,
                 "train_seconds": train_s, "train_minutes": round(train_s / 60.0, 2),
                 "elapsed_seconds": round(time.time() - t_all, 1), "final_loss": final_loss,
                 "loss_history": hist, "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/")},
        "holdout_gimp_eval": gimp_eval,
        "train_apps_eval": train_evals,
        "verdict": "555-train-ok" if CKPT.exists() and gimp_eval.get("n") == 20 else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[gimp_eval]", json.dumps({k: v for k, v in gimp_eval.items() if k != "rows"}, ensure_ascii=False), flush=True)
    print("[train_eval]", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "rows"} for k, v in train_evals.items()}, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "train_s", train_s, "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
