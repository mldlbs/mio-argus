"""M615: Route A learned-policy push. Train 2 new flip-equivariant seeds (seed3/4) with same M609 protocol
on 387 samples; combine with existing seed0/1/2 for 5-seed ensemble + flip TTA (68.5M params <1e8). Evaluate
GIMP holdout 20 tasks offline with M609/M610 metrics + 4-seed/5-seed variants. Prereg: M615_PREREG.md.
2 train runs (~35min), 0 collect, no app launches.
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

OUT = ROOT / "results/computer_use/m615_five_seed_flip_ensemble_policy.json"
CKPT3 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m615_seed3.pt"
CKPT4 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m615_seed4.pt"


def pred_raw_tta(model, x, dev):
    with torch.no_grad():
        xb = x.unsqueeze(0).to(dev)
        xf = torch.flip(xb, dims=[-1])
        out = 0.5 * (float(model(xb).item()) - float(model(xf).item()))
    return out / SCALE


def main():
    t_all = time.time()
    samples, per_app = build_combined_samples()
    assert len(samples) == 387, len(samples)
    assert not any("gimp" in json.dumps(s).lower() for s in samples)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    xs = torch.stack([load_pair(s["current_png"], s["target_png"]) for s in samples]).to(dev)
    ys = torch.tensor([s["d_norm"] * SCALE for s in samples], dtype=torch.float32)
    print(f"[data] n={len(samples)} per_app={per_app} dev={dev}", flush=True)
    model3, n_params, s3, h3 = train_flip(3, xs, ys, dev, CKPT3, use_flip=True)
    model4, _, s4, h4 = train_flip(4, xs, ys, dev, CKPT4, use_flip=True)
    m0, _ = load_model_from(CKPT_SEED0, dev)
    m1, _ = load_model_from(CKPT1, dev)
    m2, _ = load_model_from(CKPT2, dev)
    models = {"seed0": m0, "seed1": m1, "seed2": m2, "seed3": model3, "seed4": model4}
    ensemble_params = n_params * 5
    assert ensemble_params < 1e8, ensemble_params

    # GIMP holdout items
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

    # Per-model plain/TTA predictions on GIMP holdout (eval-only)
    preds = {}
    for name, model in models.items():
        plain, tta = [], []
        with torch.no_grad():
            for it in items:
                x = it["x"].unsqueeze(0).to(dev)
                xf = torch.flip(x, dims=[-1])
                out = float(model(x).item()) / SCALE
                out_tta = 0.5 * (float(model(x).item()) - float(model(xf).item())) / SCALE
                plain.append(out)
                tta.append(out_tta)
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
    for nm in ["seed3", "seed4"]:
        variants[f"{nm}_plain"] = evaluate([(nm, "plain")])
        variants[f"{nm}_tta"] = evaluate([(nm, "tta")])
    variants["triple_012_tta"] = evaluate([("seed0", "tta"), ("seed1", "tta"), ("seed2", "tta")])
    variants["quad_0123_tta"] = evaluate([("seed0", "tta"), ("seed1", "tta"), ("seed2", "tta"), ("seed3", "tta")])
    variants["quad_0124_tta"] = evaluate([("seed0", "tta"), ("seed1", "tta"), ("seed2", "tta"), ("seed4", "tta")])
    variants["quad_1234_tta"] = evaluate([("seed1", "tta"), ("seed2", "tta"), ("seed3", "tta"), ("seed4", "tta")])
    variants["five_01234_tta"] = evaluate([(f"seed{i}", "tta") for i in range(5)])

    # train app eval for 5-seed TTA
    train_eval = {}
    for src in SOURCES:
        app = src["app"]
        step = float(src["step"])
        pkk = float(src["px_per_key"])
        rows = [s for s in samples if s["app"] == app]
        pe = []
        for s in rows:
            x = load_pair(s["current_png"], s["target_png"]).to(dev)
            xf = torch.flip(x, dims=[-1])
            vals = []
            with torch.no_grad():
                for model in models.values():
                    vals.append(0.5 * (float(model(x.unsqueeze(0)).item()) - float(model(xf.unsqueeze(0)).item())) / SCALE)
            d_pred = float(np.mean(vals))
            err_px = abs(d_pred - float(s["d_norm"])) * IMG_W
            true_keys = (s["target_x"] - s["x_cur"]) / step
            pred_keys = d_pred * IMG_W / pkk
            pe.append({"err_px": err_px, "err_keys": err_px / pkk,
                       "clamp": abs(clamp_dose(pred_keys) - clamp_dose(true_keys)), "le1": err_px / pkk <= 1.0})
        na = len(rows)
        train_eval[app] = {
            "n_samples": na,
            "visual_err_px_mae": round(sum(v["err_px"] for v in pe) / na, 4),
            "visual_err_keys_mae": round(sum(v["err_keys"] for v in pe) / na, 3),
            "visual_le1key_rate": round(sum(1 for v in pe if v["le1"]) / na, 4),
            "key_mae_clamped15": round(sum(v["clamp"] for v in pe) / na, 3),
        }

    res = {
        "status": "ok",
        "meta": {"note": "M615 Route A: train seed3/4 flip-equivariant augmented pixel-shift seeds (same M609 "
                         "protocol, 387 samples, GIMP never in training); combine with existing seed0/1/2 for 5-seed "
                         "ensemble + flip TTA (5x13.7M=68.5M <1e8); GIMP holdout 20 tasks offline eval-only; 2 train "
                         "runs, 0 collect",
                 "device": str(dev), "params_per_model": n_params, "ensemble_params": ensemble_params,
                 "seed3_checkpoint": str(CKPT3.relative_to(ROOT)).replace("\\", "/"),
                 "seed4_checkpoint": str(CKPT4.relative_to(ROOT)).replace("\\", "/"),
                 "seed3_train_seconds": s3, "seed4_train_seconds": s4,
                 "seed3_minutes": round(s3 / 60.0, 2), "seed4_minutes": round(s4 / 60.0, 2),
                 "elapsed_seconds": round(time.time() - t_all, 1),
                 "seed3_final_loss": h3[-1]["loss"], "seed4_final_loss": h4[-1]["loss"],
                 "seed3_loss_history": h3, "seed4_loss_history": h4,
                 "n_samples": len(samples), "per_app_samples": per_app},
        "holdout_gimp_variants": variants,
        "train_apps_five_tta_eval": train_eval,
        "verdict": "615-ok" if (CKPT3.exists() and CKPT4.exists() and n == 20) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in variants.items():
        print(f"[{k}]", json.dumps({kk: vv for kk, vv in v.items() if kk != "rows"}, ensure_ascii=False), flush=True)
    print("[train five_tta]", json.dumps(train_eval, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
