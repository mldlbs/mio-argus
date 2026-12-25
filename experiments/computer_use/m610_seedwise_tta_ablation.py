"""M610: read-only seed-wise TTA / pairwise ensemble ablation for M609 checkpoints on GIMP holdout 20 tasks.
Uses existing checkpoints only; 0 training, 0 collection, no app launches. Prereg: results/paper/M610_PREREG.md.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m552_phase1_train_prep import build_model, IMG_W, MAX_DOSE  # noqa: E402
from m574_option_a_retrain_seed62 import load_pair, generic_center, GIMP_JSON, M565_JSON, SCALE  # noqa: E402

OUT = ROOT / "results/computer_use/m610_seedwise_tta_ablation.json"
CKPTS = {
    "seed0": ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_seed62_m574.pt",
    "seed1": ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m609_seed1.pt",
    "seed2": ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m609_seed2.pt",
}


def clamp_dose(v):
    return int(max(-MAX_DOSE, min(MAX_DOSE, int(round(v)))))


def load_model(path, dev):
    model, n = build_model()
    ck = torch.load(str(path), map_location="cpu", weights_only=False)
    model.load_state_dict(ck["state_dict"])
    model.to(dev).eval()
    return model, n


def pred(model, x, dev, tta=False):
    with torch.no_grad():
        xb = x.unsqueeze(0).to(dev)
        out = float(model(xb).item())
        if tta:
            xf = torch.flip(xb, dims=[-1])
            out = 0.5 * (out - float(model(xf).item()))
    return out / SCALE


def main():
    t0 = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    models = {}
    params = {}
    for name, path in CKPTS.items():
        m, n = load_model(path, dev)
        models[name] = m
        params[name] = n
        print(f"[loaded] {name} params={n}", flush=True)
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

    # Precompute per-model plain/TTA predictions on GIMP holdout (eval-only)
    preds = {}
    for name in CKPTS:
        preds[(name, "plain")] = [pred(models[name], it["x"], dev, False) for it in items]
        preds[(name, "tta")] = [pred(models[name], it["x"], dev, True) for it in items]

    def evaluate(keys):
        # keys: list of (model_name, mode) averaged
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
            "n": n,
            "n_members": len(keys), "n_forward_passes_per_task": 2 * len(keys),
            "visual_err_px_mae": round(sum(r["err_px"] for r in rows) / n, 4),
            "visual_err_px_max": round(max(r["err_px"] for r in rows), 4),
            "visual_err_keys_mae": round(sum(r["err_keys"] for r in rows) / n, 3),
            "visual_le1key_rate": round(sum(1 for r in rows if r["le1key"]) / n, 4),
            "key_mae_unclamped": round(sum(r["abs_key_err_raw"] for r in rows) / n, 3),
            "key_dose_exact_clamped15": round(sum(1 for r in rows if r["abs_key_err_clamped"] == 0) / n, 4),
            "key_dose_hit1_clamped15": round(sum(1 for r in rows if r["abs_key_err_clamped"] <= 1) / n, 4),
            "key_mae_clamped15": round(sum(r["abs_key_err_clamped"] for r in rows) / n, 3),
            "rows": rows,
        }

    variants = {}
    # singles plain and TTA
    for name in ["seed0", "seed1", "seed2"]:
        variants[f"{name}_plain"] = evaluate([(name, "plain")])
        variants[f"{name}_tta"] = evaluate([(name, "tta")])
    # pairwise TTA
    variants["pair_seed0_seed1_tta"] = evaluate([("seed0", "tta"), ("seed1", "tta")])
    variants["pair_seed0_seed2_tta"] = evaluate([("seed0", "tta"), ("seed2", "tta")])
    variants["pair_seed1_seed2_tta"] = evaluate([("seed1", "tta"), ("seed2", "tta")])
    # 3-seed TTA (M609 main config; expected reproduce 0.556px)
    variants["triple_tta"] = evaluate([("seed0", "tta"), ("seed1", "tta"), ("seed2", "tta")])
    # mechanism controls
    variants["seed0_plain_seed1_tta_seed2_tta"] = evaluate([("seed0", "plain"), ("seed1", "tta"), ("seed2", "tta")])
    variants["seed0_plain_seed2_tta"] = evaluate([("seed0", "plain"), ("seed2", "tta")])

    summary = {k: {kk: vv for kk, vv in v.items() if kk != "rows"} for k, v in variants.items()}
    repro = None
    if "triple_tta" in variants:
        repro = {"triple_tta_visual_px_mae": variants["triple_tta"]["visual_err_px_mae"],
                 "m609_reported_visual_px_mae": 0.5563,
                 "match_within_0.002": bool(abs(variants["triple_tta"]["visual_err_px_mae"] - 0.5563) <= 0.002)}
    res = {"status": "ok",
           "meta": {"note": "M610 read-only seed-wise TTA / pairwise ensemble ablation for M609 checkpoints on GIMP "
                            "holdout 20 tasks; eval-only no GIMP tuning; 0 train/0 collect",
                    "params_per_model": params, "device": str(dev),
                    "seconds": round(time.time() - t0, 2)},
           "reproducibility": repro,
           "summary": summary,
           "rows": {k: v["rows"] for k, v in variants.items()},
           "verdict": "610-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"repro": repro, "summary": summary}, ensure_ascii=False, indent=1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
