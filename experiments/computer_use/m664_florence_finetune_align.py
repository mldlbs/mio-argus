"""M664 (user-authorized): fine-tune Florence-2-base DaViT vision tower (90.4M) + lightweight
pooled-difference MLP head on synthetic base 2000 + expanded training-domain 521 (2521 pairs,
no GIMP); eval synthetic base/holdout and GIMP seed60/61/62 offline eval-only with flip TTA.
0 collection. Prereg: results/paper/M664_PREREG.md.
"""
import json
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments/computer_use/timm_stub"))
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from transformers import AutoModelForCausalLM  # noqa: E402

SYNTH = ROOT / "artifacts/computer_use/m5v/synth/m658"
MANIFEST = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/expanded_seed63_manifest.json"
HF_SNAP = Path(os.environ["USERPROFILE"]) / ".cache/huggingface/hub/models--microsoft--Florence-2-base/snapshots"
OUT = ROOT / "results/computer_use/m664_florence_finetune_align.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_florence_finetuned_m664.pt"
IW, IH = 256, 192
EPOCHS = 6
BATCH = 8


def clamp_dose(v):
    return int(max(-15, min(15, int(round(v)))))


def load_img(path):
    a = cv2.imread(str(ROOT / path))
    if a is None:
        return None
    a = cv2.cvtColor(a, cv2.COLOR_BGR2RGB)
    if a.shape[1] != IW or a.shape[0] != IH:
        a = cv2.resize(a, (IW, IH))
    return a


def load_pairs(recs):
    cur, tgt, ys, used = [], [], [], []
    for r in recs:
        a = load_img(r["current_png"])
        b = load_img(r["target_png"])
        if a is None or b is None:
            continue
        cur.append(a)
        tgt.append(b)
        ys.append(float(r["d_norm"]))
        used.append(r)
    cur_t = torch.from_numpy(np.stack(cur)).permute(0, 3, 1, 2).contiguous()
    tgt_t = torch.from_numpy(np.stack(tgt)).permute(0, 3, 1, 2).contiguous()
    return cur_t, tgt_t, torch.tensor(ys, dtype=torch.float32), used


def norm_u8(x):
    return x.float().div(255.0).sub(0.5).div(0.5)


class FlorenceAlign(nn.Module):
    def __init__(self, vt):
        super().__init__()
        self.vt = vt  # frozen? we unfreeze all
        self.head = nn.Sequential(nn.Linear(6144, 512), nn.ReLU(inplace=True), nn.Linear(512, 1))

    def encode(self, imgs):
        out = self.vt.forward_features_unpool(imgs)  # [B, tokens, 1024]
        mean = out.float().mean(dim=1)
        std = out.float().std(dim=1, unbiased=False)
        return torch.cat([mean, std], dim=1)  # [B, 2048]

    def forward(self, cur, tgt):
        fc = self.encode(cur)
        ft = self.encode(tgt)
        f = torch.cat([fc, ft, fc - ft], dim=1)
        return self.head(f).squeeze(1)  # pixels at width 256 scale


def metrics_from_rows(rows, scale=392.0):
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


def eval_dataset(model, cur_u8, tgt_u8, recs, dev, bs=16):
    model.eval()
    preds = []
    with torch.no_grad():
        for i in range(0, cur_u8.shape[0], bs):
            c = norm_u8(cur_u8[i:i + bs]).to(dev)
            t = norm_u8(tgt_u8[i:i + bs]).to(dev)
            p1 = model(c, t)
            cf = torch.flip(c, dims=[-1])
            tf = torch.flip(t, dims=[-1])
            p2 = model(cf, tf)
            # flip TTA: pred = 0.5*(p1 - p2); output px in original 392-width scale
            d_px_orig = 0.5 * (p1 - p2) * (392.0 / IW)
            preds.append(d_px_orig.cpu().numpy())
    d_px = np.concatenate(preds) if preds else np.array([])
    rows = []
    for r, px in zip(recs, d_px):
        d_true = float(r["d_true"] if "d_true" in r else r["d_norm"])
        pkk = float(r["pkk"])
        true_keys = float(r["true_keys"])
        d_pred = float(px) / 392.0
        err_px = abs(d_pred - d_true) * 392.0
        err_keys = err_px / pkk
        pred_keys = d_pred * 392.0 / pkk
        rows.append({"task": r.get("task", r.get("id")), "d_true": round(d_true, 6), "d_pred": round(d_pred, 6),
                     "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                     "pred_keys": round(pred_keys, 3), "true_keys": true_keys, "pkk": round(pkk, 5),
                     "le1key": bool(err_keys <= 1.0),
                     "clamp_err": abs(clamp_dose(pred_keys) - clamp_dose(true_keys))})
    return metrics_from_rows(rows), rows


def main():
    t_all = time.time()
    dev = torch.device("cuda")
    torch.manual_seed(0)
    np.random.seed(0)
    random.seed(0)
    snapshot = str(list(HF_SNAP.iterdir())[0])
    print("[load] florence", snapshot, flush=True)
    fm = AutoModelForCausalLM.from_pretrained(snapshot, trust_remote_code=True, local_files_only=True,
                                              torch_dtype=torch.float32).cuda()
    vt = fm.vision_tower
    for p in fm.parameters():
        p.requires_grad_(False)
    for p in vt.parameters():
        p.requires_grad_(True)
    for attr in ["language_model", "image_proj_norm", "image_pos_embed", "visual_temporal_embed"]:
        if hasattr(fm, attr):
            delattr(fm, attr)
    torch.cuda.empty_cache()
    model = FlorenceAlign(vt).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] total_params={n_params} vt_params={sum(p.numel() for p in vt.parameters())} "
          f"gpu_mem={torch.cuda.memory_allocated()/1e9:.2f}GB", flush=True)

    base_manifest = json.loads((SYNTH / "base_manifest.json").read_text(encoding="utf-8"))
    hold_manifest = json.loads((SYNTH / "holdout_manifest.json").read_text(encoding="utf-8"))
    exp_manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))["samples"]
    assert len(exp_manifest) == 521, len(exp_manifest)
    assert not any("gimp" in json.dumps(r).lower() for r in base_manifest + exp_manifest)
    # unify record keys: synthetic has id/current_png/target_png/d_norm/pkk/true_keys; expanded has current_png/target_png/d_norm
    for r in exp_manifest:
        r["id"] = f"exp_{r.get('task')}_{r.get('frame_kind')}_{r['app']}"
        # expanded manifest has no pkk/true_keys per sample; only used for training, not eval
    train_recs = base_manifest + exp_manifest
    print(f"[data] train pairs={len(train_recs)} (synth {len(base_manifest)} + expanded {len(exp_manifest)})", flush=True)
    cur_tr, tgt_tr, y_tr, _ = load_pairs(train_recs)
    print(f"[load] train tensor {tuple(cur_tr.shape)} elapsed={round(time.time()-t_all,1)}s", flush=True)
    cur_ho, tgt_ho, y_ho, hold_recs = load_pairs(hold_manifest)
    # eval base uses base manifest subset? use all 2000 (memory fine: already have cur_tr including expanded 521; split first base)
    cur_base, tgt_base, y_base, base_recs_used = cur_tr[:len(base_manifest)], tgt_tr[:len(base_manifest)], y_tr[:len(base_manifest)], base_manifest
    # GIMP sets
    dt60 = json.loads((ROOT / "results/computer_use/m636_translation_tta_study.json").read_text(encoding="utf-8"))
    rm60 = {int(r["task"]): r for r in dt60["rows"]["seed60"]["five_12345"]["shift0"]}
    c60 = json.loads((ROOT / "results/computer_use/m551_phase1_gimp_collection.json").read_text(encoding="utf-8"))
    dt61 = json.loads((ROOT / "results/computer_use/m624_gimp_seed61_eval_frozen_configs.json").read_text(encoding="utf-8"))
    rm61 = {int(r["task"]): r for r in dt61["holdout_gimp_seed61_variants"]["five_12345_tta"]["rows"]}
    c61 = json.loads((ROOT / "results/computer_use/m623_gimp_seed61_eval_collection.json").read_text(encoding="utf-8"))
    dt62 = json.loads((ROOT / "results/computer_use/m633_gimp_seed62_eval_frozen_configs.json").read_text(encoding="utf-8"))
    rm62 = {int(r["task"]): r for r in dt62["holdout_gimp_seed62_variants"]["five_12345_tta"]["rows"]}
    c62 = json.loads((ROOT / "results/computer_use/m632_gimp_seed62_eval_collection.json").read_text(encoding="utf-8"))

    def gimp_recs(coll, rm):
        recs = []
        for r in coll["tasks"]:
            if not r.get("success"):
                continue
            tid = int(r["task"])
            if tid not in rm:
                continue
            rr = rm[tid]
            recs.append({"task": tid, "current_png": r["pre_png"], "target_png": r["target_template_png"],
                         "d_true": float(rr["d_true"]), "pkk": float(rr["pkk"]),
                         "true_keys": float(rr["true_keys"]), "d_norm": float(rr["d_true"])})
        return recs

    gimp_sets = {}
    for name, recs in [("seed60", gimp_recs(c60, rm60)), ("seed61", gimp_recs(c61, rm61)),
                       ("seed62", gimp_recs(c62, rm62))]:
        cu, tu, _, used = load_pairs(recs)
        gimp_sets[name] = (cu, tu, used)
    print(f"[load] eval sets ready elapsed={round(time.time()-t_all,1)}s", flush=True)

    opt = torch.optim.Adam(model.parameters(), lr=1e-5)
    n = cur_tr.shape[0]
    hist = []
    t0 = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(n)
        tot, nb = 0.0, 0
        for i in range(0, n, BATCH):
            idx = perm[i:i + BATCH]
            c = norm_u8(cur_tr[idx]).to(dev)
            t = norm_u8(tgt_tr[idx]).to(dev)
            yb = (y_tr[idx] * IW).to(dev)  # target pixels at 256-width scale
            fm_mask = torch.rand(c.shape[0], device=dev) < 0.5
            if fm_mask.any():
                c[fm_mask] = torch.flip(c[fm_mask], dims=[-1])
                t[fm_mask] = torch.flip(t[fm_mask], dims=[-1])
                yb[fm_mask] = -yb[fm_mask]
            opt.zero_grad()
            pred = model(c, t)
            loss = F.mse_loss(pred, yb)
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        avg = round(tot / nb, 5)
        hist.append({"epoch": ep + 1, "mse_px": avg})
        print(f"[epoch {ep+1}/{EPOCHS}] mse_px={avg} elapsed={round(time.time()-t0,1)}s "
              f"gpu={torch.cuda.memory_allocated()/1e9:.2f}GB", flush=True)
    train_s = round(time.time() - t0, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"vt_state_dict": vt.state_dict(), "head_state_dict": model.head.state_dict(),
                "n_params": n_params, "epochs": EPOCHS, "version": "m664_florence_finetuned"}, CKPT)
    print(f"[train] done {train_s}s params={n_params}", flush=True)

    results = {}
    for name, cu, tu, recs in [("synthetic_base_2000", cur_base, tgt_base, base_recs_used),
                               ("synthetic_holdout_600", cur_ho, tgt_ho, hold_recs)]:
        m, rows = eval_dataset(model, cu, tu, recs, dev)
        results[name] = {"metrics": m, "rows": rows[:50]}
        print(f"== {name} ==", json.dumps(m, ensure_ascii=False), flush=True)
    for name, (cu, tu, recs) in gimp_sets.items():
        m, rows = eval_dataset(model, cu, tu, recs, dev)
        results[name] = {"metrics": m, "rows": rows}
        print(f"== {name} ==", json.dumps(m, ensure_ascii=False), flush=True)

    ho_mae = results["synthetic_holdout_600"]["metrics"]["visual_err_px_mae"]
    gimp_px = [results[k]["metrics"]["visual_err_px_mae"] for k in ["seed60", "seed61", "seed62"]]
    gimp_le1 = [results[k]["metrics"]["visual_le1key_rate"] for k in ["seed60", "seed61", "seed62"]]
    avg_px = round(float(np.mean(gimp_px)), 4)
    avg_le1 = round(float(np.mean(gimp_le1)), 4)
    accept = bool(ho_mae <= 0.25 and avg_px <= 0.15 and avg_le1 >= 0.70)
    res = {
        "status": "ok",
        "meta": {
            "note": "M664 user-authorized Florence-2-base DaViT vision tower (90,368,000 params) fine-tune + "
                    "pooled-difference MLP head (mean+std tokens 2048/img, concat cur/tgt/diff 6144->512->1); "
                    "input resize 256x192 (d_norm width-invariant); trained 6 epoch on 2521 pairs (M658 synthetic "
                    "base 2000 + expanded training-domain 521; hard assert no gimp); horizontal flip augmentation "
                    "p=0.5 + flip TTA eval; 0 collection; GIMP seed60/61/62 offline eval-only no tuning",
            "params": n_params, "vt_params": int(sum(p.numel() for p in vt.parameters())),
            "epochs": EPOCHS, "batch": BATCH, "lr": 1e-5,
            "n_train_pairs": len(train_recs),
            "train_seconds": train_s, "elapsed_seconds": round(time.time() - t_all, 1),
            "gpu_mem_gb": round(float(torch.cuda.memory_allocated()) / 1e9, 2),
            "loss_history": hist,
            "acceptance_m660": {
                "thresholds": "synth holdout px MAE <= 0.25 AND GIMP avg px MAE <= 0.15 AND GIMP avg <=1key >= 0.70",
                "synth_holdout_px_mae": ho_mae, "gimp_avg_px_mae": avg_px,
                "gimp_avg_le1key_rate": avg_le1, "pass": accept},
        },
        "results": {k: v["metrics"] for k, v in results.items()},
        "rows": {k: v["rows"] for k, v in results.items()},
        "verdict": "664-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[acceptance]", json.dumps(res["meta"]["acceptance_m660"], ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
