"""M680: real-domain mixed fine-tune of GuiGroundV2 (M678 checkpoint) on M679 real train_apps
305 vocab-matched annotations + M677 synthetic rehearsal, input 1024x576, 12 epochs, fixed
lr 3e-4 (no sweep). Eval real holdout SumatraPDF, real train_apps, synthetic holdout 500.
1 training run, 0 collection. Prereg: results/paper/M680_PREREG.md.
"""
import json
import random
import re
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m680_realmix_finetune.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m680_realmix.pt"
M678_CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m678.pt"
M679 = ROOT / "results/computer_use/m679_real_dataset.json"
SYNTH = ROOT / "artifacts/computer_use/m5v/synth_gui/m677"
import sys
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m678_gui_ground_v2 as M678

W0, H0 = 2560, 1440
RW, RH = 1024, 576  # training/eval real input
SX, SY = RW / float(W0), RH / float(H0)
CELL = 4
GW, GH = RW // CELL, RH // CELL  # 256 x 144
EPOCHS = 12
BATCH = 32
LR = 3e-4
SEED = 0
POS_W = 20.0
HOLDOUT_APPS = {"sumatrapdf", "explorer"}
VOCAB = M678.WORDS_FALLBACK


def match_vocab(t):
    vm = {w.lower(): i for i, w in enumerate(VOCAB)}
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s2 = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    for cand in (s, s2, s2.replace("&", "").strip()):
        k = cand.lower()
        if k in vm:
            return vm[k], VOCAB[vm[k]]
    return None, None


def load_real():
    d = json.loads(M679.read_text(encoding="utf-8"))
    screens = d["screens"]
    bank = torch.empty((len(screens), 3, RH, RW), dtype=torch.uint8)
    for i, sc in enumerate(screens):
        im = Image.open(ROOT / sc["screenshot"]).convert("RGB").resize((RW, RH), Image.BILINEAR)
        bank[i] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)
    samples = []
    for si, sc in enumerate(screens):
        for a in sc["annotations"]:
            wi, wmatch = match_vocab(a["text"])
            if wi is None:
                continue
            rx, ry, rw, rh = a["rect"]
            box = [rx * SX, ry * SY, rw * SX, rh * SY]
            samples.append({"screen": si, "app": sc["app"], "state": sc["state"],
                            "text": a["text"], "word_idx": wi, "role": a["role"], "box": box,
                            "is_holdout": sc["app"] in HOLDOUT_APPS})
    return screens, bank, samples


def load_synth_train():
    recs = json.loads((SYNTH / "train_manifest.json").read_text(encoding="utf-8"))
    imgs = torch.empty((len(recs), 3, M678.H, M678.W), dtype=torch.uint8)
    for i, r in enumerate(recs):
        im = Image.open(ROOT / r["image"]).convert("RGB")
        imgs[i] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)
    return imgs, recs


def load_synth_hold():
    recs = json.loads((SYNTH / "hold_manifest.json").read_text(encoding="utf-8"))
    imgs = torch.empty((len(recs), 3, M678.H, M678.W), dtype=torch.uint8)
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


def eval_real_screens(model, screens, bank, samples, dev, res=(RW, RH)):
    rw, rh = res
    model.eval()
    logits_by_screen = {}
    with torch.no_grad():
        for si in range(len(screens)):
            if res == (RW, RH):
                x = norm(bank[si:si + 1]).to(dev)
            else:
                im = Image.open(ROOT / screens[si]["screenshot"]).convert("RGB").resize((rw, rh), Image.BILINEAR)
                xt = torch.from_numpy(np.asarray(im)).permute(2, 0, 1).unsqueeze(0)
                x = norm(xt).to(dev)
            logits_by_screen[si] = model(x)[0].cpu()  # [V, rh/4, rw/4]
    gw = rw // 4
    gh = rh // 4
    sx2, sy2 = rw / float(W0), rh / float(H0)
    rows = []
    for smp in samples:
        wi = smp["word_idx"]
        lg = logits_by_screen[smp["screen"]]
        hm = lg[wi]
        gi = int(hm.view(-1).argmax().item())
        row_, col_ = divmod(gi, gw)
        px = (col_ + 0.5) * 4
        py = (row_ + 0.5) * 4
        rx, ry, rw0, rh0 = [0, 0, 0, 0]
        # recompute scaled GT box for this res from original screen annotations (box in RW,RH coords)
        bx0, by0, bw0, bh0 = smp["box"]
        bx, by, bw, bh = bx0 * rw / RW, by0 * rh / RH, bw0 * rw / RW, bh0 * rh / RH
        hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
        rows.append({"app": smp["app"], "state": smp["state"], "text": smp["text"], "vocab_word": VOCAB[wi],
                     "is_holdout": smp["is_holdout"], "box_scaled": [round(bx, 1), round(by, 1), round(bw, 1), round(bh, 1)],
                     "pred_xy_in": [round(px, 1), round(py, 1)], "hit": hit,
                     "area_frac": round((bw * bh) / (rw * rh), 6)})
    def summarize(sub):
        n = len(sub)
        h = sum(1 for r in sub if r["hit"])
        return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
                "chance_area_mean": None if not sub else round(float(np.mean([r["area_frac"] for r in sub])), 6)}
    hold = [r for r in rows if r["is_holdout"]]
    tr = [r for r in rows if not r["is_holdout"]]
    by_app = {}
    for app in sorted({r["app"] for r in rows}):
        by_app[app] = summarize([r for r in rows if r["app"] == app])
    return {"res": list(res), "overall": summarize(rows), "holdout_apps": summarize(hold),
            "train_apps": summarize(tr), "by_app": by_app,
            "hits_sample": [r for r in rows if r["hit"]][:30]}


def eval_synth(model, x_hold, recs, dev, bs=64):
    model.eval()
    hits = 0
    with torch.no_grad():
        for i in range(0, len(recs), bs):
            x = norm(x_hold[i:i + bs]).to(dev)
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


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    screens, real_bank, samples = load_real()
    train_real = [s for s in samples if not s["is_holdout"]]
    hold_real = [s for s in samples if s["is_holdout"]]
    print(f"[data] real matched={len(samples)} train_apps={len(train_real)} holdout={len(hold_real)} screens={len(screens)}", flush=True)
    t0 = time.time()
    synth_train_imgs, synth_train_recs = load_synth_train()
    synth_hold_imgs, synth_hold_recs = load_synth_hold()
    print(f"[data] synth loaded {len(synth_train_recs)}/{len(synth_hold_recs)} in {round(time.time()-t0,1)}s", flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M678.GuiGroundV2().to(dev)
    ck = torch.load(str(M678_CKPT), map_location="cpu", weights_only=False)
    model.load_state_dict(ck["state_dict"])
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] loaded M678 params={n_params}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    hist = []
    t_train = time.time()
    rng = np.random.RandomState(SEED)
    for ep in range(EPOCHS):
        model.train()
        n_synth = len(train_real)  # 1:1 real:synth
        synth_idx = rng.choice(len(synth_train_recs), size=n_synth, replace=False)
        items = [("real", i) for i in range(len(train_real))] + [("synth", int(j)) for j in synth_idx]
        rng.shuffle(items)
        tot, nb = 0.0, 0
        for i in range(0, len(items), BATCH):
            chunk = items[i:i + BATCH]
            xs, ys, ws, wsidx = [], [], [], []
            for src, idx in chunk:
                if src == "real":
                    smp = train_real[idx]
                    img = real_bank[smp["screen"]]  # [3,RH,RW] uint8
                    box = torch.tensor(smp["box"], dtype=torch.float32)
                    wi = smp["word_idx"]
                else:
                    r = synth_train_recs[idx]
                    img = F.interpolate(synth_train_imgs[idx].unsqueeze(0).float(), size=(RH, RW), mode="bilinear",
                                        align_corners=False).squeeze(0).clamp(0, 255).to(torch.uint8)
                    box = torch.tensor([v * 2.0 for v in r["box"]], dtype=torch.float32)
                    wi = r["word_idx"]
                xs.append(img)
                ys.append(box)
                wsidx.append(wi)
            xb = norm(torch.stack(xs)).to(dev)
            bb = torch.stack(ys).to(dev)
            wb = torch.tensor(wsidx, dtype=torch.long, device=dev)
            tgt = boxes_to_target(bb, GW, GH, CELL)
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
        print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} elapsed={round(time.time()-t_train,1)}s", flush=True)
    train_s = round(time.time() - t_train, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV2", "n_params": n_params,
                "version": "m680_realmix", "lr": LR, "epochs": EPOCHS, "batch": BATCH, "res": [RW, RH],
                "init": "m678_gui_ground_v2"}, CKPT)
    print(f"[train] done {train_s}s", flush=True)
    ev1024 = eval_real_screens(model, screens, real_bank, samples, dev, res=(RW, RH))
    ev1280 = eval_real_screens(model, screens, real_bank, samples, dev, res=(1280, 720))
    syn_m = eval_synth(model, synth_hold_imgs, synth_hold_recs, dev)
    print("[real 1024]", {k: ev1024[k] for k in ("overall", "holdout_apps", "train_apps", "by_app")}, flush=True)
    print("[real 1280]", {k: ev1280[k] for k in ("overall", "holdout_apps", "train_apps")}, flush=True)
    print("[synth holdout 512]", syn_m, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M680 real-domain mixed fine-tune of M678 GuiGroundV2 on M679 real train_apps 305 vocab "
                            "annotations + M677 synthetic rehearsal 1:1 at 1024x576 (boxes x2), 12 epochs batch32 "
                            "Adam lr 3e-4 seed0 (no sweep); eval real holdout SumatraPDF/Explorer 13, real train_apps "
                            "305, synthetic holdout 500; 1 training run, 0 collection",
                    "params": n_params, "train_seconds": train_s, "elapsed_seconds": round(time.time() - t_all, 1),
                    "lr": LR, "epochs": EPOCHS, "batch": BATCH, "pos_weight": POS_W, "res": [RW, RH],
                    "n_real_train": len(train_real), "n_real_holdout": len(hold_real),
                    "n_synth_rehearsal_per_epoch": len(train_real), "loss_history": hist},
           "results": {"real_1024x576": {k: ev1024[k] for k in ("overall", "holdout_apps", "train_apps", "by_app")},
                       "real_1280x720": {k: ev1280[k] for k in ("overall", "holdout_apps", "train_apps", "by_app")},
                       "synthetic_holdout_500_512": syn_m},
           "hits": {"real_1024": ev1024["hits_sample"], "real_1280": ev1280["hits_sample"]},
           "verdict": "680-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 680-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
