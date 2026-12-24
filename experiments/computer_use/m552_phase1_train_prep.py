"""M552: H' Phase-1 training script PREP / dry-run (NO training, NO inference, NO app launches).
Defines a 10^7-10^8 param dual-frame policy (current screenshot + target template) with unified signed-dose
action output; data loader strictly from 3 training apps (Inkscape/Scribus/Blender), NEVER GIMP holdout.
Prereg: results/paper/M552_PREREG.md.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
OUT_DRY = ROOT / "results/computer_use/m552_train_prep_dry.json"
PHASE1_DIR = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1"
TRAIN_APPS = [
    {"name": "inkscape_v7", "json": "results/computer_use/m547_phase1_inkscape_collection.json", "step_per_key": 2.0},
    {"name": "scribus_v1", "json": "results/computer_use/m545_phase1_scribus_collection.json", "step_per_key": 1.0},
    {"name": "blender_v1", "json": "results/computer_use/m549_phase1_blender_collection.json", "step_per_key": 1.0},
]
HOLDOUT_APP = "gimp_v1"
IMG_W, IMG_H = 392, 248
MAX_DOSE = 15
SEED = 0
EPOCHS = 80
BATCH = 16
LR = 3e-4


def build_model():
    """13-14M param dual-frame CNN: input 6x248x392 (current RGB + target-template RGB), output scalar dose."""
    import torch.nn as nn

    class Phase1DualFrameNet(nn.Module):
        def __init__(self):
            super().__init__()
            def cbr(cin, cout, stride=1):
                return nn.Sequential(
                    nn.Conv2d(cin, cout, 3, stride=stride, padding=1, bias=False),
                    nn.BatchNorm2d(cout),
                    nn.ReLU(inplace=True),
                )
            self.features = nn.Sequential(
                cbr(6, 64, 2),      # 124x196
                cbr(64, 128, 2),    # 62x98
                cbr(128, 128, 1),
                cbr(128, 256, 2),   # 31x49
                cbr(256, 256, 1),
                cbr(256, 512, 2),   # 16x25
                cbr(512, 512, 1),
                cbr(512, 768, 2),   # 8x13
                cbr(768, 768, 1),
            )
            self.pool = nn.AdaptiveAvgPool2d(1)
            self.head = nn.Sequential(
                nn.Flatten(),
                nn.Linear(768, 256),
                nn.ReLU(inplace=True),
                nn.Linear(256, 1),
            )

        def forward(self, x):
            return self.head(self.pool(self.features(x))).squeeze(-1)

    model = Phase1DualFrameNet()
    n_params = sum(int(p.numel()) for p in model.parameters())
    return model, n_params


def clamp_dose(v):
    return int(max(-MAX_DOSE, min(MAX_DOSE, int(round(v)))))


def build_samples():
    samples = []
    per_app = {}
    for app in TRAIN_APPS:
        assert "gimp" not in json.dumps(app).lower()
        data = json.loads((ROOT / app["json"]).read_text(encoding="utf-8"))
        cnt_pre = cnt_post = 0
        for r in data.get("tasks", []):
            if not r.get("success"):
                continue
            # hard guard: only training app data dirs
            assert app["name"] in json.dumps(r.get("pre_png", "")), r.get("pre_png")
            assert "gimp" not in json.dumps(r).lower(), "GIMP reference found in training task row"
            start_x, target_x = float(r["start_x"]), float(r["target_x"])
            step = float(app["step_per_key"])
            if r.get("pre_png") and r.get("target_template_png"):
                samples.append({
                    "app": app["name"], "task": int(r["task"]), "frame_kind": "pre",
                    "current_png": r["pre_png"], "target_png": r["target_template_png"],
                    "dose": clamp_dose((target_x - start_x) / step),
                })
                cnt_pre += 1
            # post-action frames as intermediate states (x_after known from audit step row)
            for s in r.get("steps", []):
                xa = s.get("x_after")
                if s.get("post_png") and r.get("target_template_png") and xa is not None:
                    samples.append({
                        "app": app["name"], "task": int(r["task"]), "frame_kind": f"post{s.get('step')}",
                        "current_png": s["post_png"], "target_png": r["target_template_png"],
                        "dose": clamp_dose((target_x - float(xa)) / step),
                    })
                    cnt_post += 1
        per_app[app["name"]] = {"n_pre": cnt_pre, "n_post": cnt_post, "n_total": cnt_pre + cnt_post}
    return samples, per_app


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    model, n_params = build_model()
    samples, per_app = build_samples()
    # hard guards: no GIMP in training samples; all referenced pngs are under training app phase1 dirs
    gimp_refs = [s for s in samples if "gimp" in json.dumps(s).lower()]
    missing_pngs = [s["current_png"] for s in samples if not (ROOT / s["current_png"]).exists()] + \
                   [s["target_png"] for s in samples if not (ROOT / s["target_png"]).exists()]
    bad_dirs = [s for s in samples if not str(s["current_png"]).startswith("artifacts/computer_use/m5v/phase1_screenshot_target_v1/")]
    dose_vals = [s["dose"] for s in samples]
    summary = {
        "meta": {"note": "M552 H' Phase-1 training PREP dry-run only: architecture param count, data loader sample "
                         "audit from 3 train apps; NO training, NO inference, NO app launches; GIMP holdout untouched",
                 "seed": SEED, "epochs": EPOCHS, "batch": BATCH, "lr": LR,
                 "input_tensor": "[B, 6, 248, 392] (current RGB + target-template RGB)",
                 "output": "scalar signed dose in keys in [-15,15] (decomposed to uniform left/right key presses)",
                 "max_dose": MAX_DOSE},
        "model": {"name": "Phase1DualFrameNet", "n_params": n_params,
                  "params_in_1e7_1e8": bool(1e7 <= n_params <= 1e8)},
        "data": {
            "train_apps": [a["name"] for a in TRAIN_APPS],
            "holdout_app_excluded": HOLDOUT_APP,
            "per_app_samples": per_app,
            "n_samples_total": len(samples),
            "dose_min": min(dose_vals) if dose_vals else None,
            "dose_max": max(dose_vals) if dose_vals else None,
            "n_gimp_refs_in_train_samples": len(gimp_refs),
            "n_missing_pngs": len(missing_pngs),
            "n_bad_dirs": len(bad_dirs),
            "train_manifest_contains_gimp_path": bool(any("gimp" in json.dumps(s).lower() for s in samples)),
        },
        "budget_plan": {
            "single_run_cap_minutes": 90,
            "estimated_epochs": EPOCHS,
            "note": "80 epochs on ~130 samples (batch16, ~9 steps/epoch) with 13M model: estimate <=15min GPU; "
                    "exact timing recorded when M553 training runs under separate prereg",
        },
        "same_protocol_baseline_plan": {
            "model": "Qwen/Qwen3-VL-8B-Instruct 4-bit (local; 8B explicitly NOT 10^10)",
            "input": "same current screenshot + target template screenshot (392x248) via prompt; unified signed dose answer",
            "eval": "GIMP holdout 20 tasks pre frames vs target templates (offline; manifest x used only for scoring)",
            "boundary": "10^10 unavailable locally -> explicit '10^10 untested' boundary; no GIMP tuning",
        },
        "sample_examples_head": samples[:3],
        "prep_ok": bool(1e7 <= n_params <= 1e8 and len(samples) > 0 and not gimp_refs and not missing_pngs
                        and not bad_dirs),
    }
    if args.dry_run:
        OUT_DRY.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[dry-run]", json.dumps({"prep_ok": summary["prep_ok"], "n_params": n_params,
                                       "params_1e7_1e8": summary["model"]["params_in_1e7_1e8"],
                                       "n_samples": len(samples), "per_app": per_app,
                                       "gimp_refs": len(gimp_refs), "missing_pngs": len(missing_pngs),
                                       "bad_dirs": len(bad_dirs)}, ensure_ascii=False), flush=True)
        print(f"[out] {OUT_DRY}", flush=True)
    else:
        print(json.dumps(summary, ensure_ascii=False))
    return 0 if summary["prep_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
