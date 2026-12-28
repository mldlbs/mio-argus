"""M687: crop grounding v5 - wider CNN (~0.2M params) + scale jitter/photometric/blur
augmentation on merged M679+M683+M685+M686 real annotations (vocab80 shortcut-filtered).
35 epochs; eval holdout SumatraPDF crops + train sanity. 1 training run, 0 collection.
Prereg: results/paper/M687_PREREG.md.
"""
import json
import random
import re
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m687_crop_v5.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
DATASETS = [ROOT / "results/computer_use/m679_real_dataset.json",
            ROOT / "results/computer_use/m683_real_dataset.json",
            ROOT / "results/computer_use/m685_real_dataset.json",
            ROOT / "results/computer_use/m686_real_dataset.json"]
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
VOCAB_TOP = 80
EPOCHS = 35
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
EVAL_CROPS_PER_ANN = 3
TRAIN_EVAL_SAMPLE_ANNS = 400
HOLDOUT_APPS = {"sumatrapdf", "explorer", "obsidian", "freecad"}
SHORTCUT_LABELS = {"系统", "最小化", "还原", "关闭", "最大化", "关闭窗口"}
SHORTCUT_PREFIX = ("关闭",)


class GuiGroundV5(nn.Module):
    def __init__(self, vocab=VOCAB_TOP):
        super().__init__()
        self.enc = nn.Sequential(
            nn.Conv2d(3, 32, 5, stride=2, padding=2), nn.ReLU(inplace=True),
            nn.Conv2d(32, 64, 3, stride=2, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(64, 96, 3, stride=1, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(96, 128, 3, stride=1, padding=1), nn.ReLU(inplace=True),
        )
        self.head = nn.Conv2d(128, vocab, 1)

    def forward(self, img):
        return self.head(self.enc(img))


def norm_label(t):
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    s = s.replace("&", "").strip()
    return s


def is_shortcut(label):
    return label in SHORTCUT_LABELS or any(label.startswith(p) for p in SHORTCUT_PREFIX)


def load_all_screens():
    screens = []
    for path in DATASETS:
        if not path.exists():
            continue
        d = json.loads(path.read_text(encoding="utf-8"))
        tag = path.stem.split("_")[0]
        for sc in d["screens"]:
            screens.append({"app": sc["app"], "state": sc["state"], "screenshot": sc["screenshot"],
                            "annotations": sc["annotations"], "set": tag})
    return screens


def build_vocab(screens):
    cnt = Counter()
    for sc in screens:
        if sc["app"] in HOLDOUT_APPS:
            continue
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if is_shortcut(lab) or not (1 <= len(lab) <= 14):
                continue
            cnt[lab] += 1
    cand = [(lab, c) for lab, c in cnt.most_common() if c >= 2][:VOCAB_TOP]
    return [lab for lab, _ in cand], cnt


def load_bank(screens, vmap):
    bank = torch.empty((len(screens), 3, H0, W0), dtype=torch.uint8)
    samples = []
    for si, sc in enumerate(screens):
        im = Image.open(ROOT / sc["screenshot"]).convert("RGB")
        if im.size != (W0, H0):
            im = im.resize((W0, H0), Image.BILINEAR)
        bank[si] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if lab not in vmap:
                continue
            rx, ry, rw, rh = a["rect"]
            samples.append({"screen": si, "app": sc["app"], "state": sc["state"], "set": sc["set"],
                            "label": lab, "word_idx": vmap[lab], "role": a["role"],
                            "rect": [rx, ry, rw, rh], "is_holdout": sc["app"] in HOLDOUT_APPS})
    return bank, samples


def sample_crop_fixed(rng, rect, rw=CW, rh=CH):
    x, y, w, h = rect
    if w > rw - 4 or h > rh - 4 or w < 2 or h < 2:
        return None
    lo_x = max(0, (x + w) - (rw - 2))
    hi_x = min(x - 2, W0 - rw)
    lo_y = max(0, (y + h) - (rh - 2))
    hi_y = min(y - 2, H0 - rh)
    if lo_x > hi_x or lo_y > hi_y:
        lo_x = max(0, (x + w) - rw)
        hi_x = min(x, W0 - rw)
        lo_y = max(0, (y + h) - rh)
        hi_y = min(y, H0 - rh)
    if lo_x > hi_x or lo_y > hi_y:
        return None
    x0 = int(rng.randint(lo_x, hi_x + 1))
    y0 = int(rng.randint(lo_y, hi_y + 1))
    bx, by, bw, bh = x - x0, y - y0, w, h
    if bx < 0 or by < 0 or bx + bw > rw or by + bh > rh:
        return None
    return x0, y0, [float(bx), float(by), float(bw), float(bh)]


def sample_crop_aug(rng, rect):
    u = float(rng.uniform(0.9, 1.1))
    rw = max(64, int(round(CW * u)))
    rh = max(36, int(round(CH * u)))
    r = sample_crop_fixed(rng, rect, rw, rh)
    if r is None:
        return None
    x0, y0, box = r
    sx, sy = CW / float(rw), CH / float(rh)
    box2 = [box[0] * sx, box[1] * sy, box[2] * sx, box[3] * sy]
    return x0, y0, rw, rh, box2


def boxes_to_target(boxes, gw=128, gh=72, cell=4):
    B = boxes.shape[0]
    cx = (boxes[:, 0] + boxes[:, 2] / 2.0) / cell
    cy = (boxes[:, 1] + boxes[:, 3] / 2.0) / cell
    ys = torch.arange(gh, device=boxes.device, dtype=torch.float32).view(1, gh, 1)
    xs = torch.arange(gw, device=boxes.device, dtype=torch.float32).view(1, 1, gw)
    return torch.exp(-((xs - cx.view(B, 1, 1)) ** 2 + (ys - cy.view(B, 1, 1)) ** 2) / (2 * 1.0 ** 2))


def norm(x):
    return x.float().div(255.0).sub(0.5).div(0.5)


def aug_batch(xb, gen):
    B = xb.shape[0]
    bright = torch.empty(B, 1, 1, 1, device=xb.device).uniform_(0.8, 1.2, generator=gen)
    contrast = torch.empty(B, 1, 1, 1, device=xb.device).uniform_(0.8, 1.2, generator=gen)
    mean = xb.mean(dim=(1, 2, 3), keepdim=True)
    xb = (xb - mean) * contrast + mean
    xb = xb * bright
    noise = torch.randn(xb.shape, device=xb.device, generator=gen) * 0.02
    xb = xb + noise
    # light 3x3 box blur on random 20%
    bm = torch.rand(B, device=xb.device, generator=gen) < 0.2
    if bm.any():
        bl = F.avg_pool2d(F.pad(xb[bm], (1, 1, 1, 1), mode="replicate"), 3, stride=1)
        xb[bm] = 0.5 * xb[bm] + 0.5 * bl
    return xb


def make_eval_crops(samples, rng):
    out = []
    for smp in samples:
        for _ in range(EVAL_CROPS_PER_ANN):
            r = sample_crop_fixed(rng, smp["rect"])
            if r is None:
                continue
            x0, y0, box = r
            out.append({"screen": smp["screen"], "app": smp["app"], "state": smp["state"],
                        "set": smp["set"], "label": smp["label"], "word_idx": smp["word_idx"],
                        "x0": x0, "y0": y0, "box": box,
                        "area_frac": round((box[2] * box[3]) / (CW * CH), 6)})
    return out


def eval_crops(model, bank, crops, dev, bs=64):
    model.eval()
    rows = []
    with torch.no_grad():
        for i in range(0, len(crops), bs):
            chunk = crops[i:i + bs]
            xs = [bank[c["screen"]][:, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW] for c in chunk]
            xb = norm(torch.stack(xs)).to(dev)
            widx = torch.tensor([c["word_idx"] for c in chunk], device=dev)
            logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), widx]
            pred = sel.view(sel.shape[0], -1).argmax(dim=1).cpu().numpy()
            for k, c in enumerate(chunk):
                row_, col_ = divmod(int(pred[k]), 128)
                px, py = (col_ + 0.5) * 4, (row_ + 0.5) * 4
                bx, by, bw, bh = c["box"]
                hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
                rows.append({**{kk: c[kk] for kk in ("app", "state", "set", "label", "box", "area_frac")},
                             "pred_xy": [round(px, 1), round(py, 1)], "hit": hit})

    def summ(sub):
        n = len(sub)
        h = sum(1 for r in sub if r["hit"])
        return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
                "chance_area_mean": None if not sub else round(float(np.mean([r["area_frac"] for r in sub])), 6)}

    by_app = {app: summ([r for r in rows if r["app"] == app]) for app in sorted({r["app"] for r in rows})}
    hit_labels = Counter(r["label"] for r in rows if r["hit"])
    return {"overall": summ(rows), "by_app": by_app,
            "hit_label_counts": dict(hit_labels.most_common(25)),
            "hits_sample": [r for r in rows if r["hit"]][:50]}


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    screens = load_all_screens()
    vocab, cnt = build_vocab(screens)
    vmap = {w: i for i, w in enumerate(vocab)}
    V = len(vocab)
    print(f"[vocab] V={V} top={[(w, cnt[w]) for w in vocab[:12]]}", flush=True)
    bank, samples = load_bank(screens, vmap)
    train_s = [s for s in samples if not s["is_holdout"]]
    hold_s = [s for s in samples if s["is_holdout"]]
    print(f"[data] screens={len(screens)} matched={len(samples)} train={len(train_s)} holdout={len(hold_s)}", flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = GuiGroundV5(V).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] GuiGroundV5(V={V}) params={n_params}", flush=True)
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
            r = sample_crop_aug(train_rng, smp["rect"])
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
            xb = norm(torch.stack(xs)).to(dev)
            xb = aug_batch(xb, gen)
            bb = torch.tensor([c["box"] for c in chunk], dtype=torch.float32, device=dev)
            wb = torch.tensor([c["word_idx"] for c in chunk], dtype=torch.long, device=dev)
            tgt = boxes_to_target(bb)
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
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV5", "n_params": n_params,
                "vocab": vocab, "vocab_map": vmap, "crop": [CW, CH], "cell": CELL,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m687_crop_v5"}, CKPT)
    print(f"[train] done {train_sec}s", flush=True)
    eval_rng = np.random.RandomState(SEED + 29)
    hold_crops = make_eval_crops(hold_s, eval_rng)
    tr_samp = train_s
    if len(tr_samp) > TRAIN_EVAL_SAMPLE_ANNS:
        sel = sorted(eval_rng.choice(len(tr_samp), size=TRAIN_EVAL_SAMPLE_ANNS, replace=False).tolist())
        tr_samp = [tr_samp[i] for i in sel]
    train_crops = make_eval_crops(tr_samp, eval_rng)
    ev_hold = eval_crops(model, bank, hold_crops, dev)
    ev_train = eval_crops(model, bank, train_crops, dev)
    print("[holdout crops]", {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")}, flush=True)
    print("[train sanity]", {k: ev_train[k] for k in ("overall", "by_app", "hit_label_counts")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M687 crop v5: wider CNN GuiGroundV5 (~0.2M params: 3->32 s2->64 s2->96 s1->128 s1 + "
                            "per-word 80-ch heatmap head) + scale-jitter 0.9-1.1/photometric/blur augmentation; "
                            "merged 77 screens/1876 train annotations (vocab80 shortcut-filtered); 35 epochs batch32 "
                            "lr1e-3 seed0; eval holdout SumatraPDF crops + train sanity; 1 train, 0 collect",
                    "vocab_size": V, "params": n_params, "train_seconds": train_sec,
                    "elapsed_seconds": round(time.time() - t_all, 1), "epochs": EPOCHS,
                    "batch": BATCH, "lr": LR, "pos_weight": POS_W,
                    "n_screens": len(screens), "n_matched": len(samples), "n_train_ann": len(train_s),
                    "n_holdout_ann": len(hold_s), "n_holdout_crops": len(hold_crops),
                    "n_train_eval_crops": len(train_crops), "loss_history": hist},
           "results": {"holdout_apps_crops": {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")},
                       "train_apps_crops_sanity": {k: ev_train[k] for k in ("overall", "by_app", "hit_label_counts")}},
           "hits": {"holdout": ev_hold["hits_sample"], "train": ev_train["hits_sample"]},
           "verdict": "687-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 687-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
