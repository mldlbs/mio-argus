"""M702: crop grounding v11 with dedup-first training GT (97 screens, old Chinese
vocab80 fixed V=80, GuiGroundV5(80) 197,360 params, 35ep seed0 M687 protocol).
Eval legacy M687 333 crops split dup/unique/dedup_first/non_first + old80 holdout
SumatraPDF dedup-first crops + train dedup sanity. 1 train, 0 collect.
Prereg: results/paper/M702_PREREG.md.
"""
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687  # noqa: E402

OUT = ROOT / "results/computer_use/m702_crop_v11_dedup.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m702_crop_v11_dedup.pt"
OLD_CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
DATASETS = [ROOT / "results/computer_use/m679_real_dataset.json",
            ROOT / "results/computer_use/m683_real_dataset.json",
            ROOT / "results/computer_use/m685_real_dataset.json",
            ROOT / "results/computer_use/m686_real_dataset.json",
            ROOT / "results/computer_use/m696_real_dataset.json"]
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
EPOCHS = 35
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
EVAL_CROPS_PER_ANN = 3
TRAIN_EVAL_SAMPLE_ANNS = 400
HOLDOUT_APPS = {"sumatrapdf", "firefox", "explorer", "obsidian", "freecad"}
OLD_HOLDOUT_APPS = {"sumatrapdf", "explorer", "obsidian", "freecad"}


def norm_label(t):
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    s = s.replace("&", "").strip()
    return s


def load_screens(paths):
    screens = []
    for path in paths:
        if not path.exists():
            continue
        d = json.loads(path.read_text(encoding="utf-8"))
        tag = path.stem.split("_")[0]
        for sc in d["screens"]:
            screens.append({"app": sc["app"], "state": sc["state"], "screenshot": sc["screenshot"],
                            "annotations": sc["annotations"], "set": tag})
    return screens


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


def make_eval_crops(samples, rng, carry_meta=False):
    out = []
    for smp in samples:
        for _ in range(EVAL_CROPS_PER_ANN):
            r = M687.sample_crop_fixed(rng, smp["rect"])
            if r is None:
                continue
            x0, y0, box = r
            rec = {"screen": smp["screen"], "app": smp["app"], "state": smp["state"],
                   "set": smp["set"], "label": smp["label"], "word_idx": smp["word_idx"],
                   "x0": x0, "y0": y0, "box": box,
                   "area_frac": round((box[2] * box[3]) / (CW * CH), 6)}
            if carry_meta:
                rec["is_dup"] = smp.get("is_dup", False)
                rec["is_first"] = smp.get("is_first", True)
            out.append(rec)
    return out


def eval_crops(model, bank, crops, dev, bs=64):
    model.eval()
    rows = []
    with torch.no_grad():
        for i in range(0, len(crops), bs):
            chunk = crops[i:i + bs]
            xs = [bank[c["screen"]][:, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW] for c in chunk]
            xb = M687.norm(torch.stack(xs)).to(dev)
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
                             **({kk: c[kk] for kk in ("is_dup", "is_first")} if "is_dup" in c else {}),
                             "pred_xy": [round(px, 1), round(py, 1)], "hit": hit})

    def summ(sub):
        n = len(sub)
        h = sum(1 for r in sub if r["hit"])
        return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
                "chance_area_mean": None if not sub else round(float(np.mean([r["area_frac"] for r in sub])), 6)}

    by_app = {app: summ([r for r in rows if r["app"] == app]) for app in sorted({r["app"] for r in rows})}
    hit_labels = Counter(r["label"] for r in rows if r["hit"])
    out = {"overall": summ(rows), "by_app": by_app,
           "hit_label_counts": dict(hit_labels.most_common(25)),
           "hits_sample": [r for r in rows if r["hit"]][:50]}
    if rows and "is_dup" in rows[0]:
        out["split"] = {
            "duplicate_label_anns": summ([r for r in rows if r["is_dup"]]),
            "unique_label_anns": summ([r for r in rows if not r["is_dup"]]),
            "dedup_first": summ([r for r in rows if r["is_first"]]),
            "non_first": summ([r for r in rows if not r["is_first"]]),
            "by_label": {lab: summ([r for r in rows if r["label"] == lab]) for lab in sorted({r["label"] for r in rows})},
        }
    return out


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    ck_old = torch.load(str(OLD_CKPT), map_location="cpu", weights_only=False)
    vocab = list(ck_old["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    V = len(vocab)
    assert V == 80, V
    screens = load_screens(DATASETS)
    bank, samples = load_bank(screens, vmap)
    train_all = [s for s in samples if not s["is_holdout"]]
    hold_s = [s for s in samples if s["is_holdout"]]
    # dedup-first per screen for training annotations
    seen = set()
    train_s = []
    dropped = 0
    for smp in train_all:
        key = (smp["screen"], smp["label"])
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        train_s.append(smp)
    print(f"[data] screens={len(screens)} V={V} matched={len(samples)} "
          f"train_all={len(train_all)} dedup_dropped={dropped} train_dedup={len(train_s)} holdout={len(hold_s)}",
          flush=True)
    print("[train_dedup by app]", dict(Counter(s["app"] for s in train_s)), flush=True)
    print("[holdout by app]", dict(Counter(s["app"] for s in hold_s)), flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M687.GuiGroundV5(V).to(dev)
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
            r = M687.sample_crop_aug(train_rng, smp["rect"])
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
            print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} crops={len(crops)} elapsed={round(time.time()-t_train,1)}s",
                  flush=True)
    train_sec = round(time.time() - t_train, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV5", "n_params": n_params,
                "vocab": vocab, "vocab_map": vmap, "crop": [CW, CH], "cell": CELL,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m702_crop_v11_dedup"}, CKPT)
    print(f"[train] done {train_sec}s", flush=True)

    # (a) legacy M687 holdout 111 anns / 333 crops exact protocol, with dup/unique split meta
    legacy_screens = load_screens(DATASETS[:4])
    legacy_hold = []
    for sc in legacy_screens:
        if sc["app"] not in OLD_HOLDOUT_APPS:
            continue
        anns_raw = []
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if lab in vmap:
                anns_raw.append((a, lab))
        lc = Counter(lab for _, lab in anns_raw)
        seen_l = set()
        for a, lab in anns_raw:
            is_first = lab not in seen_l
            seen_l.add(lab)
            rx, ry, rw, rh = a["rect"]
            legacy_hold.append({"screen": None, "app": sc["app"], "state": sc["state"], "set": sc["set"],
                                "label": lab, "word_idx": vmap[lab], "rect": [rx, ry, rw, rh],
                                "is_dup": lc[lab] > 1, "is_first": is_first})
    idx_map = {(sc["set"], sc["app"], sc["state"]): si for si, sc in enumerate(screens)}
    for smp in legacy_hold:
        smp["screen"] = idx_map[(smp["set"], smp["app"], smp["state"])]
    legacy_rng = np.random.RandomState(SEED + 29)
    legacy_crops = make_eval_crops(legacy_hold, legacy_rng, carry_meta=True)
    print(f"[legacy] anns={len(legacy_hold)} crops={len(legacy_crops)}", flush=True)

    # (b) old80 holdout SumatraPDF all matched anns, dedup-first per screen, x3 crops
    sumatra_all = [s for s in hold_s if s["app"] == "sumatrapdf"]
    seen_s = set()
    sumatra_dedup = []
    for smp in sumatra_all:
        key = (smp["screen"], smp["label"])
        if key in seen_s:
            continue
        seen_s.add(key)
        sumatra_dedup.append({**smp, "is_first": True})
    sumatra_rng = np.random.RandomState(SEED + 129)
    sumatra_crops = make_eval_crops(sumatra_dedup, sumatra_rng, carry_meta=False)
    # (c) train dedup sanity
    tr_rng = np.random.RandomState(SEED + 329)
    tr_samp = train_s
    if len(tr_samp) > TRAIN_EVAL_SAMPLE_ANNS:
        sel = sorted(tr_rng.choice(len(tr_samp), size=TRAIN_EVAL_SAMPLE_ANNS, replace=False).tolist())
        tr_samp = [tr_samp[i] for i in sel]
    train_crops = make_eval_crops(tr_samp, tr_rng, carry_meta=False)
    print(f"[eval crops] legacy={len(legacy_crops)} sumatra_dedup={len(sumatra_crops)} train_dedup={len(train_crops)}",
          flush=True)
    t_ev = time.time()
    ev_legacy = eval_crops(model, bank, legacy_crops, dev)
    ev_sumatra = eval_crops(model, bank, sumatra_crops, dev)
    ev_train = eval_crops(model, bank, train_crops, dev)
    eval_sec = round(time.time() - t_ev, 1)
    for name, ev in (("legacy_m687_sumatra_333", ev_legacy), ("old80_sumatra_dedup_first", ev_sumatra),
                     ("train_dedup_sanity", ev_train)):
        print(f"[{name}]", json.dumps(ev, ensure_ascii=False)[:2000], flush=True)
    res = {"status": "ok",
           "meta": {"note": "M702 crop v11 dedup-first GT retrain: merged 97 screens old vocab80 fixed V=80, "
                            "GuiGroundV5(80) 197,360 params, train annotations deduplicated per screen (same label "
                            "keep first occurrence only; UIA grid replicas dropped), 35ep batch32 lr1e-3 seed0 "
                            "max1400 ann/ep mild aug; eval legacy M687 holdout 111 anns/333 crops exact + split "
                            "dup/unique/dedup_first/non_first, old80 holdout SumatraPDF dedup-first crops, train "
                            "dedup sanity; 1 train 0 collect; original datasets unmodified",
                    "params": n_params, "vocab_size": V, "n_screens": len(screens),
                    "n_matched": len(samples), "train_all_ann": len(train_all),
                    "dedup_dropped": dropped, "n_train_ann": len(train_s), "n_holdout_ann": len(hold_s),
                    "train_by_app": dict(Counter(s["app"] for s in train_s)),
                    "holdout_by_app": dict(Counter(s["app"] for s in hold_s)),
                    "epochs": EPOCHS, "batch": BATCH, "lr": LR, "pos_weight": POS_W,
                    "train_seconds": train_sec, "train_minutes": round(train_sec / 60.0, 2),
                    "eval_seconds": eval_sec, "elapsed_seconds": round(time.time() - t_all, 1),
                    "n_legacy_crops": len(legacy_crops), "n_sumatra_dedup_crops": len(sumatra_crops),
                    "n_train_dedup_crops": len(train_crops), "loss_history": hist},
           "results": {"legacy_m687_sumatra_333": ev_legacy,
                       "old80_sumatra_dedup_first": ev_sumatra,
                       "train_dedup_sanity": ev_train},
           "verdict": "702-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 702-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
