"""M517: read-only cross-category zero-shot probe of four best Scribus/Inkscape/Blender/GIMP checkpoints
on existing holdout PNG steps of each category. Prereg: results/paper/M517_PREREG.md. 0 train, 0 collect.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import torch  # noqa: E402
from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly, load_img  # noqa: E402

OUT = ROOT / "results/computer_use/m517_cross_category_zero_shot.json"
CATS = [
    {"name": "inkscape_v7", "manifest": "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json",
     "ckpt": "artifacts/computer_use/m5v/sprint_m437_ablation/inkscape_v7_dense_wd01_bestlr_bs32_m451.pt",
     "step": 2.0, "max_keys": 15, "unit": "svg_units"},
    {"name": "scribus_v1", "manifest": "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json",
     "ckpt": "artifacts/computer_use/m5v/sprint_m437_ablation/scribus_v1_dense_wd01_bestlr_bs64_m451.pt",
     "step": 1.0, "max_keys": 15, "unit": "pt"},
    {"name": "blender_v1", "manifest": "artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json",
     "ckpt": "artifacts/computer_use/m5v/sprint_m437_ablation/blender_v1_dense_wd01_m447.pt",
     "step": 1.0, "max_keys": 8, "unit": "units"},
    {"name": "gimp_v1", "manifest": "artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json",
     "ckpt": "artifacts/computer_use/m5v/sprint_m437_ablation/gimp_v1_dense_wd01_bestlr_s2_m450.pt",
     "step": 1.0, "max_keys": 15, "unit": "px"},
]


def dose_for(cat, target_x, x_cur):
    d = int(round((target_x - x_cur) / cat["step"]))
    return int(max(-cat["max_keys"], min(cat["max_keys"], d)))


def holdout_steps(cat):
    man = json.loads((ROOT / cat["manifest"]).read_text(encoding="utf-8"))
    steps = []
    for t in man["tasks"]:
        tid = int(t.get("task", 0))
        if tid % 5 != 0:
            continue
        valid = bool(t.get("valid") is True or (
            t.get("reset_ok") and t.get("selection", {}).get("selected")
            and (t.get("success") is True or t.get("reached") is True) and t.get("error") is None))
        if not valid:
            continue
        for st in t.get("steps", []):
            png = st.get("png")
            xb = st.get("x_before") if st.get("x_before") is not None else t.get("start_x")
            tgt = st.get("target_x") if st.get("target_x") is not None else t.get("target_x")
            if png and xb is not None and tgt is not None and (ROOT / png).exists():
                steps.append({"task": tid, "step": int(st.get("step", 0)), "png": png,
                              "x_before": float(xb), "target_x": float(tgt)})
    return steps


def summarize(rows):
    if not rows:
        return {"n": 0}
    n = len(rows)
    return {"n": n,
            "dose_exact": round(sum(1 for r in rows if r["pred_dose"] == r["true_dose"]) / n, 4),
            "dose_hit1": round(sum(1 for r in rows if abs(r["pred_dose"] - r["true_dose"]) <= 1) / n, 4),
            "mae_keys": round(sum(abs(r["pred_dose"] - r["true_dose"]) for r in rows) / n, 3),
            "x_bias_mean": round(sum(r["x_bias"] for r in rows) / n, 3),
            "x_mae": round(sum(abs(r["x_bias"]) for r in rows) / n, 3)}


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    data = {c["name"]: holdout_steps(c) for c in CATS}
    print("[data]", {k: len(v) for k, v in data.items()}, flush=True)
    pairs = []
    rows_all = {}
    for src in CATS:
        ck = torch.load(ROOT / src["ckpt"], map_location="cpu", weights_only=False)
        model = PixelPolicyInkscapeXOnly()
        model.load_state_dict(ck["state_dict"])
        model.eval()
        model = model.to(dev)
        x_norm = float(ck.get("x_norm", 400.0))
        imgs = {}
        for tgt in CATS:
            rows = []
            with torch.no_grad():
                for s in data[tgt["name"]]:
                    if s["png"] not in imgs:
                        imgs[s["png"]] = load_img(ROOT / s["png"])
                    x = imgs[s["png"]].unsqueeze(0).to(dev)
                    tf = torch.tensor([[s["target_x"] / x_norm]], dtype=torch.float32, device=dev)
                    px = float(model(x, tf).item()) * x_norm
                    pd = dose_for(tgt, s["target_x"], px)
                    td = dose_for(tgt, s["target_x"], s["x_before"])
                    rows.append({"task": s["task"], "step": s["step"], "x_before": s["x_before"],
                                 "target_x": s["target_x"], "pred_x": round(px, 3),
                                 "pred_dose": pd, "true_dose": td,
                                 "x_bias": round(px - s["x_before"], 3)})
            key = f"{src['name']}_to_{tgt['name']}"
            sm = summarize(rows)
            summary = {"source": src["name"], "target": tgt["name"],
                       "source_ckpt": Path(src["ckpt"]).name, "source_x_norm": x_norm,
                       "self_pair": bool(src["name"] == tgt["name"]), **sm}
            pairs.append(summary)
            rows_all[key] = rows
            print(f"[{key}] n={sm.get('n')} exact={sm.get('dose_exact')} hit1={sm.get('dose_hit1')} "
                  f"mae={sm.get('mae_keys')} x_bias={sm.get('x_bias_mean')}", flush=True)
    self_pairs = [p for p in pairs if p["self_pair"]]
    cross_pairs = [p for p in pairs if not p["self_pair"]]
    res = {"status": "ok",
           "meta": {"note": "M517 read-only cross-category zero-shot probe: 4 best checkpoints evaluated on "
                            "existing holdout task%5==0 PNG steps of 4 categories; source ckpt x_norm normalizes "
                            "target input and scales output; target category step/max_keys define dose; 0 train/"
                            "0 collect/no app launches",
                    "seconds": round(time.time() - t_all, 1), "n_pairs": len(pairs),
                    "n_cross_pairs": len(cross_pairs), "n_self_pairs": len(self_pairs),
                    "caveat": "cross-app units/coordinate frames/screenshots differ; probe only, not a fine-tuned "
                              "transfer ceiling; source x_norm applied to target numeric target"},
           "pairs": pairs,
           "summary": {
               "self_pairs_mean_exact": round(sum(p["dose_exact"] for p in self_pairs) / max(1, len(self_pairs)), 4),
               "self_pairs_mean_mae": round(sum(p["mae_keys"] for p in self_pairs) / max(1, len(self_pairs)), 3),
               "cross_pairs_mean_exact": round(sum(p["dose_exact"] for p in cross_pairs) / max(1, len(cross_pairs)), 4),
               "cross_pairs_mean_hit1": round(sum(p["dose_hit1"] for p in cross_pairs) / max(1, len(cross_pairs)), 4),
               "cross_pairs_mean_mae": round(sum(p["mae_keys"] for p in cross_pairs) / max(1, len(cross_pairs)), 3),
               "cross_pairs_any_exact_ge_05": [p["source"] + "->" + p["target"] for p in cross_pairs
                                               if p["dose_exact"] >= 0.5],
               "rows": rows_all,
           },
           "verdict": "517-probe-ok" if len(pairs) == 16 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps({k: v for k, v in res["summary"].items() if k != "rows"}, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "seconds", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
