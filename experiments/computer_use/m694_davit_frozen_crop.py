"""M694: frozen Florence-2-base DaViT vision tower (90.4M) features + lightweight
upsample per-word 80-ch heatmap head (~0.29M trainable; total ~90.66M <1e8) for
screenshot-only crop grounding. Uses M687 exact data/eval crops. 1 head training run,
0 collection. Run with artifacts/audit_env python (transformers 4.51.3 + timm_stub).
Prereg: results/paper/M694_PREREG.md.
"""
import json
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use" / "timm_stub"))
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoModelForCausalLM  # noqa: E402

import m687_crop_v5_capacity_aug as M687  # noqa: E402

OUT = ROOT / "results/computer_use/m694_davit_frozen_crop.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m694_davit_head.pt"
HF_SNAP = Path(os.environ["USERPROFILE"]) / ".cache/huggingface/hub/models--microsoft--Florence-2-base/snapshots"
CW, CH = 512, 288
CELL = 4
GW, GH = CW // CELL, CH // CELL  # 128 x 72
VOCAB_TOP = 80
TRAIN_EPOCHS = 15
BATCH = 64
LR = 1e-3
SEED = 0
POS_W = 20.0
CROPS_PER_ANN = 3
TRAIN_EVAL_SAMPLE_ANNS = 400


class DavitHead(nn.Module):
    def __init__(self, vocab=VOCAB_TOP, emb=128):
        super().__init__()
        self.proj = nn.Conv2d(1024, emb, 1)
        self.refine = nn.Sequential(nn.Conv2d(emb, emb, 3, padding=1), nn.ReLU(inplace=True))
        self.head = nn.Conv2d(emb, vocab, 1)

    def forward(self, feats):
        # feats: [B,144,1024] tokens row-major (9x16)
        B = feats.shape[0]
        f = feats.float().view(B, 9, 16, 1024).permute(0, 3, 1, 2).contiguous()  # [B,1024,9,16]
        x = F.relu(self.proj(f))
        x = F.interpolate(x, size=(GH, GW), mode="bilinear", align_corners=False)
        x = self.refine(x)
        return self.head(x)  # [B,V,72,128]


def extract_features(vt, xb_u8, dev, bs=32):
    # xb_u8: [N,3,H,W] uint8 -> normalized [-1,1] -> frozen DaViT tokens [N,144,1024] float16 cpu
    outs = []
    with torch.no_grad():
        for i in range(0, xb_u8.shape[0], bs):
            x = xb_u8[i:i + bs].float().div(255.0).sub(0.5).div(0.5).to(dev)
            f = vt.forward_features_unpool(x)  # [B,tokens,1024]
            outs.append(f.to(torch.float16).cpu())
    return torch.cat(outs, dim=0)


def boxes_to_target(boxes):
    B = boxes.shape[0]
    cx = (boxes[:, 0] + boxes[:, 2] / 2.0) / CELL
    cy = (boxes[:, 1] + boxes[:, 3] / 2.0) / CELL
    ys = torch.arange(GH, device=boxes.device, dtype=torch.float32).view(1, GH, 1)
    xs = torch.arange(GW, device=boxes.device, dtype=torch.float32).view(1, 1, GW)
    return torch.exp(-((xs - cx.view(B, 1, 1)) ** 2 + (ys - cy.view(B, 1, 1)) ** 2) / (2 * 1.0 ** 2))


def eval_crops(model, feats, crops, dev, bs=64):
    model.eval()
    rows = []
    with torch.no_grad():
        for i in range(0, len(crops), bs):
            chunk = crops[i:i + bs]
            fb = feats[i:i + bs].to(dev)
            widx = torch.tensor([c["word_idx"] for c in chunk], device=dev)
            logits = model(fb)
            sel = logits[torch.arange(logits.shape[0], device=dev), widx]
            pred = sel.view(sel.shape[0], -1).argmax(dim=1).cpu().numpy()
            for k, c in enumerate(chunk):
                row_, col_ = divmod(int(pred[k]), GW)
                px, py = (col_ + 0.5) * CELL, (row_ + 0.5) * CELL
                bx, by, bw, bh = c["box"]
                hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
                rows.append({"app": c["app"], "state": c["state"], "set": c["set"], "label": c["label"],
                             "box": c["box"], "pred_xy": [round(px, 1), round(py, 1)], "hit": hit,
                             "area_frac": c["area_frac"]})
    from collections import Counter
    n = len(rows)
    hits = sum(1 for r in rows if r["hit"])
    by_app = {}
    for app in sorted({r["app"] for r in rows}):
        sub = [r for r in rows if r["app"] == app]
        h2 = sum(1 for r in sub if r["hit"])
        by_app[app] = {"n": len(sub), "hit": h2, "hit_rate": round(h2 / max(1, len(sub)), 4)}
    return {"overall": {"n": n, "hit_n": hits, "hit_rate": round(hits / max(1, n), 4),
                        "chance_area_mean": round(float(np.mean([r["area_frac"] for r in rows])), 6) if rows else None},
            "by_app": by_app,
            "hit_label_counts": dict(Counter(r["label"] for r in rows if r["hit"]).most_common(25)),
            "hits_sample": [r for r in rows if r["hit"]][:50]}


def crop_tensors(bank, crops):
    xs = []
    for c in crops:
        im = bank[c["screen"]][:, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW]
        xs.append(im)
    return torch.stack(xs)


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    screens = M687.load_all_screens()
    vocab, cnt = M687.build_vocab(screens)
    vmap = {w: i for i, w in enumerate(vocab)}
    V = len(vocab)
    assert V == VOCAB_TOP, V
    bank, samples = M687.load_bank(screens, vmap)
    train_s = [s for s in samples if not s["is_holdout"]]
    hold_s = [s for s in samples if s["is_holdout"]]
    print(f"[data] vocab={V} screens={len(screens)} matched={len(samples)} train={len(train_s)} holdout={len(hold_s)}",
          flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    snapshot = str(list(HF_SNAP.iterdir())[0])
    print(f"[model] loading Florence DaViT {snapshot}", flush=True)
    t_load = time.time()
    fm = AutoModelForCausalLM.from_pretrained(snapshot, trust_remote_code=True, local_files_only=True,
                                              torch_dtype=torch.float32).to(dev)
    vt = fm.vision_tower
    for p in fm.parameters():
        p.requires_grad_(False)
    vt.eval()
    del fm
    torch.cuda.empty_cache()
    vt_params = sum(p.numel() for p in vt.parameters())
    print(f"[model] vt_params={vt_params} loaded {round(time.time()-t_load,1)}s", flush=True)

    # Build training crops (3 per train annotation, mild aug applied before feature extraction)
    gen = torch.Generator(device=dev)
    gen.manual_seed(SEED)
    rng = np.random.RandomState(SEED)
    train_crops = []
    for smp in train_s:
        for _ in range(CROPS_PER_ANN):
            r = M687.sample_crop_aug(rng, smp["rect"])
            if r is None:
                continue
            x0, y0, rw, rh, box = r
            train_crops.append({"screen": smp["screen"], "word_idx": smp["word_idx"], "x0": x0, "y0": y0,
                                "rw": rw, "rh": rh, "box": box})
    # extract features batchwise with on-the-fly resize+aug
    print(f"[features] extracting train crops={len(train_crops)}", flush=True)
    t_feat = time.time()
    train_feats = []
    B = 32
    for i in range(0, len(train_crops), B):
        chunk = train_crops[i:i + B]
        xs = []
        for c in chunk:
            im = bank[c["screen"]][:, c["y0"]:c["y0"] + c["rh"], c["x0"]:c["x0"] + c["rw"]]
            if c["rw"] != CW or c["rh"] != CH:
                im = F.interpolate(im.unsqueeze(0).float(), size=(CH, CW), mode="bilinear",
                                   align_corners=False).squeeze(0).clamp(0, 255).to(torch.uint8)
            xs.append(im)
        xu8 = torch.stack(xs)
        xu8 = M687.aug_batch(M687.norm(xu8).to(dev), gen).mul(0.5).add(0.5).clamp(0, 1).mul(255.0).round().to(torch.uint8).cpu()
        f = extract_features(vt, xu8, dev)
        train_feats.append(f)
        if (i // B) % 20 == 0:
            print(f"[features] {i}/{len(train_crops)} elapsed={round(time.time()-t_feat,1)}s", flush=True)
    train_feats = torch.cat(train_feats, dim=0)
    feat_sec = round(time.time() - t_feat, 1)
    print(f"[features] train done {tuple(train_feats.shape)} {feat_sec}s", flush=True)
    # Eval crops (exact M687 protocol)
    eval_rng = np.random.RandomState(SEED + 29)
    hold_crops = M687.make_eval_crops(hold_s, eval_rng)
    tr_samp = train_s
    if len(tr_samp) > TRAIN_EVAL_SAMPLE_ANNS:
        sel = sorted(eval_rng.choice(len(tr_samp), size=TRAIN_EVAL_SAMPLE_ANNS, replace=False).tolist())
        tr_samp = [tr_samp[i] for i in sel]
    train_eval_crops = M687.make_eval_crops(tr_samp, eval_rng)
    t_fe = time.time()
    hold_feats = extract_features(vt, crop_tensors(bank, hold_crops), dev)
    train_eval_feats = extract_features(vt, crop_tensors(bank, train_eval_crops), dev)
    print(f"[features] eval extracted hold={len(hold_crops)} train={len(train_eval_crops)} {round(time.time()-t_fe,1)}s",
          flush=True)
    # Head training on cached features
    model = DavitHead(V).to(dev)
    head_params = sum(p.numel() for p in model.parameters())
    print(f"[model] head_params={head_params} total={vt_params+head_params}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    w_tr = torch.tensor([c["word_idx"] for c in train_crops], dtype=torch.long)
    b_tr = torch.tensor([c["box"] for c in train_crops], dtype=torch.float32)
    ft_gen = torch.Generator(device=dev)
    ft_gen.manual_seed(SEED)
    hist = []
    t_train = time.time()
    n = train_feats.shape[0]
    for ep in range(TRAIN_EPOCHS):
        model.train()
        perm = torch.randperm(n)
        tot, nb = 0.0, 0
        for i in range(0, n, BATCH):
            idx = perm[i:i + BATCH]
            fb = train_feats[idx].to(dev)
            wb = w_tr[idx].to(dev)
            bb = b_tr[idx].to(dev)
            # small feature noise augmentation
            fb = fb + torch.randn(fb.shape, device=dev, dtype=fb.dtype, generator=ft_gen) * 0.01
            tgt = boxes_to_target(bb)
            logits = model(fb)
            sel = logits[torch.arange(logits.shape[0], device=dev), wb]
            loss = F.binary_cross_entropy_with_logits(sel, tgt, pos_weight=torch.tensor([POS_W], device=dev))
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        avg = round(tot / max(1, nb), 5)
        hist.append({"epoch": ep + 1, "bce": avg})
        if ep == 0 or (ep + 1) % 5 == 0 or ep == TRAIN_EPOCHS - 1:
            print(f"[head epoch {ep+1}/{TRAIN_EPOCHS}] bce={avg} elapsed={round(time.time()-t_train,1)}s", flush=True)
    train_sec = round(time.time() - t_train, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"head_state_dict": model.state_dict(), "arch": "DavitHead", "n_params_head": head_params,
                "n_params_vt": vt_params, "vocab": vocab, "vocab_map": vmap, "crop": [CW, CH], "cell": CELL,
                "epochs": TRAIN_EPOCHS, "batch": BATCH, "lr": LR, "version": "m694_davit_head"}, CKPT)
    ev_hold = eval_crops(model, hold_feats, hold_crops, dev)
    ev_train = eval_crops(model, train_eval_feats, train_eval_crops, dev)
    print("[holdout crops]", {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")}, flush=True)
    print("[train sanity]", {k: ev_train[k] for k in ("overall", "by_app")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M694 frozen Florence-2-base DaViT vision tower (90,368,000 params) features + lightweight "
                            "upsample per-word 80-ch head (~0.29M trainable; total <1e8) for 512x288 crop grounding; "
                            "merged 77 screens/1876 train annotations vocab80, 3 aug crops/annotation cached features, "
                            "head 15 epochs batch64 lr1e-3 seed0; eval exact M687 eval crops holdout SumatraPDF 333 + "
                            "train sanity 1200; 1 training run (head), 0 collection",
                    "params_vt": vt_params, "params_head": head_params, "params_total": vt_params + head_params,
                    "vocab_size": V, "epochs": TRAIN_EPOCHS, "batch": BATCH, "lr": LR,
                    "n_train_crops": len(train_crops), "n_holdout_crops": len(hold_crops),
                    "n_train_eval_crops": len(train_eval_crops),
                    "feature_extract_train_seconds": feat_sec, "head_train_seconds": train_sec,
                    "elapsed_seconds": round(time.time() - t_all, 1),
                    "loss_history": hist},
           "results": {"holdout_apps_crops": {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")},
                       "train_apps_crops_sanity": {k: ev_train[k] for k in ("overall", "by_app", "hit_label_counts")}},
           "hits": {"holdout": ev_hold["hits_sample"], "train": ev_train["hits_sample"]},
           "verdict": "694-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 694-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
