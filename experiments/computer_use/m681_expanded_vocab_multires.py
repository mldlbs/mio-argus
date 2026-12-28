"""M681: expanded-vocab (~100 real high-frequency labels from M679 train_apps) synthetic
re-render + native multi-resolution joint training of GuiGroundV2 (real 1024x576 + synth
native 512x288), eval synthetic holdout + real holdout/train apps with close-button-adjusted
hit rates. 1 training run, 0 collection. Prereg: results/paper/M681_PREREG.md.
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

import sys
ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m677_synth_gui_ground as R
import m678_gui_ground_v2 as M678
import m680_realmix_finetune as M680

OUT = ROOT / "results/computer_use/m681_expanded_vocab_multires.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m681.pt"
M679 = ROOT / "results/computer_use/m679_real_dataset.json"
SYNTH = ROOT / "artifacts/computer_use/m5v/synth_gui/m681"
RW, RH = 1024, 576
SY, SX = RH / 1440.0, RW / 2560.0
W0, H0 = 2560, 1440
CELL = 4
EPOCHS = 12
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
N_REAL_PER_EP = 600
N_SYNTH_PER_EP = 600
VOCAB_TOP = 100
HOLDOUT_APPS = {"sumatrapdf", "explorer"}
N_SYNTH_TRAIN = 2500
N_SYNTH_HOLD = 400


def norm_label(t):
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    s = s.replace("&", "").strip()
    return s


def build_vocab():
    d = json.loads(M679.read_text(encoding="utf-8"))
    cnt = Counter()
    for sc in d["screens"]:
        if sc["app"] in HOLDOUT_APPS:
            continue
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if 1 <= len(lab) <= 14:
                cnt[lab] += 1
    # keep labels with count >= 2, take top VOCAB_TOP; ensure needed core words if present
    cand = [(lab, c) for lab, c in cnt.most_common() if c >= 2][:VOCAB_TOP]
    vocab = [lab for lab, _ in cand]
    print(f"[vocab] selected={len(vocab)} top={[(w,c) for w,c in cand[:12]]}", flush=True)
    orig_role = {w: r for w, r in R.VOCAB}
    role_map = {w: orig_role.get(w, "button") for w in vocab}
    return vocab, role_map, cnt, d


def load_real(d, vocab_map):
    screens = d["screens"]
    bank = torch.empty((len(screens), 3, RH, RW), dtype=torch.uint8)
    for i, sc in enumerate(screens):
        im = Image.open(ROOT / sc["screenshot"]).convert("RGB").resize((RW, RH), Image.BILINEAR)
        bank[i] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)
    samples = []
    for si, sc in enumerate(screens):
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if lab not in vocab_map:
                continue
            rx, ry, rw, rh = a["rect"]
            box = [rx * SX, ry * SY, rw * SX, rh * SY]
            samples.append({"screen": si, "app": sc["app"], "state": sc["state"], "text": a["text"],
                            "label": lab, "vocab_word": lab, "word_idx": vocab_map[lab],
                            "role": a["role"], "box": box, "is_holdout": sc["app"] in HOLDOUT_APPS,
                            "is_close": ("关闭" in lab or lab.lower() in ("close", "cancel", "取消"))})
    return screens, bank, samples


def load_synth_set(name):
    recs = json.loads((SYNTH / f"{name}_manifest.json").read_text(encoding="utf-8"))
    imgs = torch.empty((len(recs), 3, R.H, R.W), dtype=torch.uint8)
    for i, r in enumerate(recs):
        im = Image.open(ROOT / r["image"]).convert("RGB")
        imgs[i] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)
    return imgs, recs


def boxes_to_target(boxes, gw, gh, cell=4):
    B = boxes.shape[0]
    cx = (boxes[:, 0] + boxes[:, 2] / 2.0) / cell
    cy = (boxes[:, 1] + boxes[:, 3] / 2.0) / cell
    ys = torch.arange(gh, device=boxes.device, dtype=torch.float32).view(1, gh, 1)
    xs = torch.arange(gw, device=boxes.device, dtype=torch.float32).view(1, 1, gw)
    return torch.exp(-((xs - cx.view(B, 1, 1)) ** 2 + (ys - cy.view(B, 1, 1)) ** 2) / (2 * 1.0 ** 2))


def norm(x):
    return x.float().div(255.0).sub(0.5).div(0.5)


def eval_synth(model, imgs, recs, dev, bs=64):
    model.eval()
    hits = 0
    with torch.no_grad():
        for i in range(0, len(recs), bs):
            x = norm(imgs[i:i + bs]).to(dev)
            widx = torch.tensor([r["word_idx"] for r in recs[i:i + bs]], device=dev)
            logits = model(x)
            sel = logits[torch.arange(logits.shape[0], device=dev), widx]
            pred = sel.view(sel.shape[0], -1).argmax(dim=1).cpu().numpy()
            for k, r in enumerate(recs[i:i + bs]):
                row_, col_ = divmod(int(pred[k]), 128)
                px, py = (col_ + 0.5) * 4, (row_ + 0.5) * 4
                bx, by, bw, bh = r["box"]
                hits += int(bx <= px <= bx + bw and by <= py <= by + bh)
    return {"n": len(recs), "hit_n": hits, "hit_rate": round(hits / max(1, len(recs)), 4)}


def eval_real_screens(model, screens, bank, samples, dev, res=(RW, RH)):
    rw, rh = res
    model.eval()
    gw, gh = rw // 4, rh // 4
    sx, sy = rw / float(W0), rh / float(H0)
    logits_by = {}
    with torch.no_grad():
        for si in range(len(screens)):
            if res == (RW, RH):
                x = norm(bank[si:si + 1]).to(dev)
            else:
                im = Image.open(ROOT / screens[si]["screenshot"]).convert("RGB").resize((rw, rh), Image.BILINEAR)
                xt = torch.from_numpy(np.asarray(im)).permute(2, 0, 1).unsqueeze(0)
                x = norm(xt).to(dev)
            logits_by[si] = model(x)[0].cpu()
    rows = []
    for smp in samples:
        lg = logits_by[smp["screen"]]
        hm = lg[smp["word_idx"]]
        gi = int(hm.view(-1).argmax().item())
        row_, col_ = divmod(gi, gw)
        px, py = (col_ + 0.5) * 4, (row_ + 0.5) * 4
        bx0, by0, bw0, bh0 = smp["box"]
        bx, by, bw, bh = bx0 * rw / RW, by0 * rh / RH, bw0 * rw / RW, bh0 * rh / RH
        hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
        rows.append({**{k: smp[k] for k in ("app", "state", "text", "vocab_word", "is_holdout", "is_close")},
                     "box_scaled": [round(bx, 1), round(by, 1), round(bw, 1), round(bh, 1)],
                     "pred_xy_in": [round(px, 1), round(py, 1)], "hit": hit,
                     "area_frac": round((bw * bh) / (rw * rh), 6)})

    def summ(sub):
        n = len(sub)
        h = sum(1 for r in sub if r["hit"])
        nc = [r for r in sub if not r["is_close"]]
        nh = sum(1 for r in nc if r["hit"])
        return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
                "non_close_n": len(nc), "non_close_hit_n": nh,
                "non_close_hit_rate": round(nh / max(1, len(nc)), 4),
                "chance_area_mean": None if not sub else round(float(np.mean([r["area_frac"] for r in sub])), 6)}

    hold = [r for r in rows if r["is_holdout"]]
    tr = [r for r in rows if not r["is_holdout"]]
    by_app = {}
    for app in sorted({r["app"] for r in rows}):
        by_app[app] = summ([r for r in rows if r["app"] == app])
    return {"res": list(res), "overall": summ(rows), "holdout_apps": summ(hold),
            "train_apps": summ(tr), "by_app": by_app,
            "hits_sample": [r for r in rows if r["hit"]][:40]}


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    vocab, role_map, cnt, d = build_vocab()
    V = len(vocab)
    vocab_map = {w: i for i, w in enumerate(vocab)}
    # monkeypatch M677 renderer vocab
    R.WORDS = list(vocab)
    R.ROLE_OF = dict(role_map)
    R.V = V
    R.VOCAB = [(w, role_map[w]) for w in vocab]
    SYNTH.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED + 200)
    t0 = time.time()
    train_syn = R.make_dataset(N_SYNTH_TRAIN, "train", SYNTH / "train", rng, balanced=True)
    hold_syn = R.make_dataset(N_SYNTH_HOLD, "hold", SYNTH / "hold", rng, balanced=True)
    (SYNTH / "train_manifest.json").write_text(json.dumps(train_syn, ensure_ascii=False), encoding="utf-8")
    (SYNTH / "hold_manifest.json").write_text(json.dumps(hold_syn, ensure_ascii=False), encoding="utf-8")
    print(f"[render] vocab={V} train={len(train_syn)} hold={len(hold_syn)} seconds={round(time.time()-t0,1)}", flush=True)
    screens, real_bank, samples = load_real(d, vocab_map)
    real_train = [s for s in samples if not s["is_holdout"]]
    real_hold = [s for s in samples if s["is_holdout"]]
    print(f"[data] real matched={len(samples)} train_apps={len(real_train)} holdout={len(real_hold)} "
          f"close={sum(1 for s in samples if s['is_close'])}", flush=True)
    t1 = time.time()
    synth_train_imgs, synth_train_recs = load_synth_set("train")
    synth_hold_imgs, synth_hold_recs = load_synth_set("hold")
    print(f"[load] synth {len(synth_train_recs)}/{len(synth_hold_recs)} {round(time.time()-t1,1)}s", flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M678.GuiGroundV2(V).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] GuiGroundV2 vocab={V} params={n_params}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    gen = torch.Generator(device=dev)
    gen.manual_seed(SEED)
    rng_np = np.random.RandomState(SEED)
    hist = []
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        tot, nb = 0.0, 0
        # real samples at 1024x576
        r_idx = rng_np.choice(len(real_train), size=min(N_REAL_PER_EP, len(real_train)), replace=False)
        for i in range(0, len(r_idx), BATCH):
            ids = r_idx[i:i + BATCH]
            xs, bs, ws = [], [], []
            for j in ids:
                smp = real_train[j]
                xs.append(real_bank[smp["screen"]])
                bs.append(smp["box"])
                ws.append(smp["word_idx"])
            xb = norm(torch.stack(xs)).to(dev)
            bb = torch.tensor(bs, dtype=torch.float32, device=dev)
            wb = torch.tensor(ws, dtype=torch.long, device=dev)
            tgt = boxes_to_target(bb, RW // 4, RH // 4, CELL)
            logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), wb]
            loss = F.binary_cross_entropy_with_logits(sel, tgt, pos_weight=torch.tensor([POS_W], device=dev))
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(ids)
            nb += len(ids)
        # synthetic native 512x288 samples
        s_idx = rng_np.choice(len(synth_train_recs), size=min(N_SYNTH_PER_EP, len(synth_train_recs)), replace=False)
        for i in range(0, len(s_idx), BATCH):
            ids = s_idx[i:i + BATCH]
            xb = norm(synth_train_imgs[ids]).to(dev)
            bb = torch.tensor([synth_train_recs[int(j)]["box"] for j in ids], dtype=torch.float32, device=dev)
            wb = torch.tensor([synth_train_recs[int(j)]["word_idx"] for j in ids], dtype=torch.long, device=dev)
            tgt = boxes_to_target(bb, R.W // 4, R.H // 4, CELL)
            logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), wb]
            loss = F.binary_cross_entropy_with_logits(sel, tgt, pos_weight=torch.tensor([POS_W], device=dev))
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(ids)
            nb += len(ids)
        avg = round(tot / max(1, nb), 5)
        hist.append({"epoch": ep + 1, "bce": avg})
        print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} elapsed={round(time.time()-t_train,1)}s", flush=True)
    train_s = round(time.time() - t_train, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV2", "n_params": n_params,
                "vocab": vocab, "vocab_map": vocab_map, "canvas": [R.W, R.H], "cell": CELL,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m681_expanded_vocab_multires"},
               CKPT)
    print(f"[train] done {train_s}s", flush=True)
    syn_m = eval_synth(model, synth_hold_imgs, synth_hold_recs, dev)
    ev1024 = eval_real_screens(model, screens, real_bank, samples, dev, res=(RW, RH))
    ev1280 = eval_real_screens(model, screens, real_bank, samples, dev, res=(1280, 720))
    print("[synth holdout 512]", syn_m, flush=True)
    print("[real 1024]", {k: ev1024[k] for k in ("overall", "holdout_apps", "train_apps", "by_app")}, flush=True)
    print("[real 1280]", {k: ev1280[k] for k in ("overall", "holdout_apps", "train_apps")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M681 expanded-vocab (top 100 train_apps labels) synthetic re-render (2500/400, 512x288) "
                            "+ GuiGroundV2(vocab=100) from scratch joint native multi-resolution training: per epoch "
                            "600 real train_apps (1024x576) + 600 synthetic (native 512x288), 12 epochs batch32 Adam "
                            "lr1e-3 seed0; eval synthetic holdout + real holdout/train apps at 1024x576 and 1280x720 "
                            "with close-button-adjusted metrics; 1 training run, 0 collection",
                    "vocab_size": V, "vocab_top": vocab[:30], "params": n_params,
                    "train_seconds": train_s, "render_seconds": round(t1 - t0, 1),
                    "elapsed_seconds": round(time.time() - t_all, 1),
                    "epochs": EPOCHS, "batch": BATCH, "lr": LR, "pos_weight": POS_W,
                    "n_real_matched": len(samples), "n_real_train": len(real_train),
                    "n_real_holdout": len(real_hold), "n_synth_train": len(synth_train_recs),
                    "n_synth_hold": len(synth_hold_recs), "loss_history": hist},
           "results": {"synthetic_holdout_400_512": syn_m,
                       "real_1024x576": {k: ev1024[k] for k in ("overall", "holdout_apps", "train_apps", "by_app")},
                       "real_1280x720": {k: ev1280[k] for k in ("overall", "holdout_apps", "train_apps", "by_app")}},
           "hits": {"real_1024": ev1024["hits_sample"], "real_1280": ev1280["hits_sample"]},
           "verdict": "681-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 681-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
