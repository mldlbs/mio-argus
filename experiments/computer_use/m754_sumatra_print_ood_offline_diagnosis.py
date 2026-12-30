"""M754: offline blocking-instrument diagnosis of SumatraPDF `打印` OOD boundary.

Reads ONLY existing saved base screenshots and 6 frozen checkpoints; 0 training,
0 collection, 0 live/desktop actions (no pyautogui/win32 imports).
Reproduces M749/M736 full-screen sliding logit heatmaps (raw_max, stride 128x96,
cell 4px, 512x288 crops) and client-area mask; reports per-checkpoint and
ensemble/subset GT logit/rank/margin/top-k diagnostics.

Prereg: results/paper/M754_PREREG.md
Output: results/computer_use/m754_sumatra_print_ood_offline_diagnosis.json
"""
import hashlib
import itertools
import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687  # noqa: E402

OUT = ROOT / "results/computer_use/m754_sumatra_print_ood_offline_diagnosis.json"
CK_DIR = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1"
CKPTS = [
    ("m687_crop_v5", CK_DIR / "policy_gui_ground_m687_crop_v5.pt"),
    ("m689_seed1", CK_DIR / "policy_gui_ground_m689_crop_v5_seed1.pt"),
    ("m690_crop_v7", CK_DIR / "policy_gui_ground_m690_crop_v7.pt"),
    ("m693_crop_v8", CK_DIR / "policy_gui_ground_m693_crop_v8.pt"),
    ("m698_crop_v10", CK_DIR / "policy_gui_ground_m698_crop_v10.pt"),
    ("m702_dedup", CK_DIR / "policy_gui_ground_m702_crop_v11_dedup.pt"),
]

SUITES = [
    ("m740", ROOT / "results/computer_use/m740_ensemble_full_suite_v6_guarded.json", "m740_scratch", False),
    ("m746", ROOT / "results/computer_use/m746_6model_ensemble_suite_v7_guarded.json", "m746_scratch", False),
    ("m747", ROOT / "results/computer_use/m747_word_routed_ensemble_suite_v8_guarded.json", "m747_scratch", False),
    ("m748", ROOT / "results/computer_use/m748_word_routed_ensemble_suite_v9_guarded.json", "m748_scratch", False),
    ("m749", ROOT / "results/computer_use/m749_word_routed_ensemble_suite_v10_guarded.json", "m749_scratch", True),
    ("m750", ROOT / "results/computer_use/m750_minimal6_routed_suite_v11_guarded.json", "m750_scratch", False),
    ("m751", ROOT / "results/computer_use/m751_minimal6_routed_suite_v12_guarded.json", "m751_scratch", False),
    ("m752", ROOT / "results/computer_use/m752_minimal6_routed_suite_v13_guarded.json", "m752_scratch", True),
]

TARGET = "打印"
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
GW, GH = W0 // CELL, H0 // CELL  # 640 x 360
POSITIONS = [(x, y) for y in range(0, H0 - CH + 1, 96) for x in range(0, W0 - CW + 1, 128)]
GXS = (np.arange(GW) + 0.5) * CELL
GYS = (np.arange(GH) + 0.5) * CELL
TOPKS = (1, 3, 5, 10, 20, 50)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _heat_of_one(m, img_t, wi, dev, bs=64):
    heat = np.full((GH, GW), -1e9, dtype=np.float32)
    with torch.no_grad():
        for i in range(0, len(POSITIONS), bs):
            chunk = POSITIONS[i:i + bs]
            xb = M687.norm(torch.stack([img_t[:, y:y + CH, x:x + CW] for x, y in chunk])).to(dev)
            logits = m(xb)[:, wi].cpu().numpy()
            for b, (x, y) in enumerate(chunk):
                gx, gy = x // CELL, y // CELL
                sl = np.s_[gy:gy + 72, gx:gx + 128]
                np.maximum(heat[sl], logits[b], out=heat[sl])
    return heat


def _xy(r, c):
    return [round(float((c + 0.5) * CELL), 1), round(float((r + 0.5) * CELL), 1)]


def _metrics(heat, client_mask, gt_mask):
    hm = np.where(client_mask, heat, -1e9)
    # raw full-screen top1
    ri = int(np.argmax(heat))
    rr, rc = divmod(ri, GW)
    raw_top1 = {"xy": _xy(rr, rc), "logit": round(float(heat[rr, rc]), 4)}
    # masked top1 (same rule as M749)
    mi = int(np.argmax(hm))
    mr, mc = divmod(mi, GW)
    masked_top1 = {"xy": _xy(mr, mc), "logit": round(float(hm[mr, mc]), 4),
                   "in_gt": bool(gt_mask[mr, mc])}
    # best GT cell in raw/masked grid (GT cells are in client rect by design)
    gsub = np.where(gt_mask, hm, -1e9)
    gi = int(np.argmax(gsub))
    gr, gc = divmod(gi, GW)
    gt_best = {"xy": _xy(gr, gc), "logit": round(float(hm[gr, gc]), 4)}
    gt_rank_masked = 1 + int(np.sum(hm > hm[gr, gc]))
    gt_rank_raw = 1 + int(np.sum(heat > heat[gr, gc]))
    gt_margin = float(hm[gr, gc] - hm[mr, mc])
    # top-k GT hits on masked heatmap
    order = np.argsort(hm.ravel())[::-1][:max(TOPKS)]
    flat_gt = gt_mask.ravel()
    topk_hit = {}
    first_hit = None
    for k in TOPKS:
        hit = bool(np.any(flat_gt[order[:k]]))
        topk_hit[str(k)] = hit
        if hit and first_hit is None:
            first_hit = k
    top5 = []
    for idx in order[:5]:
        r, c = divmod(int(idx), GW)
        top5.append({"xy": _xy(r, c), "logit": round(float(hm[r, c]), 4),
                     "in_gt": bool(gt_mask[r, c])})
    return {
        "raw_top1": raw_top1,
        "masked_top1": masked_top1,
        "gt_best": gt_best,
        "gt_rank_masked": int(gt_rank_masked),
        "gt_rank_raw": int(gt_rank_raw),
        "gt_margin_to_masked_top1": round(gt_margin, 4),
        "topk_hit_gt": topk_hit,
        "topk_first_hit": first_hit,
        "top5_masked": top5,
    }


def _agg(metrics_list):
    ranks = [m["gt_rank_masked"] for m in metrics_list]
    margins = [m["gt_margin_to_masked_top1"] for m in metrics_list]
    gt_logits = [m["gt_best"]["logit"] for m in metrics_list]
    top_logits = [m["masked_top1"]["logit"] for m in metrics_list]
    out = {
        "n": len(metrics_list),
        "masked_top1_hits_gt": sum(1 for m in metrics_list if m["masked_top1"]["in_gt"]),
        "topk_hits_gt": {str(k): sum(1 for m in metrics_list if m["topk_hit_gt"][str(k)]) for k in TOPKS},
        "gt_rank_masked": {"min": min(ranks), "median": statistics.median(ranks), "max": max(ranks),
                           "mean": round(statistics.mean(ranks), 2)},
        "gt_margin": {"min": round(min(margins), 4), "median": round(statistics.median(margins), 4),
                      "max": round(max(margins), 4), "mean": round(statistics.mean(margins), 4)},
        "gt_best_logit": {"min": round(min(gt_logits), 4), "median": round(statistics.median(gt_logits), 4),
                          "max": round(max(gt_logits), 4)},
        "masked_top1_logit": {"min": round(min(top_logits), 4), "median": round(statistics.median(top_logits), 4),
                              "max": round(max(top_logits), 4)},
        "masked_top1_xy_counts": {},
    }
    for m in metrics_list:
        key = str(tuple(m["masked_top1"]["xy"]))
        out["masked_top1_xy_counts"][key] = out["masked_top1_xy_counts"].get(key, 0) + 1
    return out


def main():
    t0 = time.time()
    torch.set_grad_enabled(False)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[m754] device={dev} ckpts={len(CKPTS)} positions={len(POSITIONS)}", flush=True)

    # load vocab + checkpoints
    ck0 = torch.load(str(CKPTS[0][1]), map_location="cpu", weights_only=False)
    vocab = list(ck0["vocab"])
    assert TARGET in vocab, f"target {TARGET!r} not in vocab"
    wi = vocab.index(TARGET)
    models = []
    for name, cp in CKPTS:
        ck = torch.load(str(cp), map_location="cpu", weights_only=False)
        assert list(ck["vocab"]) == vocab, f"vocab mismatch {cp}"
        mi = M687.GuiGroundV5(len(vocab)).to(dev)
        mi.load_state_dict(ck["state_dict"])
        mi.eval()
        models.append((name, mi))
    print(f"[m754] loaded {len(models)} models vocab={len(vocab)} target_idx={wi}", flush=True)

    # collect image records from all saved suite JSONs
    records = []
    for suite, jp, scratch_name, is_primary in SUITES:
        d = json.loads(jp.read_text(encoding="utf-8"))
        rows = d["results"]["sumatrapdf:打印"]
        for r in rows:
            bp = ROOT / r["screenshot_base"]
            if not bp.exists():
                bp = ROOT / "artifacts/computer_use/m5v/noncanvas_m672" / scratch_name / f"{suite}_sumatrapdf_打印_r{r['trial']}_base.png"
            rec = {
                "image_id": f"{suite}_t{r['trial']}",
                "suite": suite,
                "trial": r["trial"],
                "primary": bool(is_primary),
                "path": str(bp.relative_to(ROOT)).replace("\\", "/"),
                "exists": bp.exists(),
                "json_pred_xy": r.get("pred_xy"),
                "json_pred_in_gt": r.get("pred_in_gt_rect"),
                "json_pd_after": r.get("pd_after"),
                "json_pd_restore": r.get("pd_restore"),
                "json_restored": r.get("restored"),
                "client_rect": r.get("client_rect") or [2, -6, 2558, 1389],
                "gt_rect": r.get("uia_gt_rect") or [30, 26, 28, 26],
                "_bp": bp,
            }
            records.append(rec)
    print(f"[m754] images total={len(records)} primary={sum(r['primary'] for r in records)}", flush=True)

    # similarity reference = m749_t1 if available
    ref_id = "m749_t1"
    ref_arr = None
    model_names = [n for n, _ in models]
    subset_indices = []
    for k in range(1, len(model_names) + 1):
        for comb in itertools.combinations(range(len(model_names)), k):
            subset_indices.append(comb)
    subset_stats = {
        comb: {
            "models": [model_names[i] for i in comb],
            "n_models": len(comb),
            "primary_hits": 0,
            "all_hits": 0,
            "primary_ranks": [],
            "primary_margins": [],
            "primary_gt_logits": [],
            "all_ranks": [],
            "all_margins": [],
        }
        for comb in subset_indices
    }
    per_image = {}
    all_model_metrics = {name: [] for name in model_names}
    ens_names = ["2model_m687_m698", "6model_all", "max6", "median6"]
    all_ens_metrics = {name: [] for name in ens_names}
    primary_model_metrics = {name: [] for name in model_names}
    primary_ens_metrics = {name: [] for name in ens_names}
    similarity = {}
    missing = []

    for idx_img, rec in enumerate(records):
        if not rec["exists"]:
            missing.append(rec["image_id"])
            continue
        img = Image.open(rec["_bp"]).convert("RGB")
        arr = np.asarray(img, dtype=np.float32)
        if ref_arr is None and rec["image_id"] == ref_id:
            ref_arr = arr
        # compute heats per model
        img_t = torch.from_numpy(np.asarray(img).copy()).permute(2, 0, 1).contiguous()
        gt_rect = rec["gt_rect"]
        client_rect = rec["client_rect"]
        gx, gy, gw, gh = gt_rect
        gt_mask = ((GXS[None, :] >= gx) & (GXS[None, :] <= gx + gw) &
                   (GYS[:, None] >= gy) & (GYS[:, None] <= gy + gh))
        x0, y0, x1, y1 = client_rect
        client_mask = ((GXS[None, :] >= x0) & (GXS[None, :] <= x1) &
                       (GYS[:, None] >= y0) & (GYS[:, None] <= y1))
        heats = {}
        for name, m in models:
            heats[name] = _heat_of_one(m, img_t, wi, dev, bs=64)
        # individual model metrics
        rec_models = {}
        for name in model_names:
            mm = _metrics(heats[name], client_mask, gt_mask)
            rec_models[name] = mm
            all_model_metrics[name].append(mm)
            if rec["primary"]:
                primary_model_metrics[name].append(mm)
        # fixed ensembles
        ens_heats = {
            "2model_m687_m698": (heats["m687_crop_v5"] + heats["m698_crop_v10"]) / 2.0,
            "6model_all": sum(heats[name] for name in model_names) / float(len(model_names)),
            "max6": np.max(np.stack([heats[name] for name in model_names], axis=0), axis=0),
            "median6": np.median(np.stack([heats[name] for name in model_names], axis=0), axis=0),
        }
        rec_ens = {}
        for en in ens_names:
            mm = _metrics(ens_heats[en], client_mask, gt_mask)
            rec_ens[en] = mm
            all_ens_metrics[en].append(mm)
            if rec["primary"]:
                primary_ens_metrics[en].append(mm)
        # subset scan on all images (uniform mean of model heatmaps)
        for comb in subset_indices:
            if len(comb) == 6:
                mh = ens_heats["6model_all"]
            elif len(comb) == 2 and comb == (0, 4):
                mh = ens_heats["2model_m687_m698"]
            else:
                mh = sum(heats[model_names[i]] for i in comb) / float(len(comb))
            mm = _metrics(mh, client_mask, gt_mask)
            st = subset_stats[comb]
            hit = bool(mm["masked_top1"]["in_gt"])
            if rec["primary"]:
                st["primary_hits"] += int(hit)
                st["primary_ranks"].append(mm["gt_rank_masked"])
                st["primary_margins"].append(mm["gt_margin_to_masked_top1"])
                st["primary_gt_logits"].append(mm["gt_best"]["logit"])
            if hit:
                st["all_hits"] += 1
            st["all_ranks"].append(mm["gt_rank_masked"])
            st["all_margins"].append(mm["gt_margin_to_masked_top1"])
            if len(comb) == 6:
                print(f"[m754] {rec['image_id']} 6model_all masked_top1={mm['masked_top1']['xy']} "
                      f"gt_best={mm['gt_best']['xy']} rank={mm['gt_rank_masked']} "
                      f"margin={mm['gt_margin_to_masked_top1']}", flush=True)
        # similarity vs reference if available (compute after ref_arr known; store arr later)
        rec_out = {
            "suite": rec["suite"], "trial": rec["trial"], "primary": rec["primary"],
            "path": rec["path"], "size": [img.width, img.height], "sha256": _sha256(rec["_bp"]),
            "json_pred_xy": rec["json_pred_xy"], "json_pred_in_gt": rec["json_pred_in_gt"],
            "json_pd_after": rec["json_pd_after"], "json_pd_restore": rec["json_pd_restore"],
            "json_restored": rec["json_restored"],
            "gt_rect": gt_rect, "client_rect": client_rect,
            "gt_cells": int(gt_mask.sum()), "client_cells": int(client_mask.sum()),
            "models": rec_models, "ensembles": rec_ens,
        }
        per_image[rec["image_id"]] = rec_out
        if idx_img % 3 == 0:
            print(f"[m754] processed {rec['image_id']} ({idx_img + 1}/{len(records)})", flush=True)

    # similarity vs m749_t1 computed from all arrays (re-open, cheap)
    if ref_id in per_image:
        ref_path = ROOT / per_image[ref_id]["path"]
        ref_arr = np.asarray(Image.open(ref_path).convert("RGB"), dtype=np.float32)
        for iid, info in per_image.items():
            a = np.asarray(Image.open(ROOT / info["path"]).convert("RGB"), dtype=np.float32)
            diff = np.abs(a - ref_arr)
            similarity[iid] = {
                "size_equal": a.shape == ref_arr.shape,
                "mean_abs_0_255": round(float(diff.mean()), 4),
                "mean_abs_norm": round(float(diff.mean() / 255.0), 6),
                "max_abs_0_255": round(float(diff.max()), 2),
            }

    # aggregate per checkpoint / ensemble
    def _agg_section(model_m, ens_m):
        return {
            "n_images": len(next(iter(model_m.values()))) if model_m else 0,
            "per_checkpoint": {name: _agg(v) for name, v in model_m.items() if v},
            "ensembles": {name: _agg(v) for name, v in ens_m.items() if v},
        }

    agg_primary = _agg_section(primary_model_metrics, primary_ens_metrics)
    agg_all = _agg_section(all_model_metrics, all_ens_metrics)

    # subset aggregate summary
    subset_summary = []
    for comb, st in subset_stats.items():
        pr = st["primary_ranks"]
        pm = st["primary_margins"]
        pg = st["primary_gt_logits"]
        subset_summary.append({
            "label": "+".join(st["models"]),
            "models": st["models"],
            "n_models": st["n_models"],
            "primary_top1_hits_gt": st["primary_hits"],
            "all_top1_hits_gt": st["all_hits"],
            "primary_gt_rank_min": min(pr) if pr else None,
            "primary_gt_rank_median": round(float(statistics.median(pr)), 2) if pr else None,
            "primary_gt_margin_mean": round(float(statistics.mean(pm)), 4) if pm else None,
            "primary_gt_margin_median": round(float(statistics.median(pm)), 4) if pm else None,
            "primary_gt_best_logit_max": round(float(max(pg)), 4) if pg else None,
            "all_gt_rank_min": min(st["all_ranks"]) if st["all_ranks"] else None,
            "all_gt_margin_median": round(float(statistics.median(st["all_margins"])), 4) if st["all_margins"] else None,
        })
    subset_summary_sorted = sorted(
        subset_summary,
        key=lambda x: (-x["primary_top1_hits_gt"], -x["all_top1_hits_gt"],
                       x["primary_gt_rank_median"] if x["primary_gt_rank_median"] is not None else 10 ** 9,
                       -(x["primary_gt_margin_mean"] if x["primary_gt_margin_mean"] is not None else -1e9)),
    )
    max_primary_top1_hits = max((s["primary_top1_hits_gt"] for s in subset_summary), default=0)
    max_all_top1_hits = max((s["all_top1_hits_gt"] for s in subset_summary), default=0)
    subsets_with_primary_hit = [s for s in subset_summary if s["primary_top1_hits_gt"] > 0]
    subsets_with_any_all_hit = [s for s in subset_summary if s["all_top1_hits_gt"] > 0]
    # best median rank/margin across all units (single models + fixed ensembles + subsets)
    units = []
    for name, a in agg_primary["per_checkpoint"].items():
        units.append({"unit": "checkpoint:" + name, "median_rank": a["gt_rank_masked"]["median"],
                      "median_margin": a["gt_margin"]["median"], "top1_hits": a["masked_top1_hits_gt"]})
    for name, a in agg_primary["ensembles"].items():
        units.append({"unit": "ensemble:" + name, "median_rank": a["gt_rank_masked"]["median"],
                      "median_margin": a["gt_margin"]["median"], "top1_hits": a["masked_top1_hits_gt"]})
    for s in subset_summary:
        units.append({"unit": "subset:" + s["label"], "median_rank": s["primary_gt_rank_median"],
                      "median_margin": s["primary_gt_margin_median"],
                      "top1_hits": s["primary_top1_hits_gt"]})
    best_median_rank_unit = min(units, key=lambda u: (u["median_rank"] if u["median_rank"] is not None else 1e9,
                                                       -(u["median_margin"] if u["median_margin"] is not None else -1e9)))
    best_median_margin_unit = max(units, key=lambda u: (u["median_margin"] if u["median_margin"] is not None else -1e9,
                                                         -(u["median_rank"] if u["median_rank"] is not None else 1e9)))
    max_unit_top1_hits = max((u["top1_hits"] for u in units), default=0)

    # decision per prereg
    go_condition_a = bool(max_unit_top1_hits >= 5)
    go_condition_b = bool(best_median_rank_unit["median_rank"] is not None and
                          best_median_rank_unit["median_rank"] <= 3 and
                          best_median_rank_unit["median_margin"] is not None and
                          best_median_rank_unit["median_margin"] >= -0.5)
    frozen_gt_signal = bool(go_condition_a or go_condition_b)
    # NO-GO definition: all single/subset primary hits <=1 and best median rank >20 or best margin < -2.0
    no_go = bool((not frozen_gt_signal) and max_unit_top1_hits <= 1 and
                 ((best_median_rank_unit["median_rank"] is not None and best_median_rank_unit["median_rank"] > 20) or
                  (best_median_margin_unit["median_margin"] is not None and best_median_margin_unit["median_margin"] < -2.0)))
    if frozen_gt_signal:
        decision_label = "GO_frozen_signal_requires_offline_guard_or_route_preg_not_live"
        rec = ("Frozen checkpoints show a credible GT signal under prereg criteria (max primary top1 hits >=5 "
               "or best median rank <=3 with median margin >= -0.5). Propose an offline guard/calibration/route "
               "prereg before any live trial; do not change primary result now.")
    elif no_go:
        decision_label = "NO_GO_frozen_only_recovery_blocker"
        rec = ("No frozen checkpoint or fixed uniform subset recovers SumatraPDF 打印 under prereg thresholds; "
               "record frozen-only recovery blocker. Do NOT repeat frozen SumatraPDF 打印 live trials. Next route "
               "must be a separate prereg (M755): targeted SumatraPDF 打印 data collection (new toolbar screens; "
               "explicitly not held-out) + train a new small GuiGroundV5 checkpoint (197,360 params, <=10^8, 0 live), "
               "or a general semantic feedback/verifier route; compare against M749 primary without altering M749.")
    else:
        decision_label = "PARTIAL_weak_or_inconclusive_frozen_signal"
        rec = ("Diagnosis complete but thresholds neither GO nor NO-GO; inspect per-checkpoint/subset details and "
               "write explicit next-route prereg before any live/collection/training; do not repeat frozen trials blindly.")
    print(f"[m754] decision={decision_label} max_unit_top1_hits={max_unit_top1_hits} "
          f"best_median_rank={best_median_rank_unit} best_median_margin={best_median_margin_unit}", flush=True)

    res = {
        "status": "ok",
        "verdict": "754-ok",
        "meta": {
            "note": "M754 offline blocking-instrument diagnosis of SumatraPDF 打印 OOD boundary (0 train/0 collect/0 live/desktop-free): existing saved base screenshots + 6 frozen checkpoints only; replicates M749/M736 full-screen sliding raw_max stride 128x96 cell 4px 512x288 crops + client mask",
            "target": TARGET, "target_index": wi, "vocab_size": len(vocab),
            "models": [{"name": n, "path": str(p.relative_to(ROOT)).replace("\\", "/")} for n, p in CKPTS],
            "params_per_model": 197360, "union_params": 6 * 197360,
            "positions": len(POSITIONS), "grid": [GH, GW], "cell_px": CELL,
            "topks": list(TOPKS),
            "primary_images": [iid for iid, v in per_image.items() if v["primary"]],
            "all_images": list(per_image.keys()),
            "all_suites": [s for s, _, _, _ in SUITES],
            "missing_images": missing,
            "seconds": round(time.time() - t0, 1),
            "state_version_before": 1011,
            "no_training": True, "no_collection": True, "no_live": True, "desktop_untouched": True,
        },
        "image_similarity_vs_m749_t1": similarity,
        "per_image": per_image,
        "aggregate": {
            "primary_M749_M752": agg_primary,
            "all_M740_M752": agg_all,
            "subset_scan_63_uniform": {
                "n_subsets": len(subset_summary),
                "max_primary_top1_hits_gt": max_primary_top1_hits,
                "max_all_top1_hits_gt": max_all_top1_hits,
                "n_subsets_with_any_primary_top1_hit": len(subsets_with_primary_hit),
                "n_subsets_with_any_all_top1_hit": len(subsets_with_any_all_hit),
                "subsets_with_any_primary_top1_hit": subsets_with_primary_hit,
                "top_by_primary_then_all": subset_summary_sorted[:12],
                "best_primary_gt_rank_min_subset": min(
                    (s for s in subset_summary if s["primary_gt_rank_min"] is not None),
                    key=lambda s: s["primary_gt_rank_min"]) if subset_summary else None,
                "best_primary_median_rank_subset": min(
                    (s for s in subset_summary if s["primary_gt_rank_median"] is not None),
                    key=lambda s: s["primary_gt_rank_median"]) if subset_summary else None,
                "best_primary_mean_margin_subset": max(
                    (s for s in subset_summary if s["primary_gt_margin_mean"] is not None),
                    key=lambda s: s["primary_gt_margin_mean"]) if subset_summary else None,
            },
        },
        "decision": {
            "prereg_criteria": {
                "GO": "max primary top1 hits >=5 (single checkpoint or fixed uniform subset) OR best median GT rank <=3 and median margin >= -0.5",
                "NO_GO": "no GO AND max primary top1 hits <=1 AND (best median rank >20 OR best median margin < -2.0)",
            },
            "frozen_gt_signal": frozen_gt_signal,
            "go_condition_a_max_top1_hits_ge5": go_condition_a,
            "go_condition_b_median_rank_le3_margin_ge_minus0p5": go_condition_b,
            "no_go_frozen_only_blocker": no_go,
            "max_unit_primary_top1_hits_gt": max_unit_top1_hits,
            "best_median_rank_unit": best_median_rank_unit,
            "best_median_margin_unit": best_median_margin_unit,
            "decision": decision_label,
            "recommended_next": rec,
            "primary_2model_expected_vs_observed": {
                iid: {
                    "json_pred_xy": v["json_pred_xy"],
                    "offline_2model_top1_xy": v["ensembles"]["2model_m687_m698"]["masked_top1"]["xy"],
                    "match": v["json_pred_xy"] == v["ensembles"]["2model_m687_m698"]["masked_top1"]["xy"],
                }
                for iid, v in per_image.items() if v["primary"]
            },
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[m754] wrote {OUT} seconds={res['meta']['seconds']}", flush=True)
    print(f"[m754] primary 6model_all={json.dumps(agg_primary['ensembles']['6model_all'], ensure_ascii=False)}", flush=True)
    print(f"[m754] primary 2model={json.dumps(agg_primary['ensembles']['2model_m687_m698'], ensure_ascii=False)}", flush=True)


if __name__ == "__main__":
    main()
