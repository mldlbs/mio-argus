"""M643: weighted-loss (|y|-weighted MSE) seed6 flip-equivariant pixel-shift training +
GIMP seed60/61/62 offline holdout evaluation. Same protocol as M609/M615 except loss weighting.
Budget gate enforced at runtime (non-workday <=3 runs/day, weekday <=600 min/day, no concurrent run).
0 collection. Prereg: results/paper/M642_PREREG.md, M643_PREREG.md.
"""
import argparse
import datetime
import json
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402

from m552_phase1_train_prep import build_model, BATCH, LR  # noqa: E402
from m609_equivariant_ensemble_policy import (  # noqa: E402
    build_combined_samples, load_pair, load_model_from, clamp_dose, SCALE, IMG_W,
    CKPT_SEED0, CKPT1, CKPT2,
)
from m636_translation_tta_study import load_set, CKPT3, CKPT4, CKPT5  # noqa: E402

EPOCHS = 400
STATE = ROOT / "results/paper/AUTONOMY_STATE.json"
D = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1"
CKPT6 = D / "policy_phase1_pixelshift_flip_m643_seed6_weighted.pt"
OUT = ROOT / "results/computer_use/m643_weighted_loss_seed6_eval.json"


def check_budget_gate():
    today = time.strftime("%Y-%m-%d")
    wd = datetime.date.today().weekday()
    nonworkday = wd >= 5
    try:
        s = json.loads(STATE.read_text(encoding="utf-8"))
    except Exception as e:
        return False, f"state_unreadable: {e!r}", None
    b = s.get("budget", {})
    same = b.get("date") == today
    runs = int(b.get("train_runs_today", 0)) if same else 0
    mins = float(b.get("train_minutes_today", 0.0)) if same else 0.0
    if nonworkday:
        cap = int(b.get("nonworkday_train_runs_cap", 3))
        if runs >= cap:
            return False, f"blocked_by_budget: date={today} nonworkday train_runs_today={runs}/{cap}", None
    else:
        cap_min = float(b.get("train_minutes_cap", 600))
        if mins + 25.0 > cap_min:
            return False, f"blocked_by_budget: date={today} weekday train_minutes_today={mins:.2f}/{cap_min} (est +~12min)", None
    # concurrency check: another python process running the same script
    busy = None
    try:
        import psutil
        ignore = set()
        try:
            proc = psutil.Process(os.getpid())
            while proc is not None:
                ignore.add(proc.pid)
                proc = proc.parent()
        except Exception:
            pass
        for p in psutil.process_iter(['pid', 'name', 'cmdline']):
            if p.info['pid'] in ignore:
                continue
            nm = (p.info.get('name') or '').lower()
            if 'python' not in nm:
                continue
            cl = p.info.get('cmdline') or []
            if any('m643_weighted_loss_seed6_train' in str(x) for x in cl):
                busy = p.info['pid']
                break
    except Exception:
        pass
    if busy is not None:
        return False, f"blocked_by_concurrency: another m643 train pid={busy}", busy
    return True, f"budget_ok: date={today} weekday={wd} nonworkday={nonworkday} runs={runs} mins={mins:.2f}", None


def train_weighted(seed, xs, ys, dev, ckpt, use_flip=True):
    torch.manual_seed(seed)
    np.random.seed(seed)
    random.seed(seed)
    model, n_params = build_model()
    model = model.to(dev)
    y = ys.to(dev)
    abs_y = y.abs()
    w = abs_y / abs_y.mean().clamp_min(1e-8)  # global normalization, mean weight 1
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    hist = []
    t0 = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(xs.shape[0], device=dev)
        tot = 0.0
        nb = 0
        for i in range(0, xs.shape[0], BATCH):
            idx = perm[i:i + BATCH]
            xb = xs[idx]
            yb = y[idx]
            wb = w[idx]
            if use_flip:
                fm = torch.rand(xb.shape[0], device=dev) < 0.5
                if fm.any():
                    xb = xb.clone()
                    yb = yb.clone()
                    xb[fm] = torch.flip(xb[fm], dims=[-1])
                    yb[fm] = -yb[fm]
            opt.zero_grad()
            pred = model(xb)
            loss = ((pred - yb) ** 2 * wb).mean()
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        if ep == 0 or (ep + 1) % 20 == 0 or ep == EPOCHS - 1:
            avg = round(tot / nb, 6)
            hist.append({"epoch": ep + 1, "loss": avg})
            print(f"[seed6 epoch {ep+1}/{EPOCHS}] weighted_loss={avg}", flush=True)
    train_s = round(time.time() - t0, 2)
    ckpt.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "Phase1DualFrameNet", "n_params": n_params,
                "input": "[B,6,248,392]", "scale": SCALE, "seed": seed, "epochs": EPOCHS, "batch": BATCH,
                "lr": LR, "loss": "abs_y_weighted_mse", "version": "m643_weighted_seed6"}, ckpt)
    print(f"[seed6] trained {train_s}s final_loss={hist[-1]['loss']}", flush=True)
    model.eval()
    return model, n_params, train_s, hist


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-gate", action="store_true")
    args = ap.parse_args()
    ok, msg, busy = check_budget_gate()
    print(f"[gate] {msg}", flush=True)
    if args.check_gate:
        print("[check-gate] gate_only_no_training", flush=True)
        return
    if not ok or busy is not None:
        print("[gate] blocked_by_budget exit 0 no training", flush=True)
        return

    t_all = time.time()
    samples, per_app = build_combined_samples()
    assert len(samples) == 387, len(samples)
    assert not any("gimp" in json.dumps(s).lower() for s in samples)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    xs = torch.stack([load_pair(s["current_png"], s["target_png"]) for s in samples]).to(dev)
    ys = torch.tensor([s["d_norm"] * SCALE for s in samples], dtype=torch.float32).to(dev)
    print(f"[data] n={len(samples)} per_app={per_app} dev={dev}", flush=True)
    model6, n_params, s6, h6 = train_weighted(6, xs, ys, dev, CKPT6, use_flip=True)
    models = {}
    for nm, ck in [("seed0", CKPT_SEED0), ("seed1", CKPT1), ("seed2", CKPT2),
                   ("seed3", CKPT3), ("seed4", CKPT4), ("seed5", CKPT5)]:
        m, _ = load_model_from(ck, dev)
        models[nm] = m
    models["seed6"] = model6
    ensemble_params = n_params * 6
    assert ensemble_params < 1e8, ensemble_params

    sets = {name: load_set(name) for name in ["seed60", "seed61", "seed62"]}
    print("[sets]", {k: len(v) for k, v in sets.items()}, flush=True)
    preds = {}
    for name, items in sets.items():
        preds[name] = {}
        for nm, model in models.items():
            vals = []
            with torch.no_grad():
                for it in items:
                    x = it["x"].unsqueeze(0).to(dev)
                    xf = torch.flip(x, dims=[-1])
                    vals.append(0.5 * (float(model(x).item()) - float(model(xf).item())) / SCALE)
            preds[name][nm] = vals
        print(f"[pred {name}] done", flush=True)

    def evaluate(name, members):
        items = sets[name]
        rows = []
        for i, it in enumerate(items):
            d_pred = float(np.mean([preds[name][m][i] for m in members]))
            err_px = abs(d_pred - it["d_true"]) * IMG_W
            err_keys = err_px / it["pkk"]
            pred_keys = d_pred * IMG_W / it["pkk"]
            rows.append({"task": it["task"], "d_true": round(it["d_true"], 6), "d_pred": round(d_pred, 6),
                         "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                         "pred_keys": round(pred_keys, 3), "true_keys": it["true_keys"],
                         "pkk": round(it["pkk"], 5), "le1key": bool(err_keys <= 1.0)})
        n = len(rows)
        return {
            "n": n, "n_members": len(members),
            "visual_err_px_mae": round(sum(r["err_px"] for r in rows) / n, 4),
            "visual_err_px_max": round(max(r["err_px"] for r in rows), 4),
            "visual_err_keys_mae": round(sum(r["err_keys"] for r in rows) / n, 3),
            "visual_le1key_rate": round(sum(1 for r in rows if r["le1key"]) / n, 4),
            "key_mae_unclamped": round(sum(abs(r["pred_keys"] - r["true_keys"]) for r in rows) / n, 3),
            "key_dose_exact_clamped15": round(sum(1 for r in rows if abs(clamp_dose(r["pred_keys"]) - clamp_dose(r["true_keys"])) == 0) / n, 4),
            "key_dose_hit1_clamped15": round(sum(1 for r in rows if abs(clamp_dose(r["pred_keys"]) - clamp_dose(r["true_keys"])) <= 1) / n, 4),
            "key_mae_clamped15": round(sum(abs(clamp_dose(r["pred_keys"]) - clamp_dose(r["true_keys"])) for r in rows) / n, 3),
            "rows": rows,
        }

    ensembles = {
        "seed6_tta": ["seed6"],
        "five_12345_tta": ["seed1", "seed2", "seed3", "seed4", "seed5"],
        "five_12346_tta": ["seed1", "seed2", "seed3", "seed4", "seed6"],
        "five_23456_tta": ["seed2", "seed3", "seed4", "seed5", "seed6"],
        "six_012345_tta": ["seed0", "seed1", "seed2", "seed3", "seed4", "seed5"],
        "six_123456_tta": ["seed1", "seed2", "seed3", "seed4", "seed5", "seed6"],
    }
    results = {}
    for name in ["seed60", "seed61", "seed62"]:
        results[name] = {}
        for ens, members in ensembles.items():
            results[name][ens] = evaluate(name, members)
    res = {
        "status": "ok",
        "meta": {
            "note": "M643 weighted-loss (|y|-weighted MSE) seed6 flip-equivariant pixel-shift training + GIMP "
                    "seed60/61/62 offline eval; 387 samples, same M609/M615 protocol except loss weighting "
                    "(w=|y|/mean|y|); no GIMP in training; no collection/tuning",
            "device": str(dev), "params_per_model": n_params, "ensemble_params": ensemble_params,
            "seed6_checkpoint": str(CKPT6.relative_to(ROOT)).replace("\\", "/"),
            "seed6_train_seconds": s6, "seed6_minutes": round(s6 / 60.0, 2),
            "seed6_final_loss": h6[-1]["loss"], "seed6_loss_history": h6,
            "elapsed_seconds": round(time.time() - t_all, 1),
            "n_samples": len(samples), "per_app_samples": per_app,
        },
        "holdout_gimp_seed60_61_62": {
            name: {ens: {kk: vv for kk, vv in v.items() if kk != "rows"} for ens, v in ensd.items()}
            for name, ensd in results.items()
        },
        "rows": {name: {ens: v["rows"] for ens, v in ensd.items()} for name, ensd in results.items()},
        "verdict": "643-ok" if (CKPT6.exists() and all(len(v) == 20 for v in sets.values())) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for name in ["seed60", "seed61", "seed62"]:
        print(f"== {name} ==", flush=True)
        for ens in ensembles:
            v = results[name][ens]
            print(" ", ens, {kk: v[kk] for kk in ["visual_err_px_mae", "visual_err_px_max", "visual_err_keys_mae",
                                                 "visual_le1key_rate", "key_mae_unclamped",
                                                 "key_dose_exact_clamped15", "key_dose_hit1_clamped15",
                                                 "key_mae_clamped15"]}, flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
