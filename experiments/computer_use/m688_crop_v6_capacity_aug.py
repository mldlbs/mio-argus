"""M688: crop grounding v6 - larger CNN (~0.58M params) + stronger augmentation
(scale 0.85-1.15, rotation +-3deg, brightness/contrast 0.7-1.3, noise 0.03, blur p=0.3,
random posterize) on merged 77 screens/1876 train annotations (vocab80). 40 epochs.
Eval holdout SumatraPDF crops + train sanity. 1 training run, 0 collection.
Prereg: results/paper/M688_PREREG.md.
"""
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

import sys
ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687

OUT = ROOT / "results/computer_use/m688_crop_v6.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m688_crop_v6.pt"
CW, CH = 512, 288
CELL = 4
EPOCHS = 40
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
TRAIN_EVAL_SAMPLE_ANNS = 400


class GuiGroundV6(nn.Module):
    def __init__(self, vocab=80):
        super().__init__()
        self.enc = nn.Sequential(
            nn.Conv2d(3, 48, 5, stride=2, padding=2), nn.ReLU(inplace=True),
            nn.Conv2d(48, 96, 3, stride=2, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(96, 128, 3, stride=1, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(128, 160, 3, stride=1, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(160, 160, 3, stride=1, padding=1), nn.ReLU(inplace=True),
        )
        self.head = nn.Conv2d(160, vocab, 1)

    def forward(self, img):
        return self.head(self.enc(img))


def sample_crop_v6(rng, rect):
    u = float(rng.uniform(0.85, 1.15))
    rw = max(64, int(round(CW * u)))
    rh = max(36, int(round(CH * u)))
    r = M687.sample_crop_fixed(rng, rect, rw, rh)
    if r is None:
        return None
    x0, y0, box = r
    sx, sy = CW / float(rw), CH / float(rh)
    box2 = [box[0] * sx, box[1] * sy, box[2] * sx, box[3] * sy]
    return x0, y0, rw, rh, box2


def aug_v6(xb, gen):
    B = xb.shape[0]
    dev = xb.device
    bright = torch.empty(B, 1, 1, 1, device=dev).uniform_(0.7, 1.3, generator=gen)
    contrast = torch.empty(B, 1, 1, 1, device=dev).uniform_(0.7, 1.3, generator=gen)
    mean = xb.mean(dim=(1, 2, 3), keepdim=True)
    xb = (xb - mean) * contrast + mean
    xb = xb * bright
    xb = xb + torch.randn(xb.shape, device=dev, generator=gen) * 0.03
    bm = torch.rand(B, device=dev, generator=gen) < 0.3
    if bm.any():
        bl = F.avg_pool2d(F.pad(xb[bm], (1, 1, 1, 1), mode="replicate"), 3, stride=1)
        xb[bm] = 0.5 * xb[bm] + 0.5 * bl
    # posterize random 20%: quantize normalized [-1,1] to levels 24-64
    pm = torch.rand(B, device=dev, generator=gen) < 0.2
    if pm.any():
        lv = torch.empty(int(pm.sum()), 1, 1, 1, device=dev).uniform_(12, 32, generator=gen)
        sub = xb[pm]
        xb[pm] = torch.round((sub + 1.0) * lv) / lv - 1.0
    angles = torch.zeros(B, device=dev)
    rm = torch.rand(B, device=dev, generator=gen) < 0.3
    if rm.any():
        idxs = torch.where(rm)[0]
        k = len(idxs)
        ang = (torch.rand(k, device=dev, generator=gen) * 2 - 1) * (3.0 * math.pi / 180.0)
        angles[idxs] = ang
        c, s = torch.cos(ang), torch.sin(ang)
        theta = torch.zeros(k, 2, 3, device=dev)
        aspect = CH / float(CW)
        theta[:, 0, 0] = c
        theta[:, 0, 1] = s / aspect
        theta[:, 1, 0] = -s * aspect
        theta[:, 1, 1] = c
        sub = xb[idxs]
        grid = F.affine_grid(theta, sub.shape, align_corners=False)
        xb[idxs] = F.grid_sample(sub, grid, mode="bilinear", padding_mode="border", align_corners=False)
    return xb, angles


def rotate_boxes(boxes, angles):
    # boxes [B,4] x,y,w,h; rotate center around crop center by angle
    out = boxes.clone()
    nz = angles != 0
    if nz.any():
        b = boxes[nz]
        a = angles[nz]
        cx = b[:, 0] + b[:, 2] / 2.0
        cy = b[:, 1] + b[:, 3] / 2.0
        dx = cx - CW / 2.0
        dy = cy - CH / 2.0
        c, s = torch.cos(a), torch.sin(a)
        cx2 = CW / 2.0 + c * dx - s * dy
        cy2 = CH / 2.0 + s * dx + c * dy
        b2 = b.clone()
        b2[:, 0] = cx2 - b[:, 2] / 2.0
        b2[:, 1] = cy2 - b[:, 3] / 2.0
        out[nz] = b2
    return out


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    screens = M687.load_all_screens()
    vocab, cnt = M687.build_vocab(screens)
    vmap = {w: i for i, w in enumerate(vocab)}
    V = len(vocab)
    print(f"[vocab] V={V} top={[(w, cnt[w]) for w in vocab[:12]]}", flush=True)
    bank, samples = M687.load_bank(screens, vmap)
    train_s = [s for s in samples if not s["is_holdout"]]
    hold_s = [s for s in samples if s["is_holdout"]]
    print(f"[data] screens={len(screens)} matched={len(samples)} train={len(train_s)} holdout={len(hold_s)}", flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = GuiGroundV6(V).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] GuiGroundV6(V={V}) params={n_params}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    gen = torch.Generator(device=dev)
    gen.manual_seed(SEED)
    train_rng = np.random.RandomState(SEED)
    hist = []
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        n_sel = min(MAX_TRAIN_ANN_PER_EP, len(train_s))
        idx = train_rng.choice(len(train_s), size=n_sel, replace=False)
        crops = []
        for j in idx:
            smp = train_s[int(j)]
            r = sample_crop_v6(train_rng, smp["rect"])
            if r is None:
                continue
            x0, y0, rw, rh, box = r
            crops.append({"screen": smp["screen"], "word_idx": smp["word_idx"], "x0": x0, "y0": y0,
                          "rw": rw, "rh": rh, "box": box})
        train_rng.shuffle(crops)
        tot, nb = 0.0, 0
        for i in range(0, len(crops), BATCH):
            chunk = crops[i:i + BATCH]
            xs = []
            for c in chunk:
                im = bank[c["screen"]][:, c["y0"]:c["y0"] + c["rh"], c["x0"]:c["x0"] + c["rw"]]
                if c["rw"] != CW or c["rh"] != CH:
                    im = F.interpolate(im.unsqueeze(0).float(), size=(CH, CW), mode="bilinear",
                                       align_corners=False).squeeze(0).clamp(0, 255).to(torch.uint8)
                xs.append(im)
            xb = M687.norm(torch.stack(xs)).to(dev)
            xb, angles = aug_v6(xb, gen)
            bb = torch.tensor([c["box"] for c in chunk], dtype=torch.float32, device=dev)
            bb = rotate_boxes(bb, angles)
            wb = torch.tensor([c["word_idx"] for c in chunk], dtype=torch.long, device=dev)
            tgt = M687.boxes_to_target(bb)
            logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), wb]
            loss = F.binary_cross_entropy_with_logits(sel, tgt, pos_weight=torch.tensor([POS_W], device=dev))
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(chunk)
            nb += len(chunk)
        avg = round(tot / max(1, nb), 5)
        hist.append({"epoch": ep + 1, "bce": avg})
        if ep == 0 or (ep + 1) % 5 == 0 or ep == EPOCHS - 1:
            print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} crops={len(crops)} elapsed={round(time.time()-t_train,1)}s", flush=True)
    train_sec = round(time.time() - t_train, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV6", "n_params": n_params,
                "vocab": vocab, "vocab_map": vmap, "crop": [CW, CH], "cell": CELL,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m688_crop_v6"}, CKPT)
    print(f"[train] done {train_sec}s", flush=True)
    eval_rng = np.random.RandomState(SEED + 31)
    hold_crops = M687.make_eval_crops(hold_s, eval_rng)
    tr_samp = train_s
    if len(tr_samp) > TRAIN_EVAL_SAMPLE_ANNS:
        sel = sorted(eval_rng.choice(len(tr_samp), size=TRAIN_EVAL_SAMPLE_ANNS, replace=False).tolist())
        tr_samp = [tr_samp[i] for i in sel]
    train_crops = M687.make_eval_crops(tr_samp, eval_rng)
    ev_hold = M687.eval_crops(model, bank, hold_crops, dev)
    ev_train = M687.eval_crops(model, bank, train_crops, dev)
    print("[holdout crops]", {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")}, flush=True)
    print("[train sanity]", {k: ev_train[k] for k in ("overall", "by_app", "hit_label_counts")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M688 crop v6: larger CNN GuiGroundV6 (~0.58M params: 3->48 s2->96 s2->128 s1->160 s1->160 s1 "
                            "+ per-word 80-ch head) + stronger aug (scale 0.85-1.15, rotation +-3deg p0.3, "
                            "brightness/contrast 0.7-1.3, noise 0.03, blur p0.3, posterize p0.2); merged 77 screens/"
                            "1876 train annotations vocab80; 40 epochs batch32 lr1e-3 seed0; eval holdout SumatraPDF "
                            "crops + train sanity; 1 train, 0 collect",
                    "vocab_size": V, "params": n_params, "train_seconds": train_sec,
                    "elapsed_seconds": round(time.time() - t_all, 1), "epochs": EPOCHS,
                    "batch": BATCH, "lr": LR, "pos_weight": POS_W,
                    "n_screens": len(screens), "n_matched": len(samples), "n_train_ann": len(train_s),
                    "n_holdout_ann": len(hold_s), "n_holdout_crops": len(hold_crops),
                    "n_train_eval_crops": len(train_crops), "loss_history": hist},
           "results": {"holdout_apps_crops": {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")},
                       "train_apps_crops_sanity": {k: ev_train[k] for k in ("overall", "by_app", "hit_label_counts")}},
           "hits": {"holdout": ev_hold["hits_sample"], "train": ev_train["hits_sample"]},
           "verdict": "688-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 688-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
