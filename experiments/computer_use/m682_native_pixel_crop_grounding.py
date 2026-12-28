"""M682: native-pixel (1:1, no downscale) 512x288 crop screenshot-only grounding on M679
real app screenshots with shortcut-filtered vocab (top 60 train_apps labels excluding
system/close corner labels). Train on random-offset crops; eval held-out random-offset
crops for holdout SumatraPDF and train_apps sanity. 1 training run, 0 collection.
Prereg: results/paper/M682_PREREG.md.
"""
import json
import random
import re
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

import sys
ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m678_gui_ground_v2 as M678

OUT = ROOT / "results/computer_use/m682_native_pixel_crop_grounding.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m682_crop.pt"
M679 = ROOT / "results/computer_use/m679_real_dataset.json"
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
VOCAB_TOP = 60
EPOCHS = 15
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 800
EVAL_CROPS_PER_ANN = 3
HOLDOUT_APPS = {"sumatrapdf", "explorer"}
SHORTCUT_LABELS = {"系统", "最小化", "还原", "关闭", "最大化", "关闭窗口"}
SHORTCUT_PREFIX = ("关闭",)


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


def build_vocab(d):
    cnt = Counter()
    for sc in d["screens"]:
        if sc["app"] in HOLDOUT_APPS:
            continue
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if is_shortcut(lab) or not (1 <= len(lab) <= 14):
                continue
            cnt[lab] += 1
    cand = [(lab, c) for lab, c in cnt.most_common() if c >= 3][:VOCAB_TOP]
    vocab = [lab for lab, _ in cand]
    return vocab, cnt


def load_screens(d, vocab_map):
    screens = d["screens"]
    bank = torch.empty((len(screens), 3, H0, W0), dtype=torch.uint8)
    for i, sc in enumerate(screens):
        im = Image.open(ROOT / sc["screenshot"]).convert("RGB")
        if im.size != (W0, H0):
            im = im.resize((W0, H0), Image.BILINEAR)
        bank[i] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)
    samples = []
    for si, sc in enumerate(screens):
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if lab not in vocab_map:
                continue
            rx, ry, rw, rh = a["rect"]
            samples.append({"screen": si, "app": sc["app"], "state": sc["state"], "text": a["text"],
                            "label": lab, "word_idx": vocab_map[lab], "role": a["role"],
                            "rect": [rx, ry, rw, rh], "is_holdout": sc["app"] in HOLDOUT_APPS})
    return screens, bank, samples


def sample_crop_origin(rng, rect, rw=CW, rh=CH):
    x, y, w, h = rect
    if w > rw - 4 or h > rh - 4 or w < 2 or h < 2:
        return None
    lo_x = max(0, (x + w) - (rw - 2))
    hi_x = min(x - 2, W0 - rw)
    lo_y = max(0, (y + h) - (rh - 2))
    hi_y = min(y - 2, H0 - rh)
    if lo_x > hi_x or lo_y > hi_y:
        # relax margins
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


def boxes_to_target(boxes, gw=128, gh=72, cell=4):
    B = boxes.shape[0]
    cx = (boxes[:, 0] + boxes[:, 2] / 2.0) / cell
    cy = (boxes[:, 1] + boxes[:, 3] / 2.0) / cell
    ys = torch.arange(gh, device=boxes.device, dtype=torch.float32).view(1, gh, 1)
    xs = torch.arange(gw, device=boxes.device, dtype=torch.float32).view(1, 1, gw)
    return torch.exp(-((xs - cx.view(B, 1, 1)) ** 2 + (ys - cy.view(B, 1, 1)) ** 2) / (2 * 1.0 ** 2))


def norm(x):
    return x.float().div(255.0).sub(0.5).div(0.5)


def make_eval_crops(samples, rng, n_crops=EVAL_CROPS_PER_ANN):
    out = []
    for smp in samples:
        for _ in range(n_crops):
            r = sample_crop_origin(rng, smp["rect"])
            if r is None:
                continue
            x0, y0, box = r
            out.append({"screen": smp["screen"], "app": smp["app"], "state": smp["state"],
                        "label": smp["label"], "word_idx": smp["word_idx"], "x0": x0, "y0": y0,
                        "box": box, "is_holdout": smp["is_holdout"],
                        "area_frac": round((box[2] * box[3]) / (CW * CH), 6)})
    return out


def eval_crops(model, bank, crops, dev, bs=64):
    model.eval()
    hits = 0
    rows = []
    with torch.no_grad():
        for i in range(0, len(crops), bs):
            chunk = crops[i:i + bs]
            xs = []
            for c in chunk:
                xs.append(bank[c["screen"], :, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW])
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
                hits += int(hit)
                rows.append({**{kk: c[kk] for kk in ("app", "state", "label", "is_holdout", "box", "area_frac")},
                             "pred_xy": [round(px, 1), round(py, 1)], "hit": hit})
    n = len(rows)
    def summ(sub):
        nn = len(sub)
        hh = sum(1 for r in sub if r["hit"])
        return {"n": nn, "hit_n": hh, "hit_rate": round(hh / max(1, nn), 4),
                "chance_area_mean": None if not sub else round(float(np.mean([r["area_frac"] for r in sub])), 6)}
    ho = [r for r in rows if r["is_holdout"]]
    tr = [r for r in rows if not r["is_holdout"]]
    by_app = {}
    for app in sorted({r["app"] for r in rows}):
        by_app[app] = summ([r for r in rows if r["app"] == app])
    from collections import Counter as C2
    hit_labels = C2(r["label"] for r in rows if r["hit"])
    return {"overall": summ(rows), "holdout_apps": summ(ho), "train_apps": summ(tr), "by_app": by_app,
            "hit_label_counts": dict(hit_labels.most_common(20)),
            "hits_sample": [r for r in rows if r["hit"]][:40]}


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    d = json.loads(M679.read_text(encoding="utf-8"))
    vocab, cnt = build_vocab(d)
    vocab_map = {w: i for i, w in enumerate(vocab)}
    V = len(vocab)
    print(f"[vocab] V={V} top={[(w, cnt[w]) for w in vocab[:12]]}", flush=True)
    screens, bank, samples = load_screens(d, vocab_map)
    train_s = [s for s in samples if not s["is_holdout"]]
    hold_s = [s for s in samples if s["is_holdout"]]
    print(f"[data] matched={len(samples)} train_apps={len(train_s)} holdout={len(hold_s)} "
          f"by_app={dict(Counter(s['app'] for s in samples))}", flush=True)
    rng = np.random.RandomState(SEED + 7)
    train_rng = np.random.RandomState(SEED)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M678.GuiGroundV2(V).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] GuiGroundV2(V={V}) params={n_params}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    hist = []
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        n_sel = min(MAX_TRAIN_ANN_PER_EP, len(train_s))
        idx = train_rng.choice(len(train_s), size=n_sel, replace=False)
        crops = []
        for j in idx:
            smp = train_s[int(j)]
            r = sample_crop_origin(train_rng, smp["rect"])
            if r is None:
                continue
            x0, y0, box = r
            crops.append({"screen": smp["screen"], "word_idx": smp["word_idx"], "x0": x0, "y0": y0, "box": box})
        train_rng.shuffle(crops)
        tot, nb = 0.0, 0
        for i in range(0, len(crops), BATCH):
            chunk = crops[i:i + BATCH]
            xs = [bank[c["screen"], :, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW] for c in chunk]
            xb = norm(torch.stack(xs)).to(dev)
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
        print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} crops={len(crops)} elapsed={round(time.time()-t_train,1)}s", flush=True)
    train_sec = round(time.time() - t_train, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV2", "n_params": n_params,
                "vocab": vocab, "vocab_map": vocab_map, "crop": [CW, CH], "cell": CELL,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m682_native_crop"}, CKPT)
    print(f"[train] done {train_sec}s", flush=True)
    hold_crops = make_eval_crops(hold_s, rng, EVAL_CROPS_PER_ANN)
    train_eval_samp = train_s
    if len(train_eval_samp) > 250:
        sel = sorted(rng.choice(len(train_eval_samp), size=250, replace=False).tolist())
        train_eval_samp = [train_eval_samp[i] for i in sel]
    train_crops = make_eval_crops(train_eval_samp, rng, EVAL_CROPS_PER_ANN)
    ev_hold = eval_crops(model, bank, hold_crops, dev)
    ev_train = eval_crops(model, bank, train_crops, dev)
    print("[holdout crops]", {k: ev_hold[k] for k in ("overall", "holdout_apps", "by_app", "hit_label_counts")}, flush=True)
    print("[train crops sanity]", {k: ev_train[k] for k in ("overall", "by_app")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M682 native-pixel 512x288 crop screenshot-only grounding: shortcut-filtered top-60 "
                            "train_apps vocab (excluding 系统/最小化/还原/关闭/最大化/关闭窗口 + 关闭*); random-offset "
                            "crops at 1:1 pixels from M679 2560x1440 screenshots; GuiGroundV2(vocab=60) from scratch "
                            "15 epochs batch32 Adam lr1e-3 seed0; eval random-offset crops holdout SumatraPDF and "
                            "train_apps sanity; 1 train, 0 collect",
                    "vocab_size": V, "vocab": vocab, "params": n_params,
                    "train_seconds": train_sec, "elapsed_seconds": round(time.time() - t_all, 1),
                    "epochs": EPOCHS, "batch": BATCH, "lr": LR, "pos_weight": POS_W,
                    "n_matched": len(samples), "n_train": len(train_s), "n_holdout": len(hold_s),
                    "n_holdout_crops": len(hold_crops), "n_train_eval_crops": len(train_crops),
                    "loss_history": hist},
           "results": {"holdout_crops": {k: ev_hold[k] for k in ("overall", "holdout_apps", "train_apps",
                                                                 "by_app", "hit_label_counts")},
                       "train_crops_sanity": {k: ev_train[k] for k in ("overall", "holdout_apps", "train_apps",
                                                                       "by_app", "hit_label_counts")}},
           "hits": {"holdout": ev_hold["hits_sample"], "train": ev_train["hits_sample"]},
           "verdict": "682-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 682-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
