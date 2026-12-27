"""M657: pretrained-backbone route (user-authorized): frozen Florence-2-base (remote-code checkpoint,
offline cache, timm shim for DropPath/trunc_normal_) image features + lightweight readout predicting
normalized pixel-shift d_norm. Train readout on expanded 521-sample training-domain manifest (no GIMP);
evaluate on GIMP seed60/61/62 offline holdout sets. Plain (no flip TTA). 0 collection, GIMP eval-only.
Run with artifacts/audit_env/Scripts/python.exe. Prereg: results/paper/M657_PREREG.md.
"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "artifacts/computer_use/m5v/scratch/timm_shim"))
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoModelForCausalLM  # noqa: E402

D = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1"
MANIFEST = D / "expanded_seed63_manifest.json"
OUT = ROOT / "results/computer_use/m657_florence2_features_readout.json"
HF_SNAP = Path(os.environ["USERPROFILE"]) / ".cache/huggingface/hub/models--microsoft--Florence-2-base/snapshots"
W = 392
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def metrics_from_rows(rows):
    n = len(rows)
    return {
        "n": n,
        "visual_err_px_mae": round(sum(r["err_px"] for r in rows) / n, 4),
        "visual_err_px_max": round(max(r["err_px"] for r in rows), 4),
        "visual_err_keys_mae": round(sum(r["err_keys"] for r in rows) / n, 3),
        "visual_le1key_rate": round(sum(1 for r in rows if r["le1key"]) / n, 4),
        "key_mae_unclamped": round(sum(abs(r["pred_keys"] - r["true_keys"]) for r in rows) / n, 3),
        "key_dose_exact_clamped15": round(sum(1 for r in rows if r["clamp_err"] == 0) / n, 4),
        "key_dose_hit1_clamped15": round(sum(1 for r in rows if r["clamp_err"] <= 1) / n, 4),
        "key_mae_clamped15": round(sum(r["clamp_err"] for r in rows) / n, 3),
    }


def clamp_dose(v):
    return int(max(-15, min(15, int(round(v)))))


def prep_batch(paths):
    arrs = []
    for p in paths:
        im = Image.open(ROOT / p).convert("RGB").resize((768, 768))
        a = (np.asarray(im).astype(np.float32) / 255.0 - MEAN) / STD
        arrs.append(a.transpose(2, 0, 1))
    return torch.from_numpy(np.stack(arrs)).half().cuda()


def main():
    t_all = time.time()
    snapshot = str(list(HF_SNAP.iterdir())[0])
    print("[hf] snapshot", snapshot, flush=True)
    model = AutoModelForCausalLM.from_pretrained(snapshot, trust_remote_code=True, local_files_only=True,
                                                 torch_dtype=torch.float16).cuda().eval()
    for p in model.parameters():
        p.requires_grad_(False)
    vt_params = sum(p.numel() for p in model.vision_tower.parameters())
    total_params = sum(p.numel() for p in model.parameters())
    print(f"[model] vision_tower_params={vt_params} total_params={total_params} "
          f"gpu_mem={torch.cuda.memory_allocated()/1e9:.2f}GB", flush=True)

    # training-domain samples
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    samples = manifest["samples"]
    assert len(samples) == 521, len(samples)
    assert not any("gimp" in json.dumps(s).lower() for s in samples)
    train_pairs = []
    for s in samples:
        assert (ROOT / s["current_png"]).exists() and (ROOT / s["target_png"]).exists()
        train_pairs.append((s["current_png"], s["target_png"], float(s["d_norm"])))

    # GIMP offline sets
    dt60 = json.loads((ROOT / "results/computer_use/m636_translation_tta_study.json").read_text(encoding="utf-8"))
    rm60 = {int(r["task"]): r for r in dt60["rows"]["seed60"]["five_12345"]["shift0"]}
    c60 = json.loads((ROOT / "results/computer_use/m551_phase1_gimp_collection.json").read_text(encoding="utf-8"))
    dt61 = json.loads((ROOT / "results/computer_use/m624_gimp_seed61_eval_frozen_configs.json").read_text(encoding="utf-8"))
    rm61 = {int(r["task"]): r for r in dt61["holdout_gimp_seed61_variants"]["five_12345_tta"]["rows"]}
    c61 = json.loads((ROOT / "results/computer_use/m623_gimp_seed61_eval_collection.json").read_text(encoding="utf-8"))
    dt62 = json.loads((ROOT / "results/computer_use/m633_gimp_seed62_eval_frozen_configs.json").read_text(encoding="utf-8"))
    rm62 = {int(r["task"]): r for r in dt62["holdout_gimp_seed62_variants"]["five_12345_tta"]["rows"]}
    c62 = json.loads((ROOT / "results/computer_use/m632_gimp_seed62_eval_collection.json").read_text(encoding="utf-8"))

    def build_eval(coll, rm):
        items = []
        for r in coll["tasks"]:
            if not r.get("success"):
                continue
            tid = int(r["task"])
            rr = rm[tid]
            items.append({"task": tid, "cur": r["pre_png"], "tpl": r["target_template_png"],
                          "d_true": float(rr["d_true"]), "pkk": float(rr["pkk"]),
                          "true_keys": float(rr["true_keys"])})
        return items

    sets = {"seed60": build_eval(c60, rm60), "seed61": build_eval(c61, rm61), "seed62": build_eval(c62, rm62)}
    print("[sets]", {k: len(v) for k, v in sets.items()}, flush=True)

    paths, seen = [], set()

    def add_path(p):
        if p not in seen:
            seen.add(p)
            paths.append(p)

    for a, b, _ in train_pairs:
        add_path(a)
        add_path(b)
    for name, items in sets.items():
        for it in items:
            add_path(it["cur"])
            add_path(it["tpl"])
    print(f"[images] unique={len(paths)}", flush=True)

    # extract frozen Florence features: _encode_image -> [B, 577, 768]; spatial token mean+std -> 1536/img
    feats = {}
    bs = 8
    t0 = time.time()
    with torch.no_grad():
        for i in range(0, len(paths), bs):
            bp = paths[i:i + bs]
            px = prep_batch(bp)
            tok = model._encode_image(px)  # [B, tokens, dim]
            f_mean = tok.float().mean(dim=1)
            f_std = tok.float().std(dim=1, unbiased=False)
            f = torch.cat([f_mean, f_std], dim=1).cpu().numpy().astype(np.float32)
            for p, v in zip(bp, f):
                feats[p] = v
            if (i // bs) % 15 == 0:
                print(f"[feat] {i+len(bp)}/{len(paths)} {round(time.time()-t0,1)}s", flush=True)
    t_feat = round(time.time() - t0, 1)
    print(f"[feat] done n={len(feats)} in {t_feat}s feat_dim={f.shape[1]}", flush=True)

    def pair_feature(cur, tpl):
        a, b = feats[cur], feats[tpl]
        return np.concatenate([a, b, a - b], axis=0)

    Xtr = np.stack([pair_feature(a, b) for a, b, _ in train_pairs]).astype(np.float64)
    ytr = np.array([d for _, _, d in train_pairs], dtype=np.float64)
    mu = Xtr.mean(axis=0)
    sd = Xtr.std(axis=0) + 1e-6
    Xtr_s = (Xtr - mu) / sd
    print(f"[data] Xtr shape={Xtr.shape}", flush=True)

    # readout A: MLP d->512->1 (Adam lr1e-3 wd1e-4 batch32 300 epochs MSE seed0)
    t0 = time.time()
    torch.manual_seed(0)
    np.random.seed(0)
    dev = torch.device("cuda")
    Xt = torch.tensor(Xtr_s, dtype=torch.float32, device=dev)
    yt = torch.tensor(ytr, dtype=torch.float32, device=dev).unsqueeze(1)
    mlp = nn.Sequential(nn.Linear(Xt.shape[1], 512), nn.ReLU(), nn.Linear(512, 1)).to(dev)
    opt = torch.optim.Adam(mlp.parameters(), lr=1e-3, weight_decay=1e-4)
    loss_fn = nn.MSELoss()
    n = Xt.shape[0]
    hist = []
    for ep in range(300):
        mlp.train()
        perm = torch.randperm(n, device=dev)
        tot, nb = 0.0, 0
        for i in range(0, n, 32):
            idx = perm[i:i + 32]
            opt.zero_grad()
            loss = loss_fn(mlp(Xt[idx]), yt[idx])
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        if ep == 0 or (ep + 1) % 50 == 0 or ep == 299:
            hist.append({"epoch": ep + 1, "loss": round(tot / nb, 8)})
    mlp.eval()
    t_mlp = round(time.time() - t0, 2)
    print(f"[mlp] trained {t_mlp}s hist={hist}", flush=True)

    # readout B: closed-form ridge lambda=1.0 (standardized)
    t0 = time.time()
    lam = 1.0
    A = Xtr_s.T @ Xtr_s + lam * np.eye(Xtr_s.shape[1])
    b = Xtr_s.T @ ytr
    w_ridge = np.linalg.solve(A, b)
    t_ridge = round(time.time() - t0, 2)
    print(f"[ridge] solved {t_ridge}s", flush=True)

    results = {}
    for name, items in sets.items():
        Xe = np.stack([pair_feature(it["cur"], it["tpl"]) for it in items]).astype(np.float64)
        Xe_s = (Xe - mu) / sd
        with torch.no_grad():
            mlp_pred = mlp(torch.tensor(Xe_s, dtype=torch.float32, device=dev)).squeeze(1).cpu().numpy().astype(np.float64)
        ridge_pred = Xe_s @ w_ridge
        out = {}
        for vname, preds in [("florence_mlp_plain", mlp_pred), ("florence_ridge_plain", ridge_pred)]:
            rows = []
            for it, d_pred in zip(items, preds):
                err_px = abs(d_pred - it["d_true"]) * W
                err_keys = err_px / it["pkk"]
                pred_keys = d_pred * W / it["pkk"]
                rows.append({"task": it["task"], "d_true": round(it["d_true"], 6),
                             "d_pred": round(float(d_pred), 6), "err_px": round(err_px, 4),
                             "err_keys": round(err_keys, 3), "pred_keys": round(pred_keys, 3),
                             "true_keys": it["true_keys"], "pkk": round(it["pkk"], 5),
                             "le1key": bool(err_keys <= 1.0),
                             "clamp_err": abs(clamp_dose(pred_keys) - clamp_dose(it["true_keys"]))})
            m = metrics_from_rows(rows)
            ratios = [r["d_pred"] / r["d_true"] for r in rows if abs(r["d_true"]) > 0.01]
            amp = [abs(r["d_pred"]) / abs(r["d_true"]) for r in rows if abs(r["d_true"]) > 0.01]
            m["amp_ratio_mean"] = round(float(np.mean(amp)), 4) if amp else None
            m["signed_ratio_mean"] = round(float(np.mean(ratios)), 4) if ratios else None
            out[vname] = {"metrics": m, "rows": rows}
        results[name] = out
        print(f"== {name} ==", flush=True)
        for vname in ["florence_mlp_plain", "florence_ridge_plain"]:
            print(" ", vname, results[name][vname]["metrics"], flush=True)

    res = {
        "status": "ok",
        "meta": {
            "note": "M657 pretrained backbone route (user-authorized): frozen Florence-2-base remote-code checkpoint "
                    "(offline cache, timm shim) via _encode_image [B,577,768] -> spatial token mean+std (1536/img) "
                    "-> pair [cur,tgt,cur-tgt] (4608) -> readout MLP 512 or ridge lambda=1.0 trained on expanded "
                    "521-sample training-domain manifest (no gimp); plain no flip TTA; GIMP seed60/61/62 offline "
                    "eval-only no tuning; 0 collection",
            "hf_snapshot": "microsoft/Florence-2-base (local cache remote code)",
            "vision_tower_params": vt_params, "total_pretrained_params": total_params,
            "readout_mlp_params": int(sum(p.numel() for p in mlp.parameters())),
            "readout_ridge_params": int(w_ridge.shape[0]),
            "total_with_readout_params": total_params + int(sum(p.numel() for p in mlp.parameters())),
            "n_train_samples": len(train_pairs), "n_unique_images": len(paths),
            "feature_extract_seconds": t_feat,
            "mlp_train_seconds": t_mlp, "ridge_seconds": t_ridge,
            "mlp_loss_history": hist,
            "gpu_mem_gb": round(float(torch.cuda.memory_allocated()) / 1e9, 2),
        },
        "gimp_offline_seed60_61_62": {name: {v: d[v]["metrics"] for v in d} for name, d in results.items()},
        "rows": {name: {v: d[v]["rows"] for v in d} for name, d in results.items()},
        "verdict": "657-ok" if all(len(v) == 20 for v in sets.values()) else "partial",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", res["verdict"], "elapsed", round(time.time() - t_all, 1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
