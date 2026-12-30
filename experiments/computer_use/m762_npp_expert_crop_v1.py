"""M762: offline training + offline evaluation of independent Notepad++ expert checkpoint.

Train: M761 docs 1-3 (30 screens, NPP vocabulary V_NPP=80 from m761_npp_vocab.json).
Eval-only held-out: M761 doc04 (10 screens) + M696 Notepad++ screens (4 screens);
no eval screenshots in training (asserted). GuiGroundV5(V=80) = 197,360 params <=1e8;
M698 recipe 35 epochs batch32 Adam lr1e-3 seed0 pos20 max1400 mild aug BCE.
0 collection, 0 live, desktop untouched. Old vocab80 / old 7 checkpoints / M758 route untouched.

Prereg: results/paper/M762_PREREG.md
Checkpoint: artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m762_npp_v1.pt
Output: results/computer_use/m762_npp_crop_v1.json
"""
import json
import random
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
import m754_sumatra_print_ood_offline_diagnosis as M754  # noqa: E402

OUT = ROOT / "results/computer_use/m762_npp_crop_v1.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m762_npp_v1.pt"
M761_DATA = ROOT / "results/computer_use/m761_npp_dataset.json"
VOCAB_PATH = ROOT / "results/computer_use/m761_npp_vocab.json"
M696_DATA = ROOT / "results/computer_use/m696_real_dataset.json"
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
EPOCHS = 35
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
KEY_MENU_LABELS = ["File", "Edit", "Search", "View", "Settings", "Tools"]
REPLACE_LABELS = ["Replace All", "Find Next", "Replace", "Close", "Find what:", "Replace with:"]
NPP_MASK_RECT = [2, 0, 2558, 1390]  # expands client_rect top (45->0) to include NPP native menu bar (GT y=23..42)


def norm_label(t):
    return M687.norm_label(t)


def load_train_screens():
    d = json.loads(M761_DATA.read_text(encoding="utf-8"))
    vocab_d = json.loads(VOCAB_PATH.read_text(encoding="utf-8"))
    vocab = list(vocab_d["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    assert len(vocab) == 80, len(vocab)
    screens = [s for s in d["screens"] if str(s["doc"]) in ("1", "2", "3")]
    assert len(screens) == 30, len(screens)
    bank = torch.empty((len(screens), 3, H0, W0), dtype=torch.uint8)
    train_s = []
    for si, sc in enumerate(screens):
        im = Image.open(ROOT / sc["screenshot"]).convert("RGB")
        assert im.size == (W0, H0), (sc["screenshot"], im.size)
        bank[si] = torch.from_numpy(np.asarray(im).copy()).permute(2, 0, 1)
        for a in sc["annotations"]:
            lab = norm_label(a.get("text", ""))
            if lab not in vmap:
                continue
            rx, ry, rw, rh = a["rect"]
            train_s.append({"screen": si, "doc": sc["doc"], "state": sc["state"], "label": lab,
                            "word_idx": vmap[lab], "rect": [rx, ry, rw, rh]})
    return vocab, vmap, screens, bank, train_s


def load_eval_screens(vmap):
    recs = []
    d = json.loads(M761_DATA.read_text(encoding="utf-8"))
    for sc in d["screens"]:
        if str(sc["doc"]) != "4":
            continue
        recs.append({"id": f"m761_doc04_{sc['state']}", "source": "m761_doc04", "doc": sc["doc"],
                     "state": sc["state"], "path": sc["screenshot"], "annotations": sc["annotations"]})
    d696 = json.loads(M696_DATA.read_text(encoding="utf-8"))
    for sc in d696["screens"]:
        if sc.get("app") != "notepadpp":
            continue
        recs.append({"id": f"m696_npp_{sc['state']}", "source": "m696_npp", "doc": "m696",
                     "state": sc["state"], "path": sc["screenshot"], "annotations": sc["annotations"]})
    assert len(recs) == 14, len(recs)
    for rec in recs:
        p = ROOT / rec["path"]
        assert p.exists(), p
        im = Image.open(p).convert("RGB")
        assert im.size == (W0, H0), (rec["id"], im.size)
        lr = {}
        for a in rec["annotations"]:
            lab = norm_label(a.get("text", ""))
            if lab in vmap:
                rx, ry, rw, rh = a["rect"]
                lr.setdefault(lab, []).append([rx, ry, rw, rh])
        rec["label_rects"] = lr
    return recs


def build_pairs(eval_recs):
    pairs = []
    for rec in eval_recs:
        lr = rec["label_rects"]
        for lab in KEY_MENU_LABELS:
            if lab in lr:
                pairs.append({"id": rec["id"], "source": rec["source"], "state": rec["state"],
                              "label": lab, "family": "key_menu", "path": rec["path"], "rects": lr[lab]})
        if rec["state"] == "replace_dialog":
            for lab in REPLACE_LABELS:
                if lab in lr:
                    pairs.append({"id": rec["id"], "source": rec["source"], "state": rec["state"],
                                  "label": lab, "family": "replace_dialog", "path": rec["path"], "rects": lr[lab]})
    return pairs


def compact(mm):
    return {"masked_top1": mm["masked_top1"], "gt_best": mm["gt_best"],
            "gt_rank_masked": mm["gt_rank_masked"],
            "gt_margin_to_masked_top1": mm["gt_margin_to_masked_top1"],
            "topk_hit_gt": mm["topk_hit_gt"]}


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    vocab, vmap, train_screens, bank, train_s = load_train_screens()
    V = len(vocab)
    print(f"[data] V={V} train_screens={len(train_screens)} train_anns={len(train_s)} "
          f"train_unique_labels={len(set(s['label'] for s in train_s))}", flush=True)
    assert len(train_s) == 1131, len(train_s)
    eval_recs = load_eval_screens(vmap)
    train_resolved = {str((ROOT / s["screenshot"]).resolve()) for s in train_screens}
    for rec in eval_recs:
        assert str((ROOT / rec["path"]).resolve()) not in train_resolved, f"eval screenshot leaked into train: {rec['path']}"
    pairs = build_pairs(eval_recs)
    key_pairs = [p for p in pairs if p["family"] == "key_menu"]
    rep_pairs = [p for p in pairs if p["family"] == "replace_dialog"]
    ra_pairs = [p for p in pairs if p["label"] == "Replace All"]
    print(f"[eval pairs] total={len(pairs)} key_menu={len(key_pairs)} replace_dialog={len(rep_pairs)} "
          f"replace_all={len(ra_pairs)}; screens={len(eval_recs)}", flush=True)
    print("[eval pair counts] key_by_label=", dict(Counter(p["label"] for p in key_pairs)),
          "replace_by_label=", dict(Counter(p["label"] for p in rep_pairs)), flush=True)
    assert len(key_pairs) == 78, len(key_pairs)
    assert len(ra_pairs) == 2, len(ra_pairs)

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M687.GuiGroundV5(V).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    assert n_params == 197360, n_params
    print(f"[model] GuiGroundV5(V={V}) params={n_params} dev={dev}", flush=True)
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
            print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} crops={len(crops)} elapsed={round(time.time()-t_train,1)}s", flush=True)
    train_sec = round(time.time() - t_train, 1)
    print(f"[train] done {train_sec}s", flush=True)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV5", "n_params": n_params,
                "vocab": vocab, "vocab_map": vmap, "crop": [CW, CH], "cell": CELL,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m762_npp_crop_v1",
                "train_docs": ["1", "2", "3"], "eval_only": ["m761_doc04", "m696_npp"],
                "mask_rect": NPP_MASK_RECT}, CKPT)

    # offline evaluation: full-screen sliding for requested labels on held-out screens
    model.eval()
    x0, y0, x1, y1 = NPP_MASK_RECT
    gxs, gys = M754.GXS, M754.GYS
    client_mask = ((gxs[None, :] >= x0) & (gxs[None, :] <= x1) &
                   (gys[:, None] >= y0) & (gys[:, None] <= y1))
    # cache image tensors per screen
    img_cache = {}
    per_pair = []
    t_ev = time.time()
    for pi, p in enumerate(pairs):
        rec_path = p["path"]
        if rec_path not in img_cache:
            img = Image.open(ROOT / rec_path).convert("RGB")
            img_cache[rec_path] = torch.from_numpy(np.asarray(img).copy()).permute(2, 0, 1).contiguous()
        img_t = img_cache[rec_path]
        gt_mask = np.zeros((M754.GH, M754.GW), dtype=bool)
        for rx, ry, rw, rh in p["rects"]:
            gt_mask |= ((gxs[None, :] >= rx) & (gxs[None, :] <= rx + rw) &
                        (gys[:, None] >= ry) & (gys[:, None] <= ry + rh))
        heat = M754._heat_of_one(model, img_t, vmap[p["label"]], dev, bs=64)
        mm = M754._metrics(heat, client_mask, gt_mask)
        row = {"id": p["id"], "source": p["source"], "state": p["state"], "label": p["label"],
               "family": p["family"], "rects": p["rects"], "metrics": compact(mm)}
        per_pair.append(row)
        if (pi + 1) % 15 == 0 or pi == 0:
            print(f"[eval] {pi+1}/{len(pairs)} {p['id']} {p['label']} pred={mm['masked_top1']['xy']} "
                  f"in_gt={mm['masked_top1']['in_gt']}", flush=True)
    eval_sec = round(time.time() - t_ev, 1)

    def agg(rows):
        n = len(rows)
        hits = sum(1 for r in rows if r["metrics"]["masked_top1"]["in_gt"])
        by_label = {}
        for lab in sorted({r["label"] for r in rows}):
            sub = [r for r in rows if r["label"] == lab]
            h = sum(1 for r in sub if r["metrics"]["masked_top1"]["in_gt"])
            ranks = [r["metrics"]["gt_rank_masked"] for r in sub]
            margins = [r["metrics"]["gt_margin_to_masked_top1"] for r in sub]
            by_label[lab] = {"n": len(sub), "hits": h, "hit_rate": round(h / max(1, len(sub)), 4),
                             "gt_rank_median": float(np.median(ranks)) if ranks else None,
                             "gt_margin_median": round(float(np.median(margins)), 4) if margins else None}
        failures = [{"id": r["id"], "source": r["source"], "state": r["state"], "label": r["label"],
                     "pred_xy": r["metrics"]["masked_top1"]["xy"], "rects": r["rects"],
                     "rank": r["metrics"]["gt_rank_masked"], "margin": r["metrics"]["gt_margin_to_masked_top1"]}
                    for r in rows if not r["metrics"]["masked_top1"]["in_gt"]]
        return {"n": n, "hits": hits, "hit_rate": round(hits / max(1, n), 4),
                "by_label": by_label, "failures": failures[:30]}

    key_agg = agg([r for r in per_pair if r["family"] == "key_menu"])
    rep_agg = agg([r for r in per_pair if r["family"] == "replace_dialog"])
    ra_agg = agg([r for r in per_pair if r["label"] == "Replace All"])
    training_ok = bool(train_sec <= 5400 and n_params == 197360)
    key_ok = bool(key_agg["hit_rate"] >= 0.80)
    ra_ok = bool(ra_agg["n"] > 0 and ra_agg["hit_rate"] >= 2.0 / 3.0)
    verdict = "762-ok" if (training_ok and key_ok and ra_ok) else "partial"
    print(f"[key_menu] {key_agg['hits']}/{key_agg['n']}={key_agg['hit_rate']} by_label={key_agg['by_label']}", flush=True)
    print(f"[replace_all] {ra_agg['hits']}/{ra_agg['n']}={ra_agg['hit_rate']}", flush=True)
    print(f"[replace_dialog] {rep_agg['hits']}/{rep_agg['n']}={rep_agg['hit_rate']}", flush=True)
    print(f"[verdict] {verdict} train={train_sec}s params={n_params} key_ok={key_ok} ra_ok={ra_ok}", flush=True)

    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": "M762 offline training + offline eval of independent Notepad++ expert checkpoint (0 collection, 0 live, desktop untouched): V_NPP=80 independent vocab (old Chinese vocab80/old 7 checkpoints/M758 route untouched); train M761 docs1-3 = 30 screens/1131 matched anns; held-out eval-only M761 doc04 10 screens + M696 NPP 4 screens (no eval screenshot in train asserted); GuiGroundV5(V=80)=197,360 params; M698 recipe 35ep batch32 Adam lr1e-3 seed0 pos20 max1400 mild aug BCE; NPP eval mask [2,0,2558,1390] includes native menu bar (raw sliding unchanged).",
            "seconds": round(time.time() - t_all, 1),
            "train_seconds": train_sec, "eval_seconds": eval_sec,
            "state_version_before": 1021,
            "audit_fast_gate": "crop_fit PASS, label_health PASS (2026-12-30 20:10)",
            "no_collection": True, "no_live": True, "desktop_untouched": True,
            "training_runs": 1, "collection_sessions": 0,
            "params": n_params, "vocab_size": V, "vocab_source": str(VOCAB_PATH.relative_to(ROOT)).replace("\\", "/"),
            "epochs": EPOCHS, "batch": BATCH, "lr": LR, "seed": SEED, "pos_weight": POS_W,
            "max_train_ann_per_epoch": MAX_TRAIN_ANN_PER_EP,
            "n_train_screens": len(train_screens), "n_train_ann": len(train_s),
            "n_train_unique_labels": len(set(s["label"] for s in train_s)),
            "train_by_state": dict(Counter(s["state"] for s in train_s)),
            "eval_screens": len(eval_recs), "eval_sources": dict(Counter(r["source"] for r in eval_recs)),
            "eval_mask_rect": NPP_MASK_RECT, "cell": CELL, "crop": [CW, CH],
            "key_menu_labels": KEY_MENU_LABELS, "replace_labels": REPLACE_LABELS,
            "eval_pairs": {"total": len(pairs), "key_menu": len(key_pairs), "replace_dialog": len(rep_pairs),
                           "replace_all": len(ra_pairs)},
            "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/"),
            "loss_history": hist,
            "eval_protocol": "M749/M736/M754 exact full-screen sliding raw_max stride128x96 cell4px 512x288; NPP mask [2,0,2558,1390] includes menu bar; target label from V_NPP; union GT rects per label per screen",
        },
        "results": {"key_menu": key_agg, "replace_all": ra_agg, "replace_dialog": rep_agg},
        "per_pair": per_pair,
        "decision": {
            "criteria": {"key_menu_overall_top1_ge_0.80": key_ok, "replace_all_top1_ge_2_of_3": ra_ok,
                         "training_le_5400s": bool(train_sec <= 5400), "params_eq_197360_le_1e8": bool(n_params == 197360)},
            "training_ok": training_ok,
            "next_if_ok": "M763 prereg Notepad++ screenshot-only guarded live suite: 5 reversible menu targets File/Edit/Search/View/Settings x3=15 trials; own NPP only; NPP mask includes menu bar; criteria draft >=4/5 targets, strict>=13/15, restored>=14/15, guard0, nonown_other0; 0 train/0 collect; then M764 7-app 28-target",
            "next_if_partial": "record partial/negative; no live; do not repeat identical recipe blindly (route per §5: more NPP screens/augmentation/fine-tune prereg); old M758 route/primary unchanged; 10^10 offline boundary unchanged",
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[m762] wrote {OUT} elapsed={res['meta']['seconds']}s", flush=True)


if __name__ == "__main__":
    main()
