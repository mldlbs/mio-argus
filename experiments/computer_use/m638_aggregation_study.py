"""M638: offline aggregation-method study (mean vs median vs trimmed mean) of flip-TTA
member predictions for existing checkpoints on three GIMP offline sets (seed60/61/62).
No training, no collection, no tuning. Prereg: results/paper/M638_PREREG.md.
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
    load_model_from, clamp_dose, SCALE, IMG_W,
    CKPT_SEED0, CKPT1, CKPT2,
)
from m636_translation_tta_study import load_set, CKPT3, CKPT4, CKPT5  # noqa: E402

OUT = ROOT / "results/computer_use/m638_aggregation_study.json"


def trimmed(vals):
    s = sorted(float(v) for v in vals)
    if len(s) <= 2:
        return float(np.mean(s))
    return float(np.mean(s[1:-1]))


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

    def evaluate(name, members, agg):
        items = sets[name]
        rows = []
        for i, it in enumerate(items):
            vals = [preds[name][m][i] for m in members]
            if agg == "mean":
                d_pred = float(np.mean(vals))
            elif agg == "median":
                d_pred = float(np.median(vals))
            elif agg == "trimmed_mean":
                d_pred = trimmed(vals)
            else:
                raise ValueError(agg)
            err_px = abs(d_pred - it["d_true"]) * IMG_W
            err_keys = err_px / it["pkk"]
            pred_keys = d_pred * IMG_W / it["pkk"]
            rows.append({"task": it["task"], "d_true": round(it["d_true"], 6), "d_pred": round(d_pred, 6),
                         "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                         "pred_keys": round(pred_keys, 3), "true_keys": it["true_keys"],
                         "pkk": round(it["pkk"], 5), "le1key": bool(err_keys <= 1.0)})
        n = len(rows)
        return {
            "n": n, "n_members": len(members), "aggregation": agg,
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
        "five_12345": ["seed1", "seed2", "seed3", "seed4", "seed5"],
        "six_012345": ["seed0", "seed1", "seed2", "seed3", "seed4", "seed5"],
        "five_01234": ["seed0", "seed1", "seed2", "seed3", "seed4"],
        "triple_012": ["seed0", "seed1", "seed2"],
    }
    aggs = ["mean", "median", "trimmed_mean"]
    results = {}
    deltas = {}
    for name in ["seed60", "seed61", "seed62"]:
        results[name] = {}
        deltas[name] = {}
        for ens, members in ensembles.items():
            results[name][ens] = {}
            for agg in aggs:
                results[name][ens][agg] = evaluate(name, members, agg)
            base = results[name][ens]["mean"]
            deltas[name][ens] = {}
            for agg in ["median", "trimmed_mean"]:
                v = results[name][ens][agg]
                deltas[name][ens][agg] = {
                    "d_px_mae": round(v["visual_err_px_mae"] - base["visual_err_px_mae"], 4),
                    "d_keys_mae": round(v["visual_err_keys_mae"] - base["visual_err_keys_mae"], 3),
                    "d_le1key": round(v["visual_le1key_rate"] - base["visual_le1key_rate"], 4),
                    "d_clamp_mae": round(v["key_mae_clamped15"] - base["key_mae_clamped15"], 3),
                    "d_hit1": round(v["key_dose_hit1_clamped15"] - base["key_dose_hit1_clamped15"], 4),
                }
    res = {
        "status": "ok",
        "meta": {
            "note": "M638 offline aggregation-method study: 6 checkpoints x three GIMP offline sets "
                    "(seed60/61/62, 20 tasks each); per-member flip-TTA prediction (shift0); aggregation mean vs "
                    "median vs trimmed_mean (drop high/low then mean remaining); no training/collection/tuning",
            "device": str(dev), "params_per_model": n_params, "aggregations": aggs,
            "set_n": {k: len(v) for k, v in sets.items()},
            "elapsed_seconds": round(time.time() - t_all, 1),
        },
        "deltas_vs_mean": deltas,
        "results": {name: {ens: {agg: {kk: vv for kk, vv in v.items() if kk != "rows"}
                                  for agg, v in aggs_d.items()}
                           for ens, aggs_d in ensd.items()}
                    for name, ensd in results.items()},
        "rows": {name: {ens: {agg: v["rows"] for agg, v in aggs_d.items()} for ens, aggs_d in ensd.items()}
                 for name, ensd in results.items()},
        "verdict": "638-ok" if all(len(v) == 20 for v in sets.values()) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for name in ["seed60", "seed61", "seed62"]:
        print(f"== {name} ==", flush=True)
        for ens in ensembles:
            print(f"[{ens}]", flush=True)
            for agg in aggs:
                v = results[name][ens][agg]
                print("  ", agg, {kk: v[kk] for kk in ["visual_err_px_mae", "visual_err_px_max",
                                                     "visual_err_keys_mae", "visual_le1key_rate",
                                                     "key_dose_exact_clamped15", "key_dose_hit1_clamped15",
                                                     "key_mae_clamped15"]}, flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
