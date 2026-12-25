"""M624: Frozen offline evaluation of pre-registered learned configs (triple/five/six/quad TTA)
on the NEW GIMP seed61 eval-only holdout 20 tasks (collected in M623). No training, no collection,
no tuning; GIMP seed61 is evaluation-only. Prereg: results/paper/M624_PREREG.md.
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
    load_model_from, clamp_dose, generic_center, load_pair, SCALE, IMG_W,
    CKPT_SEED0, CKPT1, CKPT2,
)

OUT = ROOT / "results/computer_use/m624_gimp_seed61_eval_frozen_configs.json"
COLL = ROOT / "results/computer_use/m623_gimp_seed61_eval_collection.json"
D = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1"
CKPT3 = D / "policy_phase1_pixelshift_flip_m615_seed3.pt"
CKPT4 = D / "policy_phase1_pixelshift_flip_m615_seed4.pt"
CKPT5 = D / "policy_phase1_pixelshift_flip_m621_seed5.pt"


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    models = {}
    for nm, ck in [("seed0", CKPT_SEED0), ("seed1", CKPT1), ("seed2", CKPT2),
                   ("seed3", CKPT3), ("seed4", CKPT4), ("seed5", CKPT5)]:
        m, n_params = load_model_from(ck, dev)
        models[nm] = m
    print(f"[models] {len(models)} loaded dev={dev} params_per_model={n_params}", flush=True)
    c = json.loads(COLL.read_text(encoding="utf-8"))
    rows_src = [r for r in c["tasks"] if r.get("success") and r.get("pre_png") and r.get("target_template_png")]
    items = []
    for r in rows_src:
        pre = r["pre_png"]
        tpl = r["target_template_png"]
        c_pre = generic_center(pre)
        c_tpl = generic_center(tpl)
        if c_pre is None or c_tpl is None:
            continue
        total_dose = sum(float(s.get("dose") or 0) for s in r.get("steps", []))
        lastp = r.get("last_post_png")
        c_fin = generic_center(lastp) if lastp else None
        if c_fin is None or abs(total_dose) < 1e-9:
            continue
        pkk = abs(c_fin - c_pre) * IMG_W / abs(total_dose)
        if pkk <= 1e-4:
            continue
        items.append({"task": int(r["task"]), "x": load_pair(pre, tpl),
                      "d_true": c_tpl - c_pre, "pkk": float(pkk),
                      "true_keys": float(r["target_x"]) - float(r["start_x"]),
                      "pkk_method": "pre_to_final_center_shift_over_total_dose"})
    n = len(items)
    print(f"[data] n={n} tasks={len(rows_src)}", flush=True)
    preds = {}
    for name, model in models.items():
        plain, tta = [], []
        with torch.no_grad():
            for it in items:
                x = it["x"].unsqueeze(0).to(dev)
                xf = torch.flip(x, dims=[-1])
                plain.append(float(model(x).item()) / SCALE)
                tta.append(0.5 * (float(model(x).item()) - float(model(xf).item())) / SCALE)
        preds[(name, "plain")] = plain
        preds[(name, "tta")] = tta

    def evaluate(keys):
        rows = []
        for i, it in enumerate(items):
            d_pred = float(np.mean([preds[k][i] for k in keys]))
            err_px = abs(d_pred - it["d_true"]) * IMG_W
            err_keys = err_px / it["pkk"]
            pred_keys = d_pred * IMG_W / it["pkk"]
            rows.append({"task": it["task"], "d_true": round(it["d_true"], 6), "d_pred": round(d_pred, 6),
                         "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                         "pred_keys": round(pred_keys, 3), "true_keys": it["true_keys"],
                         "pkk": round(it["pkk"], 5),
                         "le1key": bool(err_keys <= 1.0)})
        return {
            "n": n, "n_members": len(keys),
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

    variants = {}
    variants["triple_012_tta"] = evaluate([("seed0", "tta"), ("seed1", "tta"), ("seed2", "tta")])
    variants["five_01234_tta"] = evaluate([(f"seed{i}", "tta") for i in range(5)])
    variants["five_12345_tta"] = evaluate([(f"seed{i}", "tta") for i in range(1, 6)])
    variants["six_012345_tta"] = evaluate([(f"seed{i}", "tta") for i in range(6)])
    variants["quad_1234_tta"] = evaluate([(f"seed{i}", "tta") for i in range(1, 5)])
    variants["quad_2345_tta"] = evaluate([(f"seed{i}", "tta") for i in range(2, 6)])
    variants["seed5_tta"] = evaluate([("seed5", "tta")])
    pkk_vals = [it["pkk"] for it in items]
    res = {
        "status": "ok",
        "meta": {"note": "M624 frozen offline eval on NEW GIMP seed61 eval-only holdout (M623 collection) of "
                         "pre-registered configs; no training/collection/tuning; px_per_key estimated from M623 "
                         "collection pre->final generic center shift / total dose",
                 "device": str(dev), "params_per_model": n_params,
                 "n_tasks_collected": len(rows_src), "n_evaluated": n,
                 "px_per_key_median": round(float(np.median(pkk_vals)), 5) if pkk_vals else None,
                 "px_per_key_min": round(min(pkk_vals), 5) if pkk_vals else None,
                 "px_per_key_max": round(max(pkk_vals), 5) if pkk_vals else None,
                 "elapsed_seconds": round(time.time() - t_all, 1)},
        "holdout_gimp_seed61_variants": variants,
        "verdict": "624-ok" if n >= 15 else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in variants.items():
        print(f"[{k}]", json.dumps({kk: vv for kk, vv in v.items() if kk != "rows"}, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
