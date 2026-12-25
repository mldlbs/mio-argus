"""M621: Route A continue: train seed5 flip-equivariant pixel-shift seed (same M609/M615 protocol) and
evaluate 6-seed ensemble + flip TTA (6x13.7M=82.2M <1e8) on GIMP holdout 20 tasks offline.
Prereg: results/paper/M621_PREREG.md. 1 train run (~12min), 0 collect, no app launches.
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
    train_flip, load_model_from, clamp_dose, build_combined_samples, load_pair, generic_center,
    GIMP_JSON, M565_JSON, SOURCES, SCALE, IMG_W, CKPT_SEED0, CKPT1, CKPT2,
)

OUT = ROOT / "results/computer_use/m621_six_seed_flip_ensemble_policy.json"
D = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1"
CKPT3 = D / "policy_phase1_pixelshift_flip_m615_seed3.pt"
CKPT4 = D / "policy_phase1_pixelshift_flip_m615_seed4.pt"
CKPT5 = D / "policy_phase1_pixelshift_flip_m621_seed5.pt"


def main():
    t_all = time.time()
    samples, per_app = build_combined_samples()
    assert len(samples) == 387, len(samples)
    assert not any("gimp" in json.dumps(s).lower() for s in samples)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    xs = torch.stack([load_pair(s["current_png"], s["target_png"]) for s in samples]).to(dev)
    ys = torch.tensor([s["d_norm"] * SCALE for s in samples], dtype=torch.float32)
    print(f"[data] n={len(samples)} per_app={per_app} dev={dev}", flush=True)
    model5, n_params, s5, h5 = train_flip(5, xs, ys, dev, CKPT5, use_flip=True)
    models = {}
    for nm, ck in [("seed0", CKPT_SEED0), ("seed1", CKPT1), ("seed2", CKPT2), ("seed3", CKPT3), ("seed4", CKPT4)]:
        m, _ = load_model_from(ck, dev)
        models[nm] = m
    models["seed5"] = model5
    ensemble_params = n_params * 6
    assert ensemble_params < 1e8, ensemble_params

    g = json.loads(GIMP_JSON.read_text(encoding="utf-8"))
    m565 = json.loads(M565_JSON.read_text(encoding="utf-8"))
    pkk_g = {int(t["task"]): float(t["px_per_key"]) for t in m565["tasks"] if t.get("px_per_key")}
    items = []
    for r in g["tasks"]:
        if not r.get("success"):
            continue
        tid = int(r["task"])
        c_pre = generic_center(r["pre_png"])
        c_tpl = generic_center(r["target_template_png"])
        if c_pre is None or c_tpl is None:
            continue
        items.append({"task": tid, "x": load_pair(r["pre_png"], r["target_template_png"]),
                      "d_true": c_tpl - c_pre, "pkk": pkk_g.get(tid, 0.202),
                      "true_keys": float(r["target_x"]) - float(r["start_x"])})
    n = len(items)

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
                         "abs_key_err_raw": round(abs(pred_keys - it["true_keys"]), 3),
                         "abs_key_err_clamped": abs(clamp_dose(pred_keys) - clamp_dose(it["true_keys"])),
                         "le1key": bool(err_keys <= 1.0)})
        return {
            "n": n, "n_members": len(keys), "n_forward_passes_per_task": 2 * len(keys),
            "visual_err_px_mae": round(sum(r["err_px"] for r in rows) / n, 4),
            "visual_err_px_max": round(max(r["err_px"] for r in rows), 4),
            "visual_err_keys_mae": round(sum(r["err_keys"] for r in rows) / n, 3),
            "visual_le1key_rate": round(sum(1 for r in rows if r["le1key"]) / n, 4),
            "key_mae_unclamped": round(sum(r["abs_key_err_raw"] for r in rows) / n, 3),
            "key_dose_exact_clamped15": round(sum(1 for r in rows if r["abs_key_err_clamped"] == 0) / n, 4),
            "key_dose_hit1_clamped15": round(sum(1 for r in rows if r["abs_key_err_clamped"] <= 1) / n, 4),
            "key_mae_clamped15": round(sum(r["abs_key_err_clamped"] for r in rows) / n, 3),
            "zero_dose_baseline_mae_clamped15": round(sum(abs(clamp_dose(r["true_keys"])) for r in rows) / n, 3),
            "rows": rows,
        }

    variants = {}
    variants["seed5_plain"] = evaluate([("seed5", "plain")])
    variants["seed5_tta"] = evaluate([("seed5", "tta")])
    variants["five_01234_tta"] = evaluate([(f"seed{i}", "tta") for i in range(5)])
    variants["five_12345_tta"] = evaluate([(f"seed{i}", "tta") for i in range(1, 6)])
    variants["six_012345_tta"] = evaluate([(f"seed{i}", "tta") for i in range(6)])
    variants["quad_1234_tta"] = evaluate([(f"seed{i}", "tta") for i in range(1, 5)])
    variants["quad_2345_tta"] = evaluate([(f"seed{i}", "tta") for i in range(2, 6)])
    variants["quad_0125_tta"] = evaluate([("seed0", "tta"), ("seed1", "tta"), ("seed2", "tta"), ("seed5", "tta")])
    res = {
        "status": "ok",
        "meta": {"note": "M621 Route A: train seed5 flip-equivariant pixel-shift seed (same M609/M615 protocol, 387 "
                         "samples, GIMP never in training); evaluate 5/6-seed and quad TTA ensembles on GIMP holdout 20 "
                         "tasks offline; 6x13.7M=82.2M <1e8; 1 train run, 0 collect",
                 "device": str(dev), "params_per_model": n_params, "ensemble_params": ensemble_params,
                 "seed5_checkpoint": str(CKPT5.relative_to(ROOT)).replace("\\", "/"),
                 "seed5_train_seconds": s5, "seed5_minutes": round(s5 / 60.0, 2),
                 "elapsed_seconds": round(time.time() - t_all, 1),
                 "seed5_final_loss": h5[-1]["loss"], "seed5_loss_history": h5,
                 "n_samples": len(samples), "per_app_samples": per_app},
        "holdout_gimp_variants": variants,
        "verdict": "621-ok" if (CKPT5.exists() and n == 20) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in variants.items():
        print(f"[{k}]", json.dumps({kk: vv for kk, vv in v.items() if kk != "rows"}, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
