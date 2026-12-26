"""M640: blocking-instrument offline residual-bias diagnostic on three GIMP offline sets
(seed60/61/62) for existing checkpoints. No training, no collection, no tuning.
Prereg: results/paper/M640_PREREG.md.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m609_equivariant_ensemble_policy import (  # noqa: E402
    load_model_from, SCALE, IMG_W, CKPT_SEED0, CKPT1, CKPT2,
)
from m636_translation_tta_study import load_set, CKPT3, CKPT4, CKPT5  # noqa: E402

OUT = ROOT / "results/computer_use/m640_residual_bias_diagnostic.json"


def stats_block(rows):
    n = len(rows)
    if n == 0:
        return {"n": 0}
    err_px = [r["err_px"] for r in rows]
    err_keys = [r["err_keys"] for r in rows]
    signed = [r["d_pred"] - r["d_true"] for r in rows]
    ratios = [r["d_pred"] / r["d_true"] for r in rows if abs(r["d_true"]) > 0.01]
    amp = [abs(r["d_pred"]) / abs(r["d_true"]) for r in rows if abs(r["d_true"]) > 0.01]
    true_k = [r["true_keys"] for r in rows]
    pred_k = [r["pred_keys"] for r in rows]
    dts = [r["d_true"] for r in rows if abs(r["d_true"]) > 0.01]
    dps = [r["d_pred"] for r in rows if abs(r["d_true"]) > 0.01]
    out = {
        "n": n,
        "visual_err_px_mae": round(float(np.mean(err_px)), 4),
        "visual_err_keys_mae": round(float(np.mean(err_keys)), 3),
        "visual_le1key_rate": round(sum(1 for r in rows if r["le1key"]) / n, 4),
        "signed_error_mean": round(float(np.mean(signed)), 6),
        "signed_error_median": round(float(np.median(signed)), 6),
        "amp_ratio_mean": round(float(np.mean(amp)), 4) if amp else None,
        "amp_ratio_median": round(float(np.median(amp)), 4) if amp else None,
        "signed_ratio_mean": round(float(np.mean(ratios)), 4) if ratios else None,
        "signed_ratio_median": round(float(np.median(ratios)), 4) if ratios else None,
        "key_bias_mean": round(float(np.mean([p - t for p, t in zip(pred_k, true_k)])), 3),
        "key_bias_median": round(float(np.median([p - t for p, t in zip(pred_k, true_k)])), 3),
    }
    if len(dts) >= 3:
        x = np.array(dts, dtype=float)
        y = np.array(dps, dtype=float)
        corr = float(np.corrcoef(x, y)[0, 1]) if x.std() > 0 and y.std() > 0 else None
        slope = float(np.cov(x, y)[0, 1] / np.var(x)) if np.var(x) > 0 else None
        out["corr_dpred_dtrue"] = None if corr is None else round(corr, 4)
        out["slope_dpred_on_dtrue"] = None if slope is None else round(slope, 4)
    return out


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    models = {}
    n_params = None
    for nm, ck in [("seed0", CKPT_SEED0), ("seed1", CKPT1), ("seed2", CKPT2),
                   ("seed3", CKPT3), ("seed4", CKPT4), ("seed5", CKPT5)]:
        m, n_params = load_model_from(ck, dev)
        models[nm] = m
    print(f"[models] {len(models)} loaded dev={dev} params={n_params}", flush=True)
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
        print(f"[pred {name}] done {round(time.time()-t_all,1)}s", flush=True)

    ensembles = {
        "five_12345": ["seed1", "seed2", "seed3", "seed4", "seed5"],
        "six_012345": ["seed0", "seed1", "seed2", "seed3", "seed4", "seed5"],
        "single_seed5": ["seed5"],
    }
    all_rows = {}
    for ens, members in ensembles.items():
        all_rows[ens] = []
        for name, items in sets.items():
            for i, it in enumerate(items):
                d_pred = float(np.mean([preds[name][m][i] for m in members]))
                err_px = abs(d_pred - it["d_true"]) * IMG_W
                err_keys = err_px / it["pkk"]
                pred_keys = d_pred * IMG_W / it["pkk"]
                all_rows[ens].append({
                    "set": name, "task": it["task"], "d_true": it["d_true"], "d_pred": d_pred,
                    "err_px": err_px, "err_keys": err_keys,
                    "pred_keys": pred_keys, "true_keys": it["true_keys"],
                    "le1key": bool(err_keys <= 1.0),
                })

    report = {}
    for ens, rows in all_rows.items():
        boundary = [r for r in rows if r["err_keys"] <= 3.0]
        far = [r for r in rows if r["err_keys"] > 3.0]
        strata = {
            "small_true_keys_le5": [r for r in rows if abs(r["true_keys"]) <= 5],
            "medium_true_keys_5_12": [r for r in rows if 5 < abs(r["true_keys"]) <= 12],
            "large_true_keys_gt12": [r for r in rows if abs(r["true_keys"]) > 12],
        }
        report[ens] = {
            "overall_all_sets": stats_block(rows),
            "per_set": {name: stats_block([r for r in rows if r["set"] == name])
                        for name in ["seed60", "seed61", "seed62"]},
            "boundary_err_keys_le3": stats_block(boundary),
            "far_err_keys_gt3": stats_block(far),
            "strata_abs_true_keys": {k: stats_block(v) for k, v in strata.items()},
        }
    res = {
        "status": "ok",
        "meta": {
            "note": "M640 blocking-instrument offline residual-bias diagnostic: 6 checkpoints x three GIMP "
                    "offline sets (seed60/61/62, 20 tasks each); per-task flip-TTA predictions; signed error, "
                    "amplitude/signed ratio, corr/slope for |d_true|>0.01, boundary region |err_keys|<=3, strata "
                    "by |true_keys| (<=5 / 6-12 / >12); no training/collection/tuning/selection",
            "device": str(dev), "params_per_model": n_params,
            "elapsed_seconds": round(time.time() - t_all, 1),
        },
        "report": report,
        "verdict": "640-ok" if all(len(v) == 20 for v in sets.values()) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for ens in ensembles:
        print(f"== {ens} ==", flush=True)
        r = report[ens]
        print(" overall", r["overall_all_sets"], flush=True)
        for k, v in r["per_set"].items():
            print("  set", k, v, flush=True)
        print(" boundary", r["boundary_err_keys_le3"], flush=True)
        for k, v in r["strata_abs_true_keys"].items():
            print("  stratum", k, v, flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
