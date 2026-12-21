"""M426: cross-category zero-shot generalization probe for the four 127k pixel policies (offline inference).

Prereg: results/paper/M426_PREREG.md
Loads Inkscape v7 (M396), Scribus v1 (M405), Blender v1 (M412), GIMP v1 (M421) checkpoints and evaluates each
policy on 8 real 392x248 screenshots from every category manifest (x_before/target_x ground truth). Reports 4x4
x MAE (native units), normalized x MAE, dose exact/hit+-1 vs within-category baseline. 0 train, 0 collect.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly  # noqa: E402

OUT = ROOT / "results/computer_use/m426_cross_category_generalization.json"
IMG_W, IMG_H = 392, 248

CATEGORIES = [
    {"name": "inkscape_v7_m396",
     "ckpt": "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/policy_single_head_v7_m396.pt",
     "manifest": "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json",
     "step": 2.0, "max_keys": 15, "x_range": 200.0, "unit": "svg_units"},
    {"name": "scribus_v1_m405",
     "ckpt": "artifacts/computer_use/m5v/sprint3_scribus_v1/policy_scribus_v1_m405.pt",
     "manifest": "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json",
     "step": 1.0, "max_keys": 15, "x_range": 204.0, "unit": "pt"},
    {"name": "blender_v1_m412",
     "ckpt": "artifacts/computer_use/m5v/sprint3_blender_v1/policy_blender_v1_m412.pt",
     "manifest": "artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json",
     "step": 1.0, "max_keys": 8, "x_range": 16.0, "unit": "units"},
    {"name": "gimp_v1_m421",
     "ckpt": "artifacts/computer_use/m5v/sprint3_gimp_v1/policy_gimp_v1_m421.pt",
     "manifest": "artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json",
     "step": 1.0, "max_keys": 15, "x_range": 204.0, "unit": "px"},
]


def load_img(path):
    im = Image.open(path).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1)


def gather_samples(manifest_path, n=8):
    man = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    imgs, xbs, txs, pngs = [], [], [], []
    for t in man.get("tasks", []):
        valid = bool(t.get("valid") is True or (
            t.get("reset_ok") and t.get("selection", {}).get("selected")
            and (t.get("success") is True or t.get("reached") is True) and t.get("error") is None))
        if not valid:
            continue
        for st in t.get("steps", []):
            if not st.get("png"):
                continue
            imgs.append(load_img(ROOT / st["png"]))
            xbs.append(float(st["x_before"]))
            txs.append(float(st.get("target_x", t.get("target_x"))))
            pngs.append(st["png"])
            if len(imgs) >= n:
                return torch.stack(imgs), xbs, txs, pngs
    return torch.stack(imgs), xbs, txs, pngs


def dose_for(target_x, pred_x, step, max_keys):
    d = int(round((target_x - pred_x) / step))
    return int(max(-max_keys, min(max_keys, d)))


def main():
    t0 = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    # gather data per target category
    data = {}
    for cat in CATEGORIES:
        imgs, xbs, txs, pngs = gather_samples(ROOT / cat["manifest"], 8)
        data[cat["name"]] = {"imgs": imgs, "x_before": xbs, "target_x": txs, "pngs": pngs}
        print(f"[data] {cat['name']} n={len(xbs)} pngs={pngs[:2]}", flush=True)
    matrix = {}
    within = {}
    for pol in CATEGORIES:
        ck = torch.load(ROOT / pol["ckpt"], map_location="cpu", weights_only=False)
        x_norm = float(ck.get("x_norm", 400.0))
        model = PixelPolicyInkscapeXOnly()
        model.load_state_dict(ck["state_dict"])
        model.eval()
        model.to(dev)
        row = {}
        for tgt in CATEGORIES:
            d = data[tgt["name"]]
            imgs = d["imgs"].to(dev)
            txs = d["target_x"]
            xbs = d["x_before"]
            tf = torch.tensor([[tx / x_norm] for tx in txs], dtype=torch.float32, device=dev)
            with torch.no_grad():
                px = model(imgs, tf)
            preds = [float(v) * x_norm for v in px.cpu().numpy().tolist()]
            x_errs = [abs(p - xb) for p, xb in zip(preds, xbs)]
            true_doses = [dose_for(tx, xb, tgt["step"], tgt["max_keys"]) for tx, xb in zip(txs, xbs)]
            pred_doses = [dose_for(tx, p, pol["step"], pol["max_keys"]) for tx, p in zip(txs, preds)]
            exact = float(np.mean([a == b for a, b in zip(true_doses, pred_doses)]))
            hit1 = float(np.mean([abs(a - b) <= 1 for a, b in zip(true_doses, pred_doses)]))
            mae = float(np.mean(x_errs))
            rec = {
                "n": len(xbs),
                "target_unit": tgt["unit"],
                "x_mae_native_units": round(mae, 4),
                "x_mae_normalized_by_range": round(mae / tgt["x_range"], 4),
                "dose_exact": round(exact, 4),
                "dose_hit1": round(hit1, 4),
                "pred_x_head": [round(p, 3) for p in preds[:4]],
                "x_before_head": xbs[:4],
                "target_x_head": txs[:4],
            }
            row[tgt["name"]] = rec
            if pol["name"] == tgt["name"]:
                within[pol["name"]] = rec
            print(f"[{pol['name']} on {tgt['name']}] mae={rec['x_mae_native_units']} "
                  f"norm={rec['x_mae_normalized_by_range']} exact={rec['dose_exact']} hit1={rec['dose_hit1']}",
                  flush=True)
        matrix[pol["name"]] = row
    # summary stats
    cross_maes = []
    within_maes = []
    for pol in CATEGORIES:
        for tgt in CATEGORIES:
            rec = matrix[pol["name"]][tgt["name"]]
            if pol["name"] == tgt["name"]:
                within_maes.append(rec["x_mae_normalized_by_range"])
            else:
                cross_maes.append(rec["x_mae_normalized_by_range"])
    res = {
        "status": "ok",
        "meta": {"note": "M426 cross-category zero-shot generalization probe: four 127k pixel policies evaluated "
                         "on 8 real 392x248 PNGs from each category manifest; x MAE native/normalized, dose "
                         "exact/hit+-1 vs within-category baseline; offline inference only; 0 train/0 collect",
                 "seconds": round(time.time() - t0, 1), "device": str(dev), "n_per_category": 8},
        "categories": [{"name": c["name"], "step": c["step"], "max_keys": c["max_keys"],
                        "x_range": c["x_range"], "unit": c["unit"], "ckpt": c["ckpt"],
                        "manifest": c["manifest"]} for c in CATEGORIES],
        "matrix": matrix,
        "within_category": within,
        "summary": {
            "within_mean_normalized_mae": round(float(np.mean(within_maes)), 4),
            "cross_mean_normalized_mae": round(float(np.mean(cross_maes)), 4),
            "within_mean_dose_exact": round(float(np.mean([within[c["name"]]["dose_exact"] for c in CATEGORIES])), 4),
            "cross_mean_dose_exact": round(float(np.mean([
                matrix[p["name"]][t["name"]]["dose_exact"]
                for p in CATEGORIES for t in CATEGORIES if p["name"] != t["name"]])), 4),
            "conclusion": "compare cross vs within normalized MAE and dose exact (category-specialized if cross degrades strongly)",
        },
        "verdict": "measurement-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
