"""M636: offline inference-time translation-equivariant TTA study.
Existing six checkpoints (seed0..5) evaluated on three GIMP offline sets (seed60/61/62):
baseline flip TTA vs synchronous small integer shift TTA (both current+target shifted;
normalized displacement label invariant), shifts {(0,0),(+/-1,0),(0,+/-1),(+/-2,0),(0,+/-2),(+/-1,+/-1)}.
No training, no collection, no tuning. Prereg: results/paper/M636_PREREG.md.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m609_equivariant_ensemble_policy import (  # noqa: E402
    load_model_from, clamp_dose, generic_center, load_pair, SCALE, IMG_W,
    CKPT_SEED0, CKPT1, CKPT2, M565_JSON, GIMP_JSON,
)

OUT = ROOT / "results/computer_use/m636_translation_tta_study.json"
D = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1"
CKPT3 = D / "policy_phase1_pixelshift_flip_m615_seed3.pt"
CKPT4 = D / "policy_phase1_pixelshift_flip_m615_seed4.pt"
CKPT5 = D / "policy_phase1_pixelshift_flip_m621_seed5.pt"
COLL61 = ROOT / "results/computer_use/m623_gimp_seed61_eval_collection.json"
COLL62 = ROOT / "results/computer_use/m632_gimp_seed62_eval_collection.json"

MAX_SHIFT = 2
SHIFT_SETS = {
    "shift0": [(0, 0)],
    "shift5": [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)],
    "shift9": [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)],
    "shift13": [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2),
                (1, 1), (1, -1), (-1, 1), (-1, -1)],
}
ALL_SHIFTS = sorted({s for v in SHIFT_SETS.values() for s in v})


def shift_tensor(x, dx, dy, p=MAX_SHIFT):
    # x: [6,H,W]; replicate-pad then crop -> content shifted by (-dx,-dy) direction; symmetric sets unaffected
    h, w = x.shape[1], x.shape[2]
    xp = F.pad(x.unsqueeze(0), (p, p, p, p), mode="replicate")
    xs = xp[:, :, p + dy:p + dy + h, p + dx:p + dx + w]
    return xs.squeeze(0)


def load_set(name):
    items = []
    if name == "seed60":
        d = json.loads(GIMP_JSON.read_text(encoding="utf-8"))
        pkk_all = json.loads(M565_JSON.read_text(encoding="utf-8"))
        pkk_map = {int(t["task"]): float(t["px_per_key"]) for t in pkk_all["tasks"] if t.get("px_per_key")}
        for r in d["tasks"]:
            if not r.get("success"):
                continue
            tid = int(r["task"])
            pkk = pkk_map.get(tid)
            if pkk is None or pkk <= 1e-4:
                continue
            c_pre = generic_center(r["pre_png"])
            c_tpl = generic_center(r["target_template_png"])
            if c_pre is None or c_tpl is None:
                continue
            items.append({"task": tid, "x": load_pair(r["pre_png"], r["target_template_png"]),
                          "d_true": c_tpl - c_pre, "pkk": float(pkk),
                          "true_keys": float(r["target_x"]) - float(r["start_x"])})
    else:
        coll = COLL61 if name == "seed61" else COLL62
        d = json.loads(coll.read_text(encoding="utf-8"))
        for r in d["tasks"]:
            if not r.get("success"):
                continue
            c_pre = generic_center(r["pre_png"])
            c_tpl = generic_center(r["target_template_png"])
            lastp = r.get("last_post_png")
            c_fin = generic_center(lastp) if lastp else None
            total_dose = sum(float(s.get("dose") or 0) for s in r.get("steps", []))
            if c_pre is None or c_tpl is None or c_fin is None or abs(total_dose) < 1e-9:
                continue
            pkk = abs(c_fin - c_pre) * IMG_W / abs(total_dose)
            if pkk <= 1e-4:
                continue
            items.append({"task": int(r["task"]), "x": load_pair(r["pre_png"], r["target_template_png"]),
                          "d_true": c_tpl - c_pre, "pkk": float(pkk),
                          "true_keys": float(r["target_x"]) - float(r["start_x"])})
    return items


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
    for k, v in sets.items():
        print(f"[set {k}] n={len(v)}", flush=True)

    # predict[set_name][model_name][shift] -> list of d_pred per item
    preds = {}
    for name, items in sets.items():
        preds[name] = {nm: {} for nm in models}
        for nm, model in models.items():
            with torch.no_grad():
                for sh in ALL_SHIFTS:
                    vals = []
                    for it in items:
                        xs = shift_tensor(it["x"], sh[0], sh[1]).unsqueeze(0).to(dev)
                        xf = torch.flip(xs, dims=[-1])
                        vals.append(0.5 * (float(model(xs).item()) - float(model(xf).item())) / SCALE)
                    preds[name][nm][sh] = vals
        print(f"[pred {name}] done {round(time.time()-t_all,1)}s", flush=True)

    def evaluate(name, members, shifts):
        items = sets[name]
        rows = []
        for i, it in enumerate(items):
            d_pred = float(np.mean([float(np.mean([preds[name][m][sh][i] for sh in shifts])) for m in members]))
            err_px = abs(d_pred - it["d_true"]) * IMG_W
            err_keys = err_px / it["pkk"]
            pred_keys = d_pred * IMG_W / it["pkk"]
            rows.append({"task": it["task"], "d_true": round(it["d_true"], 6), "d_pred": round(d_pred, 6),
                         "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                         "pred_keys": round(pred_keys, 3), "true_keys": it["true_keys"],
                         "pkk": round(it["pkk"], 5), "le1key": bool(err_keys <= 1.0)})
        n = len(rows)
        return {
            "n": n, "n_members": len(members), "n_shifts": len(shifts),
            "n_forward_passes_per_task": 2 * len(members) * len(shifts),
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
    results = {}
    deltas = {}
    for name in ["seed60", "seed61", "seed62"]:
        results[name] = {}
        deltas[name] = {}
        for ens, members in ensembles.items():
            results[name][ens] = {}
            for sk, shifts in SHIFT_SETS.items():
                results[name][ens][sk] = evaluate(name, members, shifts)
            base = results[name][ens]["shift0"]
            deltas[name][ens] = {}
            for sk in ["shift5", "shift9", "shift13"]:
                v = results[name][ens][sk]
                deltas[name][ens][sk] = {
                    "d_px_mae": round(v["visual_err_px_mae"] - base["visual_err_px_mae"], 4),
                    "d_keys_mae": round(v["visual_err_keys_mae"] - base["visual_err_keys_mae"], 3),
                    "d_le1key": round(v["visual_le1key_rate"] - base["visual_le1key_rate"], 4),
                    "d_clamp_mae": round(v["key_mae_clamped15"] - base["key_mae_clamped15"], 3),
                    "d_hit1": round(v["key_dose_hit1_clamped15"] - base["key_dose_hit1_clamped15"], 4),
                }
    res = {
        "status": "ok",
        "meta": {
            "note": "M636 offline inference-time translation-equivariant TTA study: 6 checkpoints x three GIMP "
                    "offline sets (seed60/61/62, 20 tasks each); baseline flip TTA (shift0) vs synchronous small "
                    "integer image-shift TTA (shift5/9/13, both current+target shifted with replicate padding, "
                    "normalized displacement label invariant); no training/collection/tuning",
            "device": str(dev), "params_per_model": n_params, "max_shift_px": MAX_SHIFT,
            "shift_sets": {k: v for k, v in SHIFT_SETS.items()},
            "set_n": {k: len(v) for k, v in sets.items()},
            "elapsed_seconds": round(time.time() - t_all, 1),
        },
        "deltas_vs_shift0": deltas,
        "results": {name: {ens: {sk: {kk: vv for kk, vv in v.items() if kk != "rows"}
                                  for sk, v in skd.items()}
                           for ens, skd in ensd.items()}
                    for name, ensd in results.items()},
        "rows": {name: {ens: {sk: v["rows"] for sk, v in skd.items()} for ens, skd in ensd.items()}
                 for name, ensd in results.items()},
        "verdict": "636-ok" if all(len(v) == 20 for v in sets.values()) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for name in ["seed60", "seed61", "seed62"]:
        print(f"== {name} ==", flush=True)
        for ens in ensembles:
            print(f"[{ens}]", flush=True)
            for sk in ["shift0", "shift5", "shift9", "shift13"]:
                v = results[name][ens][sk]
                print("  ", sk, {kk: v[kk] for kk in ["visual_err_px_mae", "visual_err_px_max",
                                                      "visual_err_keys_mae", "visual_le1key_rate",
                                                      "key_dose_exact_clamped15", "key_dose_hit1_clamped15",
                                                      "key_mae_clamped15"]}, flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
