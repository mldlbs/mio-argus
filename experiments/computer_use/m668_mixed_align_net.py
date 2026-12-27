"""M668 (user-directed: only stop when goal achieved): mixed-domain compact flip-equivariant
cross-correlation alignment network. Train on synthetic 5000 (base 2000 + base_extra 3000)
+ expanded training-domain 521 = 5521 pairs (hard assert no gimp); eval synthetic base/holdout
and GIMP seed60/61/62 offline eval-only with flip TTA. 0 collection.
Prereg: results/paper/M668_PREREG.md.
"""
import json
import math
import random
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = Path(r"D:\work\code\nanoGPT")
SYNTH = ROOT / "artifacts/computer_use/m5v/synth/m658"
MANIFEST = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/expanded_seed63_manifest.json"
OUT = ROOT / "results/computer_use/m668_mixed_align_net.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_mixed_align_m668.pt"
W, H = 392, 248
K = 24  # feature cells at stride 2 -> +-48 px
FFT_N = 256
EPOCHS = 30
BATCH = 32


def clamp_dose(v):
    return int(max(-15, min(15, int(round(v)))))


class AlignNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.enc = nn.Sequential(
            nn.Conv2d(3, 24, 5, stride=2, padding=2), nn.ReLU(inplace=True),
            nn.Conv2d(24, 32, 3, stride=1, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(32, 48, 3, stride=1, padding=1), nn.ReLU(inplace=True),
        )
        self.refine = nn.Sequential(
            nn.Conv2d(144, 48, 3, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(48, 32, 3, padding=1), nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(32, 1),
        )
        self.K = K
        self.register_buffer("shift_grid", torch.arange(-K, K + 1, dtype=torch.float32) * 2.0)
        ys = torch.linspace(-1, 1, H // 2)
        xs = torch.linspace(-1, 1, W // 2)
        gy, gx = torch.meshgrid(ys, xs, indexing="ij")
        self.register_buffer("base_grid", torch.stack([gx, gy], dim=-1).unsqueeze(0))

    def forward(self, cur, tgt, return_coarse=False):
        fc = self.enc(cur)
        ft = self.enc(tgt)
        B, C, Hf, Wf = fc.shape
        # cross-correlation r[s] = sum_x fc(x) ft(x+s) via zero-padded FFT along width
        # rfft over last dim with n=FFT_N (no circular wrap for |s| < Wf)
        Fc = torch.fft.rfft(fc, n=FFT_N, dim=-1)
        Ft = torch.fft.rfft(ft, n=FFT_N, dim=-1)
        cc = torch.fft.irfft(torch.conj(Fc) * Ft, n=FFT_N, dim=-1)  # [B,C,Hf,FFT_N]
        cc = cc.sum(dim=(1, 2)) / (C * Hf)  # [B,FFT_N]
        idx = torch.tensor([(s if s >= 0 else FFT_N + s) for s in range(-K, K + 1)],
                           device=fc.device, dtype=torch.long)
        logits = cc.index_select(1, idx)  # [B, 2K+1]
        probs = torch.softmax(logits, dim=1)
        coarse_px = (probs * self.shift_grid.unsqueeze(0)).sum(dim=1)
        shift_feat = coarse_px / 2.0
        grid = self.base_grid.expand(B, -1, -1, -1).clone()
        grid[..., 0] = grid[..., 0] + (shift_feat.view(B, 1, 1) * (2.0 / (Wf - 1)))
        ft_al = F.grid_sample(ft, grid, mode="bilinear", padding_mode="border", align_corners=True)
        rin = torch.cat([fc, ft_al, fc - ft_al], dim=1)
        res_px = self.refine(rin).squeeze(1)
        total_px = coarse_px + res_px
        if return_coarse:
            return total_px / W, coarse_px / W
        return total_px / W


def load_pairs(records):
    n = len(records)
    cur = torch.empty((n, 3, H, W), dtype=torch.uint8)
    tgt = torch.empty((n, 3, H, W), dtype=torch.uint8)
    ys, recs = [], []
    kept = 0
    for r in records:
        a = cv2.imread(str(ROOT / r["current_png"]))
        b = cv2.imread(str(ROOT / r["target_png"]))
        if a is None or b is None:
            continue
        a = cv2.cvtColor(a, cv2.COLOR_BGR2RGB)
        b = cv2.cvtColor(b, cv2.COLOR_BGR2RGB)
        if a.shape[:2] != (H, W):
            a = cv2.resize(a, (W, H))
        if b.shape[:2] != (H, W):
            b = cv2.resize(b, (W, H))
        cur[kept] = torch.from_numpy(np.ascontiguousarray(a)).permute(2, 0, 1)
        tgt[kept] = torch.from_numpy(np.ascontiguousarray(b)).permute(2, 0, 1)
        ys.append(float(r["d_norm"]))
        recs.append(r)
        kept += 1
    return cur[:kept].contiguous(), tgt[:kept].contiguous(), torch.tensor(ys, dtype=torch.float32), recs


def norm_batch(x_uint8):
    return x_uint8.float().div(255.0).sub(0.5).div(0.5)


def predict_all(model, cur_u8, tgt_u8, dev, bs=32, flip_tta=True, want_coarse=False):
    outs, coarses = [], []
    with torch.no_grad():
        for i in range(0, cur_u8.shape[0], bs):
            c = norm_batch(cur_u8[i:i + bs]).to(dev)
            t = norm_batch(tgt_u8[i:i + bs]).to(dev)
            if want_coarse:
                d, dc = model(c, t, return_coarse=True)
            else:
                d = model(c, t)
            if flip_tta:
                cf = torch.flip(c, dims=[-1])
                tf = torch.flip(t, dims=[-1])
                if want_coarse:
                    df, dcf = model(cf, tf, return_coarse=True)
                    d = 0.5 * (d - df)
                    dc = 0.5 * (dc - dcf)
                else:
                    df = model(cf, tf)
                    d = 0.5 * (d - df)
            outs.append(d.cpu().numpy())
            if want_coarse:
                coarses.append(dc.cpu().numpy())
    out = np.concatenate(outs) if outs else np.array([])
    if want_coarse:
        return out, np.concatenate(coarses)
    return out


def eval_metrics(records, preds, coarse_preds=None):
    rows = []
    for k, (r, d_pred) in enumerate(zip(records, preds)):
        d_true = float(r["d_true"] if "d_true" in r else r["d_norm"])
        pkk = float(r["pkk"])
        true_keys = float(r["true_keys"])
        err_px = abs(float(d_pred) - d_true) * W
        err_keys = err_px / pkk
        pred_keys = float(d_pred) * W / pkk
        row = {"task": r.get("task", r.get("id")), "d_true": round(d_true, 6), "d_pred": round(float(d_pred), 6),
               "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
               "pred_keys": round(pred_keys, 3), "true_keys": true_keys,
               "pkk": round(pkk, 5), "le1key": bool(err_keys <= 1.0),
               "clamp_err": abs(clamp_dose(pred_keys) - clamp_dose(true_keys))}
        if coarse_preds is not None:
            row["coarse_err_px"] = round(abs(float(coarse_preds[k]) - d_true) * W, 4)
        rows.append(row)
    n = len(rows)
    if n == 0:
        return {"n": 0}, rows
    out = {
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
    if coarse_preds is not None:
        out["coarse_only_px_mae"] = round(sum(r["coarse_err_px"] for r in rows) / n, 4)
    return out, rows


def main():
    t_all = time.time()
    dev = torch.device("cuda")
    torch.manual_seed(0)
    np.random.seed(0)
    random.seed(0)

    base_manifest = json.loads((SYNTH / "base_manifest.json").read_text(encoding="utf-8"))
    extra_manifest = json.loads((SYNTH / "base_extra_manifest.json").read_text(encoding="utf-8"))
    hold_manifest = json.loads((SYNTH / "holdout_manifest.json").read_text(encoding="utf-8"))
    exp_manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))["samples"]
    assert len(base_manifest) == 2000, len(base_manifest)
    assert len(extra_manifest) == 3000, len(extra_manifest)
    assert len(exp_manifest) == 521, len(exp_manifest)
    assert not any("gimp" in json.dumps(r).lower() for r in base_manifest + extra_manifest + exp_manifest)
    print(f"[data] base={len(base_manifest)} extra={len(extra_manifest)} exp={len(exp_manifest)} "
          f"holdout={len(hold_manifest)}", flush=True)

    cur_b, tgt_b, y_b, base_recs = load_pairs(base_manifest)
    print(f"[load] base {round(time.time()-t_all,1)}s", flush=True)
    cur_e, tgt_e, y_e, extra_recs = load_pairs(extra_manifest)
    print(f"[load] extra {round(time.time()-t_all,1)}s", flush=True)
    cur_x, tgt_x, y_x, exp_recs = load_pairs(exp_manifest)
    print(f"[load] expanded {round(time.time()-t_all,1)}s", flush=True)
    cur_tr = torch.cat([cur_b, cur_e, cur_x], dim=0)
    tgt_tr = torch.cat([tgt_b, tgt_e, tgt_x], dim=0)
    y_tr = torch.cat([y_b, y_e, y_x], dim=0)
    del cur_e, tgt_e, cur_x, tgt_x
    print(f"[load] train total {cur_tr.shape[0]} pairs {round(time.time()-t_all,1)}s", flush=True)
    cur_ho, tgt_ho, y_ho, hold_recs = load_pairs(hold_manifest)
    print(f"[load] holdout {round(time.time()-t_all,1)}s", flush=True)

    # GIMP offline sets (eval only)
    dt60 = json.loads((ROOT / "results/computer_use/m636_translation_tta_study.json").read_text(encoding="utf-8"))
    rm60 = {int(r["task"]): r for r in dt60["rows"]["seed60"]["five_12345"]["shift0"]}
    c60 = json.loads((ROOT / "results/computer_use/m551_phase1_gimp_collection.json").read_text(encoding="utf-8"))
    dt61 = json.loads((ROOT / "results/computer_use/m624_gimp_seed61_eval_frozen_configs.json").read_text(encoding="utf-8"))
    rm61 = {int(r["task"]): r for r in dt61["holdout_gimp_seed61_variants"]["five_12345_tta"]["rows"]}
    c61 = json.loads((ROOT / "results/computer_use/m623_gimp_seed61_eval_collection.json").read_text(encoding="utf-8"))
    dt62 = json.loads((ROOT / "results/computer_use/m633_gimp_seed62_eval_frozen_configs.json").read_text(encoding="utf-8"))
    rm62 = {int(r["task"]): r for r in dt62["holdout_gimp_seed62_variants"]["five_12345_tta"]["rows"]}
    c62 = json.loads((ROOT / "results/computer_use/m632_gimp_seed62_eval_collection.json").read_text(encoding="utf-8"))

    def gimp_records(coll, rm):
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

    gimp_recs = {"seed60": gimp_records(c60, rm60), "seed61": gimp_records(c61, rm61),
                 "seed62": gimp_records(c62, rm62)}
    gimp_data = {}
    for name, recs in gimp_recs.items():
        gimp_data[name] = load_pairs(recs)
    print(f"[load] gimp ready {round(time.time()-t_all,1)}s", flush=True)

    model = AlignNet().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] compact mixed AlignNet params={n_params}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    hist = []
    n = cur_tr.shape[0]
    t0 = time.time()
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(n)
        tot, nb = 0.0, 0
        for i in range(0, n, BATCH):
            idx = perm[i:i + BATCH]
            c = norm_batch(cur_tr[idx]).to(dev)
            t = norm_batch(tgt_tr[idx]).to(dev)
            yb = (y_tr[idx] * W).to(dev)
            fm = torch.rand(c.shape[0], device=dev) < 0.5
            if fm.any():
                c[fm] = torch.flip(c[fm], dims=[-1])
                t[fm] = torch.flip(t[fm], dims=[-1])
                yb[fm] = -yb[fm]
            pred_norm = model(c, t)
            loss = F.mse_loss(pred_norm * W, yb)
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        avg = round(tot / nb, 5)
        if ep == 0 or (ep + 1) % 5 == 0 or ep == EPOCHS - 1:
            hist.append({"epoch": ep + 1, "mse_px": avg})
            print(f"[epoch {ep+1}/{EPOCHS}] mse_px={avg} elapsed={round(time.time()-t0,1)}s", flush=True)
    train_s = round(time.time() - t0, 1)
    model.eval()
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "M668MixedAlignNet", "n_params": n_params,
                "K": K, "epochs": EPOCHS, "batch": BATCH, "lr": 1e-3, "version": "m668_mixed_align"}, CKPT)
    print(f"[train] done {train_s}s params={n_params}", flush=True)

    t_eval = time.time()
    all_res = {}
    for name, (cu, tu, recs) in [("synthetic_base_2000", (cur_b, tgt_b, base_recs)),
                                 ("synthetic_holdout_600", (cur_ho, tgt_ho, hold_recs))]:
        preds, coarse = predict_all(model, cu, tu, dev, want_coarse=True)
        m, rows = eval_metrics(recs, preds, coarse)
        all_res[name] = {"metrics": m, "rows": rows[:50]}
        print(f"== {name} ==", json.dumps(m, ensure_ascii=False), flush=True)
        if name == "synthetic_holdout_600":
            keep = [i for i, r in enumerate(recs) if abs(float(r["d_norm"]) * W) <= 40.0]
            recs_r = [recs[i] for i in keep]
            preds_r = preds[keep]
            coarse_r = coarse[keep]
            m_r, rows_r = eval_metrics(recs_r, preds_r, coarse_r)
            all_res["synthetic_holdout_600_realistic"] = {"metrics": m_r, "rows": rows_r[:50]}
            print("== synthetic_holdout_600_realistic ==", json.dumps(m_r, ensure_ascii=False), flush=True)
    for name, recs in gimp_recs.items():
        cu, tu, _, recs2 = gimp_data[name]
        preds, coarse = predict_all(model, cu, tu, dev, want_coarse=True)
        m, rows = eval_metrics(recs2, preds, coarse)
        all_res[name] = {"metrics": m, "rows": rows}
        print(f"== {name} ==", json.dumps(m, ensure_ascii=False), flush=True)

    ho_r_mae = all_res["synthetic_holdout_600_realistic"]["metrics"]["visual_err_px_mae"]
    ho_mae = all_res["synthetic_holdout_600"]["metrics"]["visual_err_px_mae"]
    gimp_maes = [all_res[k]["metrics"]["visual_err_px_mae"] for k in ["seed60", "seed61", "seed62"]]
    gimp_le1s = [all_res[k]["metrics"]["visual_le1key_rate"] for k in ["seed60", "seed61", "seed62"]]
    avg_gimp_px = round(float(np.mean(gimp_maes)), 4)
    avg_gimp_le1 = round(float(np.mean(gimp_le1s)), 4)
    accept = bool(ho_r_mae <= 0.25 and avg_gimp_px <= 0.15 and avg_gimp_le1 >= 0.70)
    res = {
        "status": "ok",
        "meta": {
            "note": "M668 user-directed mixed-domain compact flip-equivariant FFT cross-correlation alignment "
                    "network (Siamese conv stride2 368x124x48 x 196x124x48; FFT global x-correlation K=24 feature "
                    "cells=+-48px soft-argmax; grid_sample coarse align; conv refine residual); trained 30 epochs "
                    "on 5521 pairs (synthetic base 2000 + base_extra 3000 + expanded training-domain 521; hard assert "
                    "no gimp) with online horizontal flip p=0.5; eval flip TTA on synthetic base/holdout(all+realistic "
                    "|d_px|<=40) and GIMP seed60/61/62 offline eval-only no tuning; 0 collect",
            "params": n_params, "epochs": EPOCHS, "batch": BATCH, "lr": 1e-3,
            "n_train_pairs": int(cur_tr.shape[0]),
            "train_seconds": train_s, "eval_seconds": round(time.time() - t_eval, 1),
            "elapsed_seconds": round(time.time() - t_all, 1),
            "loss_history": hist,
            "acceptance_m660": {
                "thresholds": "synthetic holdout realistic px MAE <= 0.25 AND GIMP avg px MAE <= 0.15 AND "
                              "GIMP avg <=1key >= 0.70",
                "synth_holdout_realistic_px_mae": ho_r_mae,
                "synth_holdout_all_px_mae": ho_mae,
                "gimp_avg_px_mae": avg_gimp_px,
                "gimp_avg_le1key_rate": avg_gimp_le1, "pass": accept,
            },
        },
        "results": {k: v["metrics"] for k, v in all_res.items()},
        "rows": {k: v["rows"] for k, v in all_res.items()},
        "verdict": "668-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[acceptance]", json.dumps(res["meta"]["acceptance_m660"], ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
