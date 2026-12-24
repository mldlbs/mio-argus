"""M579: read-only diagnosis of M578 Phase1SpatialNet training collapse.
Loads existing checkpoint policy_phase1_spatial_m578.pt and runs forward only on existing train/GIMP PNGs.
0 training, 0 collection, no app launches. Prereg: results/paper/M579_PREREG.md.
"""
import json
import sys
import time
from pathlib import Path

import torch

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m578_phase1_spatial_coord_policy import Phase1SpatialNet, CKPT  # noqa: E402
from m574_option_a_retrain_seed62 import build_combined_samples, load_pair, generic_center, GIMP_JSON  # noqa: E402

OUT = ROOT / "results/computer_use/m579_spatial_collapse_diagnosis.json"


def diagnose_one(model, dev, cur_rel, tpl_rel):
    with torch.no_grad():
        x = load_pair(cur_rel, tpl_rel).unsqueeze(0).to(dev)
        cur = x[:, :3]
        tpl = x[:, 3:]
        b = x.shape[0]
        feats = model.features(torch.cat([cur, tpl], dim=0))
        logits = model.head(feats).squeeze(-1)
        sig = torch.sigmoid(logits)
        fcur = feats[:b].flatten(1)
        ftpl = feats[b:].flatten(1)
        return {
            "logit_cur": round(float(logits[:b].mean()), 6),
            "logit_tgt": round(float(logits[b:].mean()), 6),
            "x_cur": round(float(sig[:b].mean()), 8),
            "x_tgt": round(float(sig[b:].mean()), 8),
            "abs_dx": round(abs(float(sig[:b].mean() - sig[b:].mean())), 8),
            "out_scaled_100": round(float((sig[b:].mean() - sig[:b].mean()) * 100.0), 8),
            "feat_cur_norm": round(float(fcur.norm()), 4),
            "feat_tpl_norm": round(float(ftpl.norm()), 4),
            "feat_cos": round(float(torch.nn.functional.cosine_similarity(fcur, ftpl).mean()), 6),
        }


def main():
    t0 = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = Phase1SpatialNet().to(dev)
    ck = torch.load(str(CKPT), map_location="cpu", weights_only=False)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    n_params = sum(int(p.numel()) for p in model.parameters())

    samples, per_app = build_combined_samples()
    idxs = [0, 43, 86, 130, 173, 216, 260, 303, 345, 386]
    train_rows = []
    for i in idxs:
        s = samples[i]
        r = diagnose_one(model, dev, s["current_png"], s["target_png"])
        r.update({"index": i, "app": s["app"], "task": s["task"], "frame_kind": s["frame_kind"],
                  "d_true": round(float(s["d_norm"]), 6)})
        train_rows.append(r)
    g = json.loads(GIMP_JSON.read_text(encoding="utf-8"))
    gimp_rows = []
    for r in [x for x in g["tasks"] if x.get("success")][:10]:
        c1 = generic_center(r["pre_png"]); c2 = generic_center(r["target_template_png"])
        d_true = None if (c1 is None or c2 is None) else round(c2 - c1, 6)
        q = diagnose_one(model, dev, r["pre_png"], r["target_template_png"])
        q.update({"task": int(r["task"]), "d_true": d_true})
        gimp_rows.append(q)

    def stats(rows, key):
        vals = [r[key] for r in rows]
        return {"mean": round(sum(vals) / len(vals), 8), "min": min(vals), "max": max(vals)}

    summary = {
        "train_10": {"x_cur": stats(train_rows, "x_cur"), "x_tgt": stats(train_rows, "x_tgt"),
                     "abs_dx": stats(train_rows, "abs_dx"), "out_scaled_100": stats(train_rows, "out_scaled_100"),
                     "logit_cur": stats(train_rows, "logit_cur"), "logit_tgt": stats(train_rows, "logit_tgt")},
        "gimp_10": {"x_cur": stats(gimp_rows, "x_cur"), "x_tgt": stats(gimp_rows, "x_tgt"),
                    "abs_dx": stats(gimp_rows, "abs_dx"), "out_scaled_100": stats(gimp_rows, "out_scaled_100"),
                    "logit_cur": stats(gimp_rows, "logit_cur"), "logit_tgt": stats(gimp_rows, "logit_tgt")},
    }
    res = {"status": "ok",
           "meta": {"note": "M579 read-only diagnosis of M578 Phase1SpatialNet collapse; forward only on existing "
                            "PNGs; 0 train/0 collect/no app launches",
                    "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/"), "params": n_params,
                    "device": str(dev), "seconds": round(time.time() - t0, 2)},
           "train_rows": train_rows, "gimp_rows": gimp_rows, "summary": summary,
           "verdict": "579-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1), flush=True)
    print("[verdict]", res["verdict"], "seconds", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
