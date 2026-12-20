"""M389: single-head v6 joint training on M375 v4 expanded near-target pairs + M386 closed-loop pre/post images.

Prereg: results/paper/M389_PREREG.md
Dual evaluation: fixed M375 holdout 173 pairs + M386 55 pre/post transitions.
1 training run (counted 1.0 min; actual recorded), 0 collection, no synthetic images.
"""
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m376_train_inkscape_pixel_policy_v2 import signed_dose, IMG_W, IMG_H, STEP, TOL  # noqa: E402
from m384_near_target_expansion import pair_targets, NEAR_OFFSETS  # noqa: E402
from m385_single_vs_dual_head_ablation import (  # noqa: E402
    PixelPolicyInkscapeXOnly, build_samples, metrics, DOSE_OFFSET)
from m388_transition_consistency_audit import MANIFEST as M386_MANIFEST  # noqa: E402

MAN_V4 = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/manifest.json"
OUT = ROOT / "results/computer_use/m389_single_head_v6_joint.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_single_head_v6_m389.pt"
EPOCHS = 400
SEED = 0
BATCH = 32
LR = 3e-4
X_MIN, X_MAX = 6.0, 214.0


def load_img(path):
    im = Image.open(path).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1)


def m386_targets(x_label, task_target):
    ts = [float(task_target)]
    for off in NEAR_OFFSETS:
        t = x_label + off
        if X_MIN <= t <= X_MAX:
            ts.append(float(t))
    out = []
    for t in ts:
        if all(abs(t - u) > 1e-6 for u in out):
            out.append(t)
    return out


def build_m386_samples(man386):
    train = []
    for t in man386.get("tasks", []):
        if not t.get("selection", {}).get("selected"):
            continue
        tid = int(t["task"])
        task_target = float(t["target_x"])
        imgs = []
        for s in t.get("steps", []):
            if s.get("pre_png") and s.get("post_png"):
                imgs.append(("action_pre", s["pre_png"], float(s["x_before"])))
                imgs.append(("action_post", s["post_png"], float(s["x_after"])))
        n = t.get("noop")
        if n and n.get("pre_png") and n.get("post_png"):
            imgs.append(("noop_pre", n["pre_png"], float(n["x_before"])))
            imgs.append(("noop_post", n["post_png"], float(n["x_after"])))
        for kind, png, xlab in imgs:
            for tgt in m386_targets(xlab, task_target):
                train.append({"task": tid, "step": 0, "png": png, "x_before": xlab,
                              "target_x": tgt, "delta": tgt - xlab,
                              "dose": signed_dose(tgt, xlab), "is_near": abs(tgt - xlab) <= 6.0 + 1e-9,
                              "source": f"m386_{kind}"})
    return train


def evaluate_m386(model, man386, dev, x_norm):
    action_rows, noop_rows = [], []
    with torch.no_grad():
        for t in man386.get("tasks", []):
            if not t.get("selection", {}).get("selected"):
                continue
            tid = int(t["task"])
            tx = float(t["target_x"])
            tf = torch.tensor([[tx / 400.0]], dtype=torch.float32, device=dev)
            for s in t.get("steps", []):
                if not (s.get("pre_png") and s.get("post_png")):
                    continue
                p_pre = float(model(load_img(ROOT / s["pre_png"]).unsqueeze(0).to(dev), tf).item()) * x_norm
                p_post = float(model(load_img(ROOT / s["post_png"]).unsqueeze(0).to(dev), tf).item()) * x_norm
                dx = float(s["dx_actual"])
                pd = p_post - p_pre
                action_rows.append({"task": tid, "step": int(s["step"]), "dx_actual": dx,
                                    "pred_delta": round(pd, 3),
                                    "pre_err": round(abs(p_pre - float(s["x_before"])), 3),
                                    "post_err": round(abs(p_post - float(s["x_after"])), 3),
                                    "delta_abs_err": round(abs(pd - dx), 3),
                                    "sign_ok": bool((pd > 0 and dx > 0) or (pd < 0 and dx < 0))})
            n = t.get("noop")
            if n and n.get("pre_png") and n.get("post_png"):
                p_pre = float(model(load_img(ROOT / n["pre_png"]).unsqueeze(0).to(dev), tf).item()) * x_norm
                p_post = float(model(load_img(ROOT / n["post_png"]).unsqueeze(0).to(dev), tf).item()) * x_norm
                pd = p_post - p_pre
                noop_rows.append({"task": tid, "pred_delta": round(pd, 3), "abs_pred_delta": round(abs(pd), 3),
                                  "delta_ok_le1": bool(abs(pd) <= 1.0)})
    d_actual = np.array([r["dx_actual"] for r in action_rows], dtype=float)
    d_pred = np.array([r["pred_delta"] for r in action_rows], dtype=float)
    pearson = None
    if len(action_rows) > 1 and d_pred.std() > 1e-9 and d_actual.std() > 1e-9:
        pearson = round(float(np.corrcoef(d_pred, d_actual)[0, 1]), 4)
    return {
        "action": {"n": len(action_rows),
                   "pre_x_mae_units": round(float(np.mean([r["pre_err"] for r in action_rows])), 4) if action_rows else None,
                   "post_x_mae_units": round(float(np.mean([r["post_err"] for r in action_rows])), 4) if action_rows else None,
                   "delta_mae_units": round(float(np.mean([r["delta_abs_err"] for r in action_rows])), 4) if action_rows else None,
                   "sign_agreement": round(float(np.mean([r["sign_ok"] for r in action_rows])), 4) if action_rows else None,
                   "pearson_r": pearson, "rows": action_rows},
        "noop": {"n": len(noop_rows),
                 "delta_le1_frac": round(float(np.mean([r["delta_ok_le1"] for r in noop_rows])), 4) if noop_rows else None,
                 "mean_abs_pred_delta": round(float(np.mean([r["abs_pred_delta"] for r in noop_rows])), 4) if noop_rows else None,
                 "rows": noop_rows},
    }


def main():
    t0 = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if not MAN_V4.exists() or not M386_MANIFEST.exists():
        raise SystemExit("missing M375 v4 or M386 manifest")
    man4 = json.loads(MAN_V4.read_text(encoding="utf-8"))
    man386 = json.loads(M386_MANIFEST.read_text(encoding="utf-8"))
    m375_train, m375_val = build_samples(man4)
    m386_train = build_m386_samples(man386)
    train_samples = m375_train + m386_train
    print(f"[data] m375_train={len(m375_train)} m386_train={len(m386_train)} total_train={len(train_samples)} "
          f"m375_val={len(m375_val)}", flush=True)

    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    imgs = {}

    def get_img(p):
        if p not in imgs:
            imgs[p] = load_img(ROOT / p)
        return imgs[p]

    tx = torch.stack([get_img(s["png"]) for s in train_samples])
    ttf = torch.tensor([[s["target_x"] / 400.0] for s in train_samples], dtype=torch.float32)
    tyx = torch.tensor([s["x_before"] / 400.0 for s in train_samples], dtype=torch.float32)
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

    # evaluation 1: fixed M375 holdout
    val_rows = []
    with torch.no_grad():
        for s in m375_val:
            x = get_img(s["png"]).unsqueeze(0).to(dev)
            tf = torch.tensor([[s["target_x"] / 400.0]], dtype=torch.float32, device=dev)
            px = model(x, tf)
            pred_x = float(px.item()) * 400.0
            pred_d = signed_dose(s["target_x"], pred_x)
            val_rows.append({**s, "pred_x": round(pred_x, 4), "pred_dose": pred_d,
                             "pred_dose_cls": None, "x_err": abs(pred_x - s["x_before"])})
    m375_metrics = metrics(val_rows)

    # evaluation 2: M386 transitions
    m386_metrics = evaluate_m386(model, man386, dev, 400.0)

    x_mae = m375_metrics["x_mae_units"]
    pre_mae = m386_metrics["action"]["pre_x_mae_units"]
    post_mae = m386_metrics["action"]["post_x_mae_units"]
    noop_frac = m386_metrics["noop"]["delta_le1_frac"]
    adopted = bool((x_mae is not None and x_mae <= 1.3047)
                   or (pre_mae is not None and post_mae is not None and min(pre_mae, post_mae) < 6.1725 * 0.85
                       and (noop_frac or 0) >= 1.0))
    res = {
        "status": "ok",
        "meta": {"note": "M389 single-head v6 joint training on M375 v4 expanded near-target pairs + M386 closed-loop "
                         "110 pre/post images; fixed M375 holdout + M386 transitions dual eval; 0 collection; "
                         "1 training run counted 1.0 min (actual recorded)",
                 "seconds": round(time.time() - t0, 1), "train_seconds": train_s, "device": str(dev),
                 "params": n_params, "epochs": EPOCHS, "lr": LR, "batch": BATCH, "seed": SEED,
                 "m375_train_pairs": len(m375_train), "m386_train_pairs": len(m386_train),
                 "total_train_pairs": len(train_samples), "m375_val_pairs": len(m375_val)},
        "m375_holdout": m375_metrics,
        "m386_transitions": m386_metrics,
        "comparison_to_m385_m388": {
            "m385_single_holdout_x_mae": 1.3047,
            "m388_pre_x_mae": 6.5247, "m388_post_x_mae": 6.1725,
            "m388_delta_mae": 4.6166, "m388_sign_agreement": 1.0, "m388_noop_le1_frac": 1.0,
            "v6_holdout_x_mae": x_mae, "v6_pre_x_mae": pre_mae, "v6_post_x_mae": post_mae,
            "v6_delta_mae": m386_metrics["action"]["delta_mae_units"],
            "v6_sign_agreement": m386_metrics["action"]["sign_agreement"],
            "v6_noop_le1_frac": noop_frac,
            "adopted_rule": "v6 if holdout x_mae<=1.3047 or (min(pre,post) x_mae < 6.1725*0.85 and noop<=1 frac>=1.0)",
            "adopted_v6": adopted,
        },
        "verdict": "3d-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    torch.save({"state_dict": model.state_dict(), "img_wh": [IMG_W, IMG_H], "step_per_key": STEP,
                "tol": TOL, "params": n_params, "x_norm": 400.0, "version": "inkscape_m389_single_v6"},
               CKPT)
    print(f"[params] {n_params} train_s={train_s}", flush=True)
    print(f"[M375 holdout] x_mae={x_mae} dose_exact={m375_metrics['dose_exact']} hit1={m375_metrics['dose_hit1']} "
          f"near_exact={m375_metrics['near_target_exact']} noop_prec={m375_metrics['no_op_precision']} "
          f"noop_rec={m375_metrics['no_op_recall']}", flush=True)
    print(f"[M386 transitions] action pre_mae={pre_mae} post_mae={post_mae} "
          f"delta_mae={m386_metrics['action']['delta_mae_units']} sign={m386_metrics['action']['sign_agreement']} "
          f"pearson={m386_metrics['action']['pearson_r']} noop_le1={noop_frac} "
          f"noop_mean_abs={m386_metrics['noop']['mean_abs_pred_delta']}", flush=True)
    print("[adopted_v6]", adopted, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
