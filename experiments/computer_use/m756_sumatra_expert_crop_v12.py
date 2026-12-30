"""M756: offline training + offline evaluation of a new SumatraPDF expert checkpoint.

Combines M698 datasets (M679-M686 + M696; old Chinese vocab80) with M755 new
targeted SumatraPDF dataset (36 screens/792 rows; 72 vocab80-matched rows =
打印36 + 打开36). Explicitly drops sumatrapdf from holdout (now targeted
augmentation/in-domain); holdout = {firefox, explorer, obsidian, freecad}.
Exact M698 recipe: GuiGroundV5 V=80, 197,360 params, 35 epochs, batch 32, lr 1e-3,
seed 0, pos_weight 20, max 1400 train anns/epoch, mild M687 aug. 1 GPU run,
0 collection, 0 live/desktop actions. Offline eval on saved M749/M752 and
M740-M752 Sumatra 打印 base screens + M749 saved old 打印 base screens.

Prereg: results/paper/M756_PREREG.md
Checkpoint: artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m756_crop_v12_sumatra.pt
Output: results/computer_use/m756_sumatra_expert_crop_v12.json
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
import m754_sumatra_print_ood_offline_diagnosis as M754  # noqa: E402

OUT = ROOT / "results/computer_use/m756_sumatra_expert_crop_v12.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m756_crop_v12_sumatra.pt"
OLD_CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
M698_CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m698_crop_v10.pt"
DATASETS = [
    ROOT / "results/computer_use/m679_real_dataset.json",
    ROOT / "results/computer_use/m683_real_dataset.json",
    ROOT / "results/computer_use/m685_real_dataset.json",
    ROOT / "results/computer_use/m686_real_dataset.json",
    ROOT / "results/computer_use/m696_real_dataset.json",
    ROOT / "results/computer_use/m755_sumatra_toolbar_dataset.json",
]
M749_JSON = ROOT / "results/computer_use/m749_word_routed_ensemble_suite_v10_guarded.json"
SUMATRA_SUITES = [
    ("m740", ROOT / "results/computer_use/m740_ensemble_full_suite_v6_guarded.json"),
    ("m746", ROOT / "results/computer_use/m746_6model_ensemble_suite_v7_guarded.json"),
    ("m747", ROOT / "results/computer_use/m747_word_routed_ensemble_suite_v8_guarded.json"),
    ("m748", ROOT / "results/computer_use/m748_word_routed_ensemble_suite_v9_guarded.json"),
    ("m749", ROOT / "results/computer_use/m749_word_routed_ensemble_suite_v10_guarded.json"),
    ("m750", ROOT / "results/computer_use/m750_minimal6_routed_suite_v11_guarded.json"),
    ("m751", ROOT / "results/computer_use/m751_minimal6_routed_suite_v12_guarded.json"),
    ("m752", ROOT / "results/computer_use/m752_minimal6_routed_suite_v13_guarded.json"),
]
OLD_PRINT_KEYS = ["writer:打印", "calc:打印", "impress:打印", "draw:打印"]
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
EPOCHS = 35
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
HOLDOUT_APPS = {"firefox", "explorer", "obsidian", "freecad"}  # sumatrapdf explicitly removed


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


def load_eval_records():
    recs = []
    # Eval A: Sumatra 打印 saved base screenshots (24; primary m749/m752 6)
    for suite, jp in SUMATRA_SUITES:
        d = json.loads(jp.read_text(encoding="utf-8"))
        for r in d["results"]["sumatrapdf:打印"]:
            p = ROOT / r["screenshot_base"]
            assert p.exists(), p
            recs.append({
                "id": f"{suite}_t{r['trial']}", "group": "sumatra_print", "primary": suite in ("m749", "m752"),
                "suite": suite, "trial": r["trial"], "target_key": "sumatrapdf:打印",
                "app": "sumatrapdf", "path": str(p.relative_to(ROOT)).replace("\\", "/"),
                "gt_rect": r["uia_gt_rect"] or [30, 26, 28, 26],
                "client_rect": r.get("client_rect") or [2, -6, 2558, 1389],
                "json_pred_xy": r.get("pred_xy"),
            })
    # Eval B: M749 saved old 打印 base screenshots (writer/calc/impress/draw x3=12)
    d749 = json.loads(M749_JSON.read_text(encoding="utf-8"))
    for key in OLD_PRINT_KEYS:
        for r in d749["results"][key]:
            p = ROOT / r["screenshot_base"]
            assert p.exists(), p
            recs.append({
                "id": f"{key}_t{r['trial']}".replace(":", "_"), "group": "old_print", "primary": False,
                "suite": "m749", "trial": r["trial"], "target_key": key, "app": key.split(":")[0],
                "path": str(p.relative_to(ROOT)).replace("\\", "/"),
                "gt_rect": r["uia_gt_rect"], "client_rect": r.get("client_rect") or [2, -6, 2558, 1389],
                "json_pred_xy": r.get("pred_xy"),
            })
    return recs


def compact_metrics(mm):
    return {
        "masked_top1": mm["masked_top1"],
        "gt_best": mm["gt_best"],
        "gt_rank_masked": mm["gt_rank_masked"],
        "gt_margin_to_masked_top1": mm["gt_margin_to_masked_top1"],
        "topk_hit_gt": mm["topk_hit_gt"],
    }


def load_state_model(path, dev, vocab):
    ck = torch.load(str(path), map_location="cpu", weights_only=False)
    assert list(ck["vocab"]) == vocab, f"vocab mismatch {path.name}"
    m = M687.GuiGroundV5(len(vocab)).to(dev)
    m.load_state_dict(ck["state_dict"])
    m.eval()
    return m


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
    train_s = [s for s in samples if not s["is_holdout"]]
    hold_s = [s for s in samples if s["is_holdout"]]
    print(f"[data] screens={len(screens)} V={V} matched={len(samples)} train={len(train_s)} holdout={len(hold_s)}", flush=True)
    print("[train by app]", dict(Counter(s["app"] for s in train_s)), flush=True)
    print("[holdout by app]", dict(Counter(s["app"] for s in hold_s)), flush=True)
    print("[train labels print/open]", {k: sum(1 for s in train_s if s["label"] == k) for k in ("打印", "打开")}, flush=True)
    assert len(screens) == 133, len(screens)
    assert len(samples) == 2199, len(samples)
    assert len(train_s) == 2198, len(train_s)

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M687.GuiGroundV5(V).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] GuiGroundV5(V={V}) params={n_params} dev={dev}", flush=True)
    assert n_params == 197360, n_params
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
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m756_crop_v12_sumatra",
                "holdout_apps": sorted(HOLDOUT_APPS), "train_apps": sorted(set(s["app"] for s in train_s)),
                "datasets": [str(p.relative_to(ROOT)).replace("\\", "/") for p in DATASETS]}, CKPT)

    # ---------------- offline evaluation (eval-only saved base screenshots) ----------------
    eval_records = load_eval_records()
    train_paths = {str((ROOT / s["screenshot"]).resolve()) for s in screens}
    for er in eval_records:
        assert str((ROOT / er["path"]).resolve()) not in train_paths, f"eval screenshot leaked into train: {er['path']}"
    print(f"[eval] records={len(eval_records)} sumatra_all={sum(1 for r in eval_records if r['group']=='sumatra_print')} "
          f"sumatra_primary={sum(1 for r in eval_records if r['group']=='sumatra_print' and r['primary'])} "
          f"old_print={sum(1 for r in eval_records if r['group']=='old_print')}", flush=True)

    # load eval models: new, M687, M698 (same vocab80)
    model_new = load_state_model(CKPT, dev, vocab)
    model_m687 = load_state_model(OLD_CKPT, dev, vocab)
    model_m698 = load_state_model(M698_CKPT, dev, vocab)
    eval_models = {"new": model_new, "m687": model_m687, "m698": model_m698}
    cand_models = {
        "new_alone": ["new"],
        "new_plus_m687": ["new", "m687"],
        "new_plus_m698": ["new", "m698"],
        "new_plus_m687_m698": ["new", "m687", "m698"],
        "m687_plus_m698_baseline": ["m687", "m698"],
    }
    cand_params = {
        "new_alone": 197360,
        "new_plus_m687": 394720,
        "new_plus_m698": 394720,
        "new_plus_m687_m698": 592080,
        "m687_plus_m698_baseline": 394720,
    }
    wi = vmap["打印"]
    gxs = M754.GXS
    gys = M754.GYS
    per_image = {}
    t_ev = time.time()
    for ei, er in enumerate(eval_records):
        img = Image.open(ROOT / er["path"]).convert("RGB")
        assert img.size == (W0, H0), (er["id"], img.size)
        img_t = torch.from_numpy(np.asarray(img).copy()).permute(2, 0, 1).contiguous()
        gx, gy, gw, gh = er["gt_rect"]
        gt_mask = ((gxs[None, :] >= gx) & (gxs[None, :] <= gx + gw) &
                   (gys[:, None] >= gy) & (gys[:, None] <= gy + gh))
        x0, y0, x1, y1 = er["client_rect"]
        client_mask = ((gxs[None, :] >= x0) & (gxs[None, :] <= x1) &
                       (gys[:, None] >= y0) & (gys[:, None] <= y1))
        heats = {}
        for mname, mmodel in eval_models.items():
            heats[mname] = M754._heat_of_one(mmodel, img_t, wi, dev, bs=64)
        cand_out = {}
        for cname, ml in cand_models.items():
            h = sum(heats[m] for m in ml) / float(len(ml))
            cand_out[cname] = compact_metrics(M754._metrics(h, client_mask, gt_mask))
        per_image[er["id"]] = {**{k: er[k] for k in ("id", "group", "primary", "target_key", "app", "suite", "trial", "path", "gt_rect", "client_rect", "json_pred_xy")},
                               "candidates": cand_out}
        if ei % 4 == 0:
            print(f"[eval] {ei+1}/{len(eval_records)} {er['id']} 2model_base={cand_out['m687_plus_m698_baseline']['masked_top1']['xy']} "
                  f"new_alone={cand_out['new_alone']['masked_top1']['xy']}", flush=True)
    eval_sec = round(time.time() - t_ev, 1)

    def group_records(group):
        if group == "sumatra_primary":
            return [r for r in eval_records if r["group"] == "sumatra_print" and r["primary"]]
        if group == "sumatra_all":
            return [r for r in eval_records if r["group"] == "sumatra_print"]
        if group == "old_print":
            return [r for r in eval_records if r["group"] == "old_print"]
        raise KeyError(group)

    def summarize(group):
        recs = group_records(group)
        out = {}
        for cname in list(cand_models.keys()):
            hits = 0
            per_target = {}
            for r in recs:
                cm = per_image[r["id"]]["candidates"][cname]
                hit = bool(cm["masked_top1"]["in_gt"])
                hits += int(hit)
                tk = r["target_key"]
                per_target.setdefault(tk, {"n": 0, "hits": 0})
                per_target[tk]["n"] += 1
                per_target[tk]["hits"] += int(hit)
            ranks = [per_image[r["id"]]["candidates"][cname]["gt_rank_masked"] for r in recs]
            margins = [per_image[r["id"]]["candidates"][cname]["gt_margin_to_masked_top1"] for r in recs]
            failures = []
            for r in recs:
                cm = per_image[r["id"]]["candidates"][cname]
                if not cm["masked_top1"]["in_gt"]:
                    failures.append({"id": r["id"], "pred_xy": cm["masked_top1"]["xy"],
                                     "gt_rect": r["gt_rect"], "gt_best_xy": cm["gt_best"]["xy"],
                                     "rank": cm["gt_rank_masked"], "margin": cm["gt_margin_to_masked_top1"]})
            out[cname] = {
                "n": len(recs), "params": cand_params[cname],
                "masked_top1_hits_gt": hits, "hit_rate": round(hits / max(1, len(recs)), 4),
                "per_target": per_target,
                "gt_rank_median": float(np.median(ranks)) if ranks else None,
                "gt_margin_median": round(float(np.median(margins)), 4) if margins else None,
                "failures": failures[:12],
            }
        return out

    agg = {
        "sumatra_primary": summarize("sumatra_primary"),
        "sumatra_all": summarize("sumatra_all"),
        "old_print": summarize("old_print"),
    }
    # selection per prereg criteria
    order = ["new_alone", "new_plus_m687", "new_plus_m698", "new_plus_m687_m698"]
    passing = []
    for cname in order:
        sp = agg["sumatra_primary"][cname]
        sa = agg["sumatra_all"][cname]
        op = agg["old_print"][cname]
        pass_sumatra = bool(sp["masked_top1_hits_gt"] >= 5 and sa["masked_top1_hits_gt"] >= 20)
        pass_old = bool(op["masked_top1_hits_gt"] >= 11 and all(v["hits"] >= 2 for v in op["per_target"].values()))
        ok = bool(pass_sumatra and pass_old)
        if ok:
            passing.append(cname)
        print(f"[cand {cname}] params={cand_params[cname]} su_primary={sp['masked_top1_hits_gt']}/6 "
              f"su_all={sa['masked_top1_hits_gt']}/24 old_print={op['masked_top1_hits_gt']}/12 "
              f"pass_sumatra={pass_sumatra} pass_old={pass_old} ok={ok}", flush=True)
    # pick by lowest params, then primary hits desc, old hits desc, mean rank asc
    def sort_key(c):
        return (cand_params[c],
                -agg["sumatra_primary"][c]["masked_top1_hits_gt"],
                -agg["old_print"][c]["masked_top1_hits_gt"],
                agg["sumatra_primary"][c]["gt_rank_median"] if agg["sumatra_primary"][c]["gt_rank_median"] is not None else 1e9)
    selected = sorted(passing, key=sort_key)[0] if passing else None
    training_ok = bool(train_sec <= 5400 and n_params == 197360)
    verdict = "756-ok" if (training_ok and selected is not None) else "partial"
    print(f"[verdict] {verdict} train_sec={train_sec} params={n_params} passing={passing} selected={selected}", flush=True)

    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": "M756 offline training + offline eval of new SumatraPDF expert checkpoint (1 GPU train run, 0 collection, 0 live, desktop untouched); M698 datasets + M755 new Sumatra rows; sumatrapdf explicitly removed from holdout; eval-only saved M749/M752 + M740-M752 Sumatra 打印 base screens and M749 old 打印 base screens (not in training).",
            "seconds": round(time.time() - t_all, 1),
            "train_seconds": train_sec, "eval_seconds": eval_sec,
            "state_version_before": 1013,
            "audit_fast_gate": "crop_fit PASS, label_health PASS (2026-12-30 16:10)",
            "no_collection": True, "no_live": True, "desktop_untouched": True,
            "training_runs": 1, "collection_sessions": 0,
            "params": n_params, "vocab_size": V,
            "epochs": EPOCHS, "batch": BATCH, "lr": LR, "seed": SEED, "pos_weight": POS_W,
            "max_train_ann_per_epoch": MAX_TRAIN_ANN_PER_EP,
            "n_screens": len(screens), "n_matched": len(samples),
            "n_train_ann": len(train_s), "n_holdout_ann": len(hold_s),
            "train_by_app": dict(Counter(s["app"] for s in train_s)),
            "holdout_by_app": dict(Counter(s["app"] for s in hold_s)),
            "train_label_counts": {"打印": sum(1 for s in train_s if s["label"] == "打印"),
                                   "打开": sum(1 for s in train_s if s["label"] == "打开")},
            "holdout_apps": sorted(HOLDOUT_APPS),
            "holdout_note": "EXPLICIT: sumatrapdf removed from holdout; now targeted augmentation/in-domain; existing M749 primary results unchanged",
            "datasets": [str(p.relative_to(ROOT)).replace("\\", "/") for p in DATASETS],
            "m755_screens": 36, "m755_vocab80_matched": 72,
            "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/"),
            "eval_protocol": "M749/M736 exact full-screen sliding raw_max stride128x96 cell4px 512x288 + client mask [2,-6,2558,1389], target 打印; eval-only saved base screenshots",
            "eval_counts": {"sumatra_primary": 6, "sumatra_all": 24, "old_print": 12},
            "candidates": {c: {"models": cand_models[c], "params": cand_params[c]} for c in cand_models},
            "loss_history": hist,
        },
        "results": agg,
        "per_image": per_image,
        "decision": {
            "criteria": {
                "sumatra": "primary top1 >=5/6 AND all history top1 >=20/24",
                "old_print": "old print 12 screens top1 >=11/12 AND each old print target >=2/3",
                "selection": "lowest params, then primary hits desc, old hits desc, lower primary median rank",
            },
            "passing_candidates": passing,
            "selected_candidate": selected,
            "selected_params": cand_params[selected] if selected else None,
            "training_ok": training_ok,
            "next_if_ok": "M757 prereg 23-target guarded live suite: 打印 -> selected candidate; 打开/媒体(M) Alt+M -> M687+M698 2-model; other 20 -> 6-model; union 6 frozen + new = 7x197,360=1,381,520 <=1e8; 0 train/0 collect; 69 trials; live criteria TBD in M757 prereg",
            "next_if_partial": "record partial/negative; no live; do not repeat identical recipe blindly (per §5 route: e.g. oversample 打印, more diverse Sumatra states/data, or fine-tune recipe with new prereg); M749 primary unchanged",
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[m756] wrote {OUT} elapsed={res['meta']['seconds']}s", flush=True)


if __name__ == "__main__":
    main()
