"""M695: end-to-end fine-tune Florence-2-base DaViT vision tower (90.4M) +
lightweight upsample per-word 80-ch heatmap head (289k) on 512x288 UI crops.
Total 90,657,104 params < 1e8. Same M687 data/eval crops. 1 training run, 0 collection.
Run with artifacts/audit_env python (transformers 4.51.3 + timm_stub offline).
Prereg: results/paper/M695_PREREG.md.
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
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from transformers import AutoModelForCausalLM  # noqa: E402

import m687_crop_v5_capacity_aug as M687  # noqa: E402

OUT = ROOT / "results/computer_use/m695_davit_e2e_finetune_crop.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m695_davit_ft.pt"
HF_SNAP = Path(os.environ["USERPROFILE"]) / ".cache/huggingface/hub/models--microsoft--Florence-2-base/snapshots"
CW, CH = 512, 288
CELL = 4
GW, GH = CW // CELL, CH // CELL  # 128 x 72
VOCAB_TOP = 80
EPOCHS = 10
BATCH = 8
LR_BACKBONE = 1e-5
LR_HEAD = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
TRAIN_EVAL_SAMPLE_ANNS = 400
MAX_TRAIN_SECONDS = 60 * 60  # hard guard inside batch loop: stop training at 60min, leaving eval margin (<90min cap)
EVAL_BATCH = 16


class DavitHead(nn.Module):
    def __init__(self, vocab=VOCAB_TOP, emb=128):
        super().__init__()
        self.proj = nn.Conv2d(1024, emb, 1)
        self.refine = nn.Sequential(nn.Conv2d(emb, emb, 3, padding=1), nn.ReLU(inplace=True))
        self.head = nn.Conv2d(emb, vocab, 1)

    def forward(self, feats):
        B = feats.shape[0]
        f = feats.view(B, 9, 16, 1024).permute(0, 3, 1, 2).contiguous()
        x = F.relu(self.proj(f))
        x = F.interpolate(x, size=(GH, GW), mode="bilinear", align_corners=False)
        x = self.refine(x)
        return self.head(x)


class DavitFineTune(nn.Module):
    def __init__(self, vt, vocab=VOCAB_TOP):
        super().__init__()
        self.vt = vt
        self.head = DavitHead(vocab)

    def forward(self, x):
        return self.head(self.vt.forward_features_unpool(x))


def boxes_to_target(boxes):
    B = boxes.shape[0]
    cx = (boxes[:, 0] + boxes[:, 2] / 2.0) / CELL
    cy = (boxes[:, 1] + boxes[:, 3] / 2.0) / CELL
    ys = torch.arange(GH, device=boxes.device, dtype=torch.float32).view(1, GH, 1)
    xs = torch.arange(GW, device=boxes.device, dtype=torch.float32).view(1, 1, GW)
    return torch.exp(-((xs - cx.view(B, 1, 1)) ** 2 + (ys - cy.view(B, 1, 1)) ** 2) / (2 * 1.0 ** 2))


def eval_crops_ft(model, bank, crops, dev, amp_dtype, bs=EVAL_BATCH):
    from collections import Counter
    model.eval()
    rows = []
    with torch.no_grad():
        for i in range(0, len(crops), bs):
            chunk = crops[i:i + bs]
            xs = [bank[c["screen"]][:, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW] for c in chunk]
            xb = M687.norm(torch.stack(xs)).to(dev)
            widx = torch.tensor([c["word_idx"] for c in chunk], device=dev)
            with torch.autocast(device_type="cuda", dtype=amp_dtype):
                logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), widx].float()
            pred = sel.view(sel.shape[0], -1).argmax(dim=1).cpu().numpy()
            for k, c in enumerate(chunk):
                row_, col_ = divmod(int(pred[k]), GW)
                px, py = (col_ + 0.5) * CELL, (row_ + 0.5) * CELL
                bx, by, bw, bh = c["box"]
                hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
                rows.append({"app": c["app"], "state": c["state"], "set": c["set"], "label": c["label"],
                             "box": c["box"], "pred_xy": [round(px, 1), round(py, 1)], "hit": hit,
                             "area_frac": c["area_frac"]})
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


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    amp_dtype = torch.bfloat16 if (dev.type == "cuda" and torch.cuda.is_bf16_supported()) else torch.float16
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
    snapshot = str(list(HF_SNAP.iterdir())[0])
    print(f"[model] loading Florence DaViT {snapshot}", flush=True)
    t_load = time.time()
    fm = AutoModelForCausalLM.from_pretrained(snapshot, trust_remote_code=True, local_files_only=True,
                                              torch_dtype=torch.float32)
    vt = fm.vision_tower
    del fm
    if dev.type == "cuda":
        torch.cuda.empty_cache()
    model = DavitFineTune(vt, V).to(dev)
    for p in model.vt.parameters():
        p.requires_grad_(True)
    vt_params = sum(p.numel() for p in model.vt.parameters())
    head_params = sum(p.numel() for p in model.head.parameters())
    total = vt_params + head_params
    print(f"[model] vt_params={vt_params} head_params={head_params} total={total} loaded {round(time.time()-t_load,1)}s "
          f"amp={amp_dtype}", flush=True)
    opt = torch.optim.Adam([
        {"params": model.vt.parameters(), "lr": LR_BACKBONE},
        {"params": model.head.parameters(), "lr": LR_HEAD},
    ])
    gen = torch.Generator(device=dev)
    gen.manual_seed(SEED)
    rng = np.random.RandomState(SEED)
    hist = []
    t_train = time.time()
    epochs_done = 0
    for ep in range(EPOCHS):
        model.train()
        n_sel = min(MAX_TRAIN_ANN_PER_EP, len(train_s))
        idx = rng.choice(len(train_s), size=n_sel, replace=False)
        crops = []
        for j in idx:
            smp = train_s[int(j)]
            r = M687.sample_crop_aug(rng, smp["rect"])
            if r is None:
                continue
            x0, y0, rw, rh, box = r
            crops.append({"screen": smp["screen"], "word_idx": smp["word_idx"], "x0": x0, "y0": y0,
                          "rw": rw, "rh": rh, "box": box})
        rng.shuffle(crops)
        tot, nb = 0.0, 0
        guard_hit = False
        for i in range(0, len(crops), BATCH):
            if (time.time() - t_train) > MAX_TRAIN_SECONDS:
                guard_hit = True
                break
            chunk = crops[i:i + BATCH]
            xs = []
            for c in chunk:
                im = bank[c["screen"]][:, c["y0"]:c["y0"] + c["rh"], c["x0"]:c["x0"] + c["rw"]]
                if c["rw"] != CW or c["rh"] != CH:
                    im = F.interpolate(im.unsqueeze(0).float(), size=(CH, CW), mode="bilinear",
                                       align_corners=False).squeeze(0).clamp(0, 255).to(torch.uint8)
                xs.append(im)
            xb = M687.norm(torch.stack(xs)).to(dev)
            xb = M687.aug_batch(xb, gen)
            bb = torch.tensor([c["box"] for c in chunk], dtype=torch.float32, device=dev)
            wb = torch.tensor([c["word_idx"] for c in chunk], dtype=torch.long, device=dev)
            tgt = boxes_to_target(bb)
            with torch.autocast(device_type="cuda", dtype=amp_dtype):
                logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), wb].float()
            loss = F.binary_cross_entropy_with_logits(sel, tgt, pos_weight=torch.tensor([POS_W], device=dev))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(chunk)
            nb += len(chunk)
        epochs_done = ep + 1
        avg = round(tot / max(1, nb), 5)
        hist.append({"epoch": ep + 1, "bce": avg, "steps": (nb + BATCH - 1) // BATCH,
                     "guard_hit": guard_hit})
        elapsed = time.time() - t_train
        print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} crops={nb} elapsed={round(elapsed,1)}s guard_hit={guard_hit}",
              flush=True)
        if guard_hit:
            print(f"[guard] train elapsed {round(elapsed,1)}s > {MAX_TRAIN_SECONDS}s mid-epoch; stopping",
                  flush=True)
            break
    train_sec = round(time.time() - t_train, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "DavitFineTune", "n_params_head": head_params,
                "n_params_vt": vt_params, "n_params_total": total, "vocab": vocab, "vocab_map": vmap,
                "crop": [CW, CH], "cell": CELL, "epochs_planned": EPOCHS, "epochs_done": epochs_done,
                "batch": BATCH, "lr_backbone": LR_BACKBONE, "lr_head": LR_HEAD, "seed": SEED,
                "version": "m695_davit_e2e_ft"}, CKPT)
    print(f"[train] done {train_sec}s epochs={epochs_done}", flush=True)
    eval_rng = np.random.RandomState(SEED + 29)
    hold_crops = M687.make_eval_crops(hold_s, eval_rng)
    tr_samp = train_s
    if len(tr_samp) > TRAIN_EVAL_SAMPLE_ANNS:
        sel = sorted(eval_rng.choice(len(tr_samp), size=TRAIN_EVAL_SAMPLE_ANNS, replace=False).tolist())
        tr_samp = [tr_samp[i] for i in sel]
    train_eval_crops = M687.make_eval_crops(tr_samp, eval_rng)
    t_ev = time.time()
    ev_hold = eval_crops_ft(model, bank, hold_crops, dev, amp_dtype)
    ev_train = eval_crops_ft(model, bank, train_eval_crops, dev, amp_dtype)
    eval_sec = round(time.time() - t_ev, 1)
    print("[holdout crops]", {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")}, flush=True)
    print("[train sanity]", {k: ev_train[k] for k in ("overall", "by_app")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M695 end-to-end fine-tune Florence-2-base DaViT vision tower (90,368,000 params) + "
                            "DavitHead (289,104; total 90,657,104 <1e8) on 512x288 UI crops; M687 data protocol "
                            "(77 screens/1876 train anns/111 holdout SumatraPDF, vocab80), per epoch <=1400 random "
                            "annotations with M687 mild aug, batch8, bf16 autocast, 10 epochs planned, Adam param "
                            "groups backbone lr1e-5/head lr1e-3, seed0; eval exact M687 eval crops holdout 333 + "
                            "train sanity 1200; 1 train, 0 collect",
                    "params_vt": vt_params, "params_head": head_params, "params_total": total,
                    "vocab_size": V, "epochs_planned": EPOCHS, "epochs_done": epochs_done,
                    "batch": BATCH, "lr_backbone": LR_BACKBONE, "lr_head": LR_HEAD, "seed": SEED,
                    "max_train_ann_per_epoch": MAX_TRAIN_ANN_PER_EP, "pos_weight": POS_W,
                    "n_holdout_crops": len(hold_crops), "n_train_eval_crops": len(train_eval_crops),
                    "train_seconds": train_sec, "eval_seconds": eval_sec,
                    "elapsed_seconds": round(time.time() - t_all, 1),
                    "loss_history": hist},
           "results": {"holdout_apps_crops": {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")},
                       "train_apps_crops_sanity": {k: ev_train[k] for k in ("overall", "by_app", "hit_label_counts")}},
           "hits": {"holdout": ev_hold["hits_sample"], "train": ev_train["hits_sample"]},
           "verdict": "695-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 695-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
