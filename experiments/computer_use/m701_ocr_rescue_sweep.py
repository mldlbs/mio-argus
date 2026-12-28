"""M701: OCR recall rescue sweep 2 (RapidOCR): native_low / tile2_low / tile3_native /
tile3_low on same 14 screens as M699/M700. Blocking-instrument: 0 training, 0 collection.
Prereg: results/paper/M701_PREREG.md.
"""
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m699_rapidocr_fullscreen_eval as M699  # noqa: E402

OUT = ROOT / "results/computer_use/m701_ocr_rescue_sweep.json"
CKPT_OLD = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
OLD_HOLDOUT_APPS = {"sumatrapdf", "explorer", "obsidian", "freecad"}
VARIANTS = ["native_low", "tile2_low", "tile3_native", "tile3_low"]
LOW_KW = {"box_thresh": 0.3, "text_score": 0.3, "unclip_ratio": 1.8}
DEF_KW = {"box_thresh": 0.5, "text_score": 0.5, "unclip_ratio": 1.6}


def run_variant(ocr, arr, variant):
    H, W = arr.shape[:2]
    t0 = time.time()
    boxes = []

    def call(img, **kw):
        out, _ = ocr(img, **kw)
        return M699.parse_ocr_result(out)

    if variant == "native_low":
        try:
            ocr.text_det.postprocess_op.thresh = 0.2
        except Exception:
            pass
        boxes = call(arr, **LOW_KW)
    elif variant == "tile2_low":
        try:
            ocr.text_det.postprocess_op.thresh = 0.2
        except Exception:
            pass
        tw, th = W // 2, H // 2
        for ty in (0, th):
            for tx in (0, tw):
                tb = call(arr[ty:ty + th, tx:tx + tw], **LOW_KW)
                for b in tb:
                    x, y, w, h = b["rect"]
                    b["rect"] = [round(x + tx, 1), round(y + ty, 1), round(w, 1), round(h, 1)]
                    cx, cy = b["center"]
                    b["center"] = [round(cx + tx, 1), round(cy + ty, 1)]
                boxes.extend(tb)
    elif variant in ("tile3_native", "tile3_low"):
        try:
            ocr.text_det.postprocess_op.thresh = 0.3 if variant == "tile3_native" else 0.2
        except Exception:
            pass
        kw = DEF_KW if variant == "tile3_native" else LOW_KW
        xs = [0, W // 3, 2 * W // 3, W]
        ys = [0, H // 3, 2 * H // 3, H]
        for iy in range(3):
            for ix in range(3):
                tx, ty = xs[ix], ys[iy]
                tw, th = xs[ix + 1] - xs[ix], ys[iy + 1] - ys[iy]
                tb = call(arr[ty:ty + th, tx:tx + tw], **kw)
                for b in tb:
                    x, y, w, h = b["rect"]
                    b["rect"] = [round(x + tx, 1), round(y + ty, 1), round(w, 1), round(h, 1)]
                    cx, cy = b["center"]
                    b["center"] = [round(cx + tx, 1), round(cy + ty, 1)]
                boxes.extend(tb)
    else:
        raise ValueError(variant)
    return boxes, round(time.time() - t0, 2)


def eval_rows(boxes, anns):
    rows = []
    for a in anns:
        lab = a["label"]
        rx, ry, rw, rh = a["rect"]
        strict, loose = M699.match_boxes(boxes, lab)
        rec = {"label": lab, "is_dup": a["is_dup"], "is_first": a["is_first"],
               "chance_area": round((rw * rh) / (M699.W0 * M699.H0), 7)}
        for mode, cands in (("strict", strict), ("loose", loose)):
            top = M699.pick_top1(cands)
            top_hit = False
            if top is not None:
                px, py = top["center"]
                top_hit = bool(rx <= px <= rx + rw and ry <= py <= ry + rh)
            any_hit = any(rx <= b["center"][0] <= rx + rw and ry <= b["center"][1] <= ry + rh for b in cands)
            rec[mode] = {"covered": bool(cands), "top_hit": top_hit, "oracle_hit": any_hit}
        rows.append(rec)
    return rows


def summ(rows, mode):
    n = len(rows)
    if n == 0:
        return {"n": 0}
    cov = [r for r in rows if r[mode]["covered"]]
    hits = sum(1 for r in rows if r[mode]["top_hit"])
    orc = sum(1 for r in rows if r[mode]["oracle_hit"])
    return {"n": n, "covered_n": len(cov), "coverage_rate": round(len(cov) / n, 4),
            "top1_hit_n": hits, "top1_hit_rate": round(hits / n, 4),
            "conditional_top1_hit_rate": round(hits / max(1, len(cov)), 4),
            "oracle_hit_n": orc, "oracle_hit_rate": round(orc / n, 4),
            "oracle_conditional_hit_rate": round(orc / max(1, len(cov)), 4),
            "chance_area_mean": round(float(np.mean([r["chance_area"] for r in rows])), 7),
            "hit_labels": dict(Counter(r["label"] for r in rows if r[mode]["top_hit"]).most_common(15))}


def main():
    t_all = time.time()
    from rapidocr_onnxruntime import RapidOCR
    ocr = RapidOCR()
    print("[rapidocr] loaded", flush=True)
    import torch
    ck = torch.load(str(CKPT_OLD), map_location="cpu", weights_only=False)
    vset = set(ck["vocab"])
    legacy_screens = M687.load_all_screens()
    legacy_screens = [{"app": sc["app"], "state": sc["state"], "screenshot": sc["screenshot"],
                       "annotations": sc["annotations"], "set": sc["set"]} for sc in legacy_screens]
    hold_screens = [s for s in legacy_screens if s["app"] in OLD_HOLDOUT_APPS and
                    any(M699.norm_label(a["text"]) in vset for a in s["annotations"])]
    train_idx = [i for i, sc in enumerate(legacy_screens) if sc["app"] not in OLD_HOLDOUT_APPS]
    by_key = {}
    for i in train_idx:
        key = (legacy_screens[i]["app"], legacy_screens[i]["set"])
        if key not in by_key:
            by_key[key] = i
    train_pick = [legacy_screens[by_key[k]] for k in sorted(by_key.keys())[:8]]

    def build_anns(screens):
        out = {}
        for sc in screens:
            anns_raw = [a for a in sc["annotations"] if M699.norm_label(a["text"]) in vset]
            lc = Counter(M699.norm_label(a["text"]) for a in anns_raw)
            seen = set()
            alist = []
            for a in anns_raw:
                lab = M699.norm_label(a["text"])
                is_first = lab not in seen
                seen.add(lab)
                alist.append({"label": lab, "rect": a["rect"], "is_dup": lc[lab] > 1, "is_first": is_first})
            out[sc["screenshot"]] = alist
        return out

    hold_map = build_anns(hold_screens)
    train_map = build_anns(train_pick)
    cache_arr = {}

    def get_arr(sc):
        k = sc["screenshot"]
        if k not in cache_arr:
            cache_arr[k] = np.asarray(Image.open(ROOT / k).convert("RGB"))
        return cache_arr[k]

    sweep = {}
    for variant in VARIANTS:
        t0 = time.time()
        hold_rows, hold_meta, train_rows, train_meta = [], [], [], []
        for sc in hold_screens:
            boxes, sec = run_variant(ocr, get_arr(sc), variant)
            rows = eval_rows(boxes, hold_map[sc["screenshot"]])
            hold_rows.extend(rows)
            hold_meta.append({"app": sc["app"], "state": sc["state"], "n_boxes": len(boxes),
                              "ocr_seconds": sec, "texts_sample": [b["text"] for b in boxes[:10]]})
        for sc in train_pick:
            boxes, sec = run_variant(ocr, get_arr(sc), variant)
            rows = eval_rows(boxes, train_map[sc["screenshot"]])
            train_rows.extend(rows)
            train_meta.append({"app": sc["app"], "state": sc["state"], "n_boxes": len(boxes),
                               "ocr_seconds": sec, "texts_sample": [b["text"] for b in boxes[:10]]})
        hub = [r for r in hold_rows if not r["is_dup"]]
        hdf = [r for r in hold_rows if r["is_first"]]
        td = [r for r in train_rows if not r["is_dup"]]
        tdf = [r for r in train_rows if r["is_first"]]
        res_v = {
            "seconds_total": round(time.time() - t0, 1),
            "holdout": {m: {"overall": summ(hold_rows, m), "unique_subset": summ(hub, m),
                            "dedup_first": summ(hdf, m)} for m in ("strict", "loose")},
            "train": {m: {"overall": summ(train_rows, m), "unique_subset": summ(td, m),
                          "dedup_first": summ(tdf, m)} for m in ("strict", "loose")},
            "ocr_seconds_per_screen_avg": round(float(np.mean([m["ocr_seconds"] for m in hold_meta + train_meta])), 2),
            "ocr_boxes_per_screen_avg": round(float(np.mean([m["n_boxes"] for m in hold_meta + train_meta])), 1),
            "holdout_screens": hold_meta, "train_screens": train_meta,
        }
        sweep[variant] = res_v
        print(f"[{variant}] {res_v['ocr_seconds_per_screen_avg']}s/screen {res_v['ocr_boxes_per_screen_avg']}boxes "
              f"holdout top1={res_v['holdout']['loose']['overall']['top1_hit_rate']} "
              f"cov={res_v['holdout']['loose']['overall']['coverage_rate']} "
              f"unique top1={res_v['holdout']['loose']['unique_subset'].get('top1_hit_rate')} | "
              f"train strict cov={res_v['train']['strict']['overall']['coverage_rate']} "
              f"top1={res_v['train']['strict']['overall']['top1_hit_rate']} "
              f"cond={res_v['train']['strict']['overall']['conditional_top1_hit_rate']} | "
              f"train loose cov={res_v['train']['loose']['overall']['coverage_rate']} "
              f"top1={res_v['train']['loose']['overall']['top1_hit_rate']} "
              f"cond={res_v['train']['loose']['overall']['conditional_top1_hit_rate']} "
              f"oracle={res_v['train']['loose']['overall']['oracle_hit_rate']}", flush=True)
    res = {"status": "ok",
           "meta": {"note": "M701 OCR recall rescue sweep 2 (RapidOCR offline, blocking-instrument 0 train/0 "
                            "collect): native_low/tile2_low/tile3_native/tile3_low on same 14 screens as M699/M700; "
                            "low kwargs box_thresh=0.3 text_score=0.3 unclip_ratio=1.8 (+det postprocess thresh 0.2); "
                            "compare M700 best tile2_native train loose coverage 30.2% top1 6.55%; target strict "
                            "coverage >=60% & conditional >=70%",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 947},
           "ocr_sweep": sweep,
           "verdict": "701-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 701-ok elapsed {res['meta']['seconds']}s out={OUT}", flush=True)


if __name__ == "__main__":
    main()
