"""M689: train M687-config GuiGroundV5 seed1 and evaluate seed0/seed1/2-seed probability
ensemble + scale TTA (0.95/1.0/1.05) on holdout SumatraPDF and train sanity crops.
1 training run, 0 collection. Prereg: results/paper/M689_PREREG.md.
"""
import json
import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

import sys
ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687

OUT = ROOT / "results/computer_use/m689_m687_seed1_ensemble_tta.json"
CKPT0 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
CKPT1 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m689_crop_v5_seed1.pt"
CW, CH = 512, 288
CELL = 4
EPOCHS = 35
BATCH = 32
LR = 1e-3
SEED1 = 1
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
TRAIN_EVAL_SAMPLE_ANNS = 400
TTA_SCALES = [0.95, 1.0, 1.05]


def train_seed1(bank, train_s, vocab, vmap, dev):
    torch.manual_seed(SEED1)
    np.random.seed(SEED1)
    random.seed(SEED1)
    model = M687.GuiGroundV5(len(vocab)).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    gen = torch.Generator(device=dev)
    gen.manual_seed(SEED1)
    rng = np.random.RandomState(SEED1)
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
            print(f"[seed1 epoch {ep+1}/{EPOCHS}] bce={avg} crops={len(crops)} elapsed={round(time.time()-t_train,1)}s",
                  flush=True)
    train_sec = round(time.time() - t_train, 1)
    CKPT1.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV5", "n_params": n_params,
                "vocab": vocab, "vocab_map": vmap, "crop": [CW, CH], "cell": CELL,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "seed": SEED1, "version": "m689_crop_v5_seed1"},
               CKPT1)
    model.eval()
    return model, n_params, train_sec, hist


def load_model(ckpt, vocab, dev):
    m = M687.GuiGroundV5(len(vocab)).to(dev)
    ck = torch.load(str(ckpt), map_location="cpu", weights_only=False)
    m.load_state_dict(ck["state_dict"])
    m.eval()
    return m


def eval_variants(models, names, bank, crops, dev, bs=64):
    """Evaluate single models, ensemble (mean sigmoid), and scale TTA (mean sigmoid over
    scales 0.95/1.0/1.05 mapped back to original coords) for single and ensemble."""
    n = len(crops)
    gh, gw = 72, 128
    grid_cache = {}
    for s in TTA_SCALES:
        # input zoom grid: input coord = out_norm / s ; back grid: sample tta heatmap at s*orig_norm
        theta_in = torch.zeros(bs, 2, 3, device=dev)
        theta_in[:, 0, 0] = 1.0 / s
        theta_in[:, 1, 1] = 1.0 / s
        theta_back = torch.zeros(bs, 2, 3, device=dev)
        theta_back[:, 0, 0] = s
        theta_back[:, 1, 1] = s
        grid_cache[s] = (
            F.affine_grid(theta_in, (bs, 3, CH, CW), align_corners=False),
            F.affine_grid(theta_back, (bs, 1, gh, gw), align_corners=False),
        )
    # accumulators: key -> list of per-crop prob maps [gh*gw] tensor on cpu
    keys = [f"{nm}" for nm in names] + [f"ens"] + [f"{nm}_tta" for nm in names] + ["ens_tta"]
    probs = {k: [] for k in keys}
    with torch.no_grad():
        for i in range(0, n, bs):
            chunk = crops[i:i + bs]
            b = len(chunk)
            xs = [bank[c["screen"]][:, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW] for c in chunk]
            xb = M687.norm(torch.stack(xs)).to(dev)
            widx = torch.tensor([c["word_idx"] for c in chunk], device=dev)
            per_model_scale = {}
            for nm, model in zip(names, models):
                for s in TTA_SCALES:
                    gin, gback = grid_cache[s]
                    if s == 1.0:
                        xin = xb
                    else:
                        xin = F.grid_sample(xb, gin[:b], mode="bilinear", padding_mode="border", align_corners=False)
                    logits = model(xin)
                    sel = logits[torch.arange(b, device=dev), widx].unsqueeze(1)  # [b,1,gh,gw]
                    if s != 1.0:
                        sel = F.grid_sample(sel, gback[:b], mode="bilinear", padding_mode="border", align_corners=False)
                    p = torch.sigmoid(sel).view(b, -1)
                    per_model_scale[(nm, s)] = p
                    if s == 1.0:
                        probs[nm].append(p.cpu())
            # accumulate tta per model
            for nm in names:
                tta_p = sum(per_model_scale[(nm, s)] for s in TTA_SCALES) / len(TTA_SCALES)
                probs[f"{nm}_tta"].append(tta_p.cpu())
            ens = sum(per_model_scale[(nm, 1.0)] for nm in names) / len(names)
            probs["ens"].append(ens.cpu())
            ens_tta = sum(per_model_scale[(nm, s)] for nm in names for s in TTA_SCALES) / (len(names) * len(TTA_SCALES))
            probs["ens_tta"].append(ens_tta.cpu())
    res = {}
    for k in keys:
        allp = torch.cat(probs[k], dim=0)
        rows = []
        for c, pv in zip(crops, allp):
            gi = int(pv.argmax().item())
            row_, col_ = divmod(gi, gw)
            px, py = (col_ + 0.5) * 4, (row_ + 0.5) * 4
            bx, by, bw, bh = c["box"]
            hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
            rows.append({"app": c["app"], "state": c["state"], "set": c["set"], "label": c["label"],
                         "area_frac": c["area_frac"], "pred_xy": [round(px, 1), round(py, 1)], "hit": hit})
        nn = len(rows)
        hh = sum(1 for r in rows if r["hit"])
        from collections import Counter
        by_app = {}
        for app in sorted({r["app"] for r in rows}):
            sub = [r for r in rows if r["app"] == app]
            h2 = sum(1 for r in sub if r["hit"])
            by_app[app] = {"n": len(sub), "hit": h2, "hit_rate": round(h2 / max(1, len(sub)), 4)}
        res[k] = {"n": nn, "hit_n": hh, "hit_rate": round(hh / max(1, nn), 4),
                  "chance_area_mean": round(float(np.mean([r["area_frac"] for r in rows])), 6),
                  "by_app": by_app,
                  "hit_label_counts": dict(Counter(r["label"] for r in rows if r["hit"]).most_common(15)),
                  "hits_sample": [r for r in rows if r["hit"]][:30]}
    return res


def main():
    t_all = time.time()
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
    ck0 = torch.load(str(CKPT0), map_location="cpu", weights_only=False)
    assert list(ck0["vocab"]) == list(vocab), "vocab mismatch vs M687 checkpoint"
    t0 = time.time()
    if CKPT1.exists():
        # reuse seed1 checkpoint trained earlier in this milestone (eval-only rerun after grid fix)
        m1 = load_model(CKPT1, vocab, dev)
        ck1 = torch.load(str(CKPT1), map_location="cpu", weights_only=False)
        n_params = int(ck1.get("n_params", sum(p.numel() for p in m1.parameters())))
        train_sec = 0.0
        hist = []
        print(f"[seed1] reused existing checkpoint {CKPT1} params={n_params}", flush=True)
    else:
        m1, n_params, train_sec, hist = train_seed1(bank, train_s, vocab, vmap, dev)
        print(f"[seed1] trained {train_sec}s params={n_params}", flush=True)
    m0 = load_model(CKPT0, vocab, dev)
    eval_rng = np.random.RandomState(SEED1 - 1 + 29)  # 29 same as M687
    hold_crops = M687.make_eval_crops(hold_s, eval_rng)
    tr_samp = train_s
    if len(tr_samp) > TRAIN_EVAL_SAMPLE_ANNS:
        sel = sorted(eval_rng.choice(len(tr_samp), size=TRAIN_EVAL_SAMPLE_ANNS, replace=False).tolist())
        tr_samp = [tr_samp[i] for i in sel]
    train_crops = M687.make_eval_crops(tr_samp, eval_rng)
    hold_res = eval_variants([m0, m1], ["seed0", "seed1"], bank, hold_crops, dev)
    train_res = eval_variants([m0, m1], ["seed0", "seed1"], bank, train_crops, dev)
    print("[holdout]", {k: (v["hit_n"], v["n"], v["hit_rate"]) for k, v in hold_res.items()}, flush=True)
    print("[train]", {k: (v["hit_n"], v["n"], v["hit_rate"]) for k, v in train_res.items()}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M689 M687-config GuiGroundV5 (197,360 params, mild aug, 35ep) seed1 train + seed0/seed1/"
                            "2-seed ensemble/scale-TTA(0.95/1.0/1.05) eval on M687 eval crops (holdout SumatraPDF 333; "
                            "train sanity 1200); 1 training run, 0 collection",
                    "params": n_params, "vocab_size": V, "seed1": SEED1, "epochs": EPOCHS,
                    "batch": BATCH, "lr": LR, "tta_scales": TTA_SCALES,
                    "train_seconds": train_sec, "elapsed_seconds": round(time.time() - t_all, 1),
                    "loss_history_seed1": hist,
                    "n_holdout_crops": len(hold_crops), "n_train_crops": len(train_crops)},
           "results": {"holdout_crops": {k: {kk: vv for kk, vv in v.items() if kk != "hits_sample"}
                                         for k, v in hold_res.items()},
                       "train_crops_sanity": {k: {kk: vv for kk, vv in v.items() if kk != "hits_sample"}
                                              for k, v in train_res.items()}},
           "hits": {"holdout": {k: v["hits_sample"] for k, v in hold_res.items()}},
           "verdict": "689-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 689-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
