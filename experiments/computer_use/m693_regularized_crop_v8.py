"""M693: regularized crop v8 - M687 GuiGroundV5 architecture (197,360 params) +
Spatial Dropout p=0.2 before head + Adam weight_decay 1e-4 + 50 epochs on merged
77 screens/1876 train annotations vocab80. Eval M687 eval crops holdout SumatraPDF 333
and train sanity 1200. 1 training run, 0 collection. Prereg: results/paper/M693_PREREG.md.
"""
import json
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

OUT = ROOT / "results/computer_use/m693_regularized_crop_v8.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m693_crop_v8.pt"
CW, CH = 512, 288
CELL = 4
EPOCHS = 50
BATCH = 32
LR = 1e-3
WD = 1e-4
DROPOUT = 0.2
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
TRAIN_EVAL_SAMPLE_ANNS = 400


class GuiGroundV5Drop(nn.Module):
    def __init__(self, vocab=80, p=DROPOUT):
        super().__init__()
        base = M687.GuiGroundV5(vocab)
        self.enc = base.enc
        self.head = base.head
        self.p = p

    def forward(self, x):
        f = self.enc(x)
        if self.training and self.p > 0:
            mask = (torch.rand(f.shape[0], f.shape[1], 1, 1, device=f.device) > self.p).float() / (1.0 - self.p)
            f = f * mask
        return self.head(f)


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    screens = M687.load_all_screens()
    vocab, cnt = M687.build_vocab(screens)
    vmap = {w: i for i, w in enumerate(vocab)}
    V = len(vocab)
    bank, samples = M687.load_bank(screens, vmap)
    train_s = [s for s in samples if not s["is_holdout"]]
    hold_s = [s for s in samples if s["is_holdout"]]
    print(f"[data] vocab={V} screens={len(screens)} matched={len(samples)} train={len(train_s)} holdout={len(hold_s)}",
          flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = GuiGroundV5Drop(V).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] GuiGroundV5Drop(V={V}) params={n_params} dropout={DROPOUT} wd={WD}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=WD)
    gen = torch.Generator(device=dev)
    gen.manual_seed(SEED)
    rng = np.random.RandomState(SEED)
    hist = []
    t_train = time.time()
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
            xb = M687.aug_batch(xb, gen)
            bb = torch.tensor([c["box"] for c in chunk], dtype=torch.float32, device=dev)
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
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV5Drop", "n_params": n_params,
                "vocab": vocab, "vocab_map": vmap, "crop": [CW, CH], "cell": CELL,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "weight_decay": WD, "dropout": DROPOUT,
                "seed": SEED, "version": "m693_crop_v8"}, CKPT)
    print(f"[train] done {train_sec}s", flush=True)
    model.eval()
    eval_rng = np.random.RandomState(SEED + 29)
    hold_crops = M687.make_eval_crops(hold_s, eval_rng)
    tr_samp = train_s
    if len(tr_samp) > TRAIN_EVAL_SAMPLE_ANNS:
        sel = sorted(eval_rng.choice(len(tr_samp), size=TRAIN_EVAL_SAMPLE_ANNS, replace=False).tolist())
        tr_samp = [tr_samp[i] for i in sel]
    train_crops = M687.make_eval_crops(tr_samp, eval_rng)
    ev_hold = M687.eval_crops(model, bank, hold_crops, dev)
    ev_train = M687.eval_crops(model, bank, train_crops, dev)
    print("[holdout crops]", {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")}, flush=True)
    print("[train sanity]", {k: ev_train[k] for k in ("overall", "by_app")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M693 regularized crop v8: M687 GuiGroundV5 architecture (197,360 params) + feature-channel "
                            "Spatial Dropout p=0.2 (train only) + Adam weight_decay 1e-4 + 50 epochs; merged 77 "
                            "screens/1876 train annotations vocab80, mild aug same M687, batch32 lr1e-3 seed0; eval "
                            "exact M687 eval crops holdout SumatraPDF 333 + train sanity 1200; 1 train, 0 collect",
                    "params": n_params, "vocab_size": V, "epochs": EPOCHS, "batch": BATCH, "lr": LR,
                    "weight_decay": WD, "dropout": DROPOUT, "train_seconds": train_sec,
                    "elapsed_seconds": round(time.time() - t_all, 1),
                    "n_holdout_crops": len(hold_crops), "n_train_eval_crops": len(train_crops),
                    "loss_history": hist},
           "results": {"holdout_apps_crops": {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")},
                       "train_apps_crops_sanity": {k: ev_train[k] for k in ("overall", "by_app", "hit_label_counts")}},
           "hits": {"holdout": ev_hold["hits_sample"], "train": ev_train["hits_sample"]},
           "verdict": "693-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 693-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
