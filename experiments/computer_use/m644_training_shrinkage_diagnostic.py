"""M644: blocking-instrument training-domain shrinkage diagnostic + train-only scalar gain
calibration test (calibration estimated ONLY from the 387 training-app samples, never from GIMP).
0 train, 0 collect, no tuning. Prereg: results/paper/M644_PREREG.md.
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
    build_combined_samples, load_pair, load_model_from, clamp_dose, SCALE, IMG_W,
    CKPT_SEED0, CKPT1, CKPT2,
)
from m636_translation_tta_study import load_set, CKPT3, CKPT4, CKPT5  # noqa: E402

OUT = ROOT / "results/computer_use/m644_training_shrinkage_diagnostic.json"


def ratio_stats(true_vals, pred_vals):
    t = np.asarray(true_vals, dtype=float)
    p = np.asarray(pred_vals, dtype=float)
    mask = np.abs(t) > 0.01
    tm, pm = t[mask], p[mask]
    amp = np.abs(pm) / np.abs(tm) if mask.any() else np.array([])
    sratio = pm / tm if mask.any() else np.array([])
    out = {
        "n": int(len(t)), "n_abs_true_gt_001": int(mask.sum()),
        "signed_err_mean": round(float(np.mean(p - t)), 6),
        "signed_err_median": round(float(np.median(p - t)), 6),
        "amp_ratio_mean": round(float(np.mean(amp)), 4) if len(amp) else None,
        "amp_ratio_median": round(float(np.median(amp)), 4) if len(amp) else None,
        "signed_ratio_mean": round(float(np.mean(sratio)), 4) if len(sratio) else None,
        "signed_ratio_median": round(float(np.median(sratio)), 4) if len(sratio) else None,
        "abs_err_mean_norm": round(float(np.mean(np.abs(p - t))), 6),
    }
    if mask.sum() >= 3 and np.std(tm) > 0 and np.std(pm) > 0:
        out["corr"] = round(float(np.corrcoef(tm, pm)[0, 1]), 4)
        out["slope"] = round(float(np.cov(tm, pm)[0, 1] / np.var(tm)), 4)
        out["g_ls"] = round(float(np.sum(tm * pm) / max(1e-12, np.sum(pm * pm))), 4)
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

    samples, per_app = build_combined_samples()
    assert len(samples) == 387, len(samples)
    assert not any("gimp" in json.dumps(s).lower() for s in samples)
    print(f"[train] n={len(samples)} per_app={per_app}", flush=True)
    xtr = torch.stack([load_pair(s["current_png"], s["target_png"]) for s in samples])
    ytr = np.array([float(s["d_norm"]) for s in samples], dtype=float)
    train_preds = {}
    for nm, model in models.items():
        vals = []
        with torch.no_grad():
            for i in range(len(samples)):
                x = xtr[i].unsqueeze(0).to(dev)
                xf = torch.flip(x, dims=[-1])
                vals.append(0.5 * (float(model(x).item()) - float(model(xf).item())) / SCALE)
        train_preds[nm] = np.array(vals)
    print(f"[train preds] done {round(time.time()-t_all,1)}s", flush=True)

    ensembles = {
        "five_12345": ["seed1", "seed2", "seed3", "seed4", "seed5"],
        "six_012345": ["seed0", "seed1", "seed2", "seed3", "seed4", "seed5"],
        "single_seed5": ["seed5"],
    }
    train_diag = {}
    for ens, members in ensembles.items():
        p = np.mean([train_preds[m] for m in members], axis=0)
        d = {"overall": ratio_stats(ytr, p)}
        for app in sorted(set(s["app"] for s in samples)):
            idx = [i for i, s in enumerate(samples) if s["app"] == app]
            d[app] = ratio_stats(ytr[idx], p[idx])
        train_diag[ens] = d
    print("[train diag five_12345]", json.dumps(train_diag["five_12345"], ensure_ascii=False), flush=True)

    # train-only scalar gain for five_12345: g_ls = sum(y*p)/sum(p^2) on |y|>0.01 (train samples only)
    p_five_tr = np.mean([train_preds[m] for m in ensembles["five_12345"]], axis=0)
    mask = np.abs(ytr) > 0.01
    g_ls = float(np.sum(ytr[mask] * p_five_tr[mask]) / max(1e-12, np.sum(p_five_tr[mask] ** 2)))
    g_amp = float(np.mean(np.abs(ytr[mask])) / np.mean(np.abs(p_five_tr[mask])))
    print(f"[train-only gain] g_ls={g_ls:.4f} g_amp={g_amp:.4f}", flush=True)

    # GIMP offline sets (same data construction as M624/M633/M636)
    sets = {name: load_set(name) for name in ["seed60", "seed61", "seed62"]}
    gimp_preds = {}
    for name, items in sets.items():
        vals = []
        with torch.no_grad():
            for it in items:
                p_members = []
                x = it["x"].unsqueeze(0).to(dev)
                xf = torch.flip(x, dims=[-1])
                for m in ensembles["five_12345"]:
                    p_members.append(0.5 * (float(models[m](x).item()) - float(models[m](xf).item())) / SCALE)
                vals.append(float(np.mean(p_members)))
        gimp_preds[name] = vals

    def evaluate(name, gain):
        items = sets[name]
        rows = []
        for i, it in enumerate(items):
            d_pred = gimp_preds[name][i] * gain
            err_px = abs(d_pred - it["d_true"]) * IMG_W
            err_keys = err_px / it["pkk"]
            pred_keys = d_pred * IMG_W / it["pkk"]
            rows.append({"task": it["task"], "d_true": round(it["d_true"], 6), "d_pred": round(d_pred, 6),
                         "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                         "pred_keys": round(pred_keys, 3), "true_keys": it["true_keys"],
                         "pkk": round(it["pkk"], 5), "le1key": bool(err_keys <= 1.0)})
        n = len(rows)
        return {
            "n": n, "gain": round(gain, 4),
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

    gimp_eval = {}
    for name in ["seed60", "seed61", "seed62"]:
        gimp_eval[name] = {
            "baseline_gain1": evaluate(name, 1.0),
            "train_gain_ls": evaluate(name, g_ls),
            "train_gain_amp": evaluate(name, g_amp),
        }
    res = {
        "status": "ok",
        "meta": {
            "note": "M644 blocking-instrument: training-domain (387 non-GIMP samples) shrinkage diagnostic for "
                    "five_12345/six/seed5 + train-only scalar gain calibration (g_ls, g_amp estimated ONLY on "
                    "training samples, never GIMP) applied to GIMP seed60/61/62 offline sets; 0 train/0 collect",
            "device": str(dev), "params_per_model": n_params,
            "per_app": per_app, "g_ls": round(g_ls, 5), "g_amp": round(g_amp, 5),
            "elapsed_seconds": round(time.time() - t_all, 1),
        },
        "train_domain_diagnostic": train_diag,
        "gimp_offline_eval": {
            name: {k: {kk: vv for kk, vv in v.items() if kk != "rows"} for k, v in d.items()}
            for name, d in gimp_eval.items()
        },
        "verdict": "644-ok" if all(len(v) == 20 for v in sets.values()) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for ens, d in train_diag.items():
        print(f"[train {ens}] overall={d['overall']}", flush=True)
    for name in ["seed60", "seed61", "seed62"]:
        print(f"== {name} ==", flush=True)
        for k, v in gimp_eval[name].items():
            print(" ", k, {kk: v[kk] for kk in ["gain", "visual_err_px_mae", "visual_err_px_max",
                                               "visual_err_keys_mae", "visual_le1key_rate",
                                               "key_dose_hit1_clamped15", "key_mae_clamped15"]}, flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
