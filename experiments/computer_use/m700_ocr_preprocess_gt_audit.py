"""M700: OCR preprocessing recall sweep (native/1.5x/2x/2x2 tiles via RapidOCR) +
GT duplicate annotation audit (M679-M696) + frozen M687 crop model dedup re-eval.
Blocking-instrument: 0 training, 0 collection, offline.
Prereg: results/paper/M700_PREREG.md.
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

OUT = ROOT / "results/computer_use/m700_ocr_preprocess_gt_audit.json"
CKPT_OLD = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
DATASETS = [ROOT / "results/computer_use/m679_real_dataset.json",
            ROOT / "results/computer_use/m683_real_dataset.json",
            ROOT / "results/computer_use/m685_real_dataset.json",
            ROOT / "results/computer_use/m686_real_dataset.json",
            ROOT / "results/computer_use/m696_real_dataset.json"]
HOLDOUT_APPS = {"sumatrapdf", "explorer", "obsidian", "freecad"}
OLD_HOLDOUT_APPS = {"sumatrapdf", "explorer", "obsidian", "freecad"}
VARIANTS = ["native", "up15", "up2", "tile2_native", "tile2_up15"]


def run_ocr_variant(ocr, arr, variant):
    H, W = arr.shape[:2]
    t0 = time.time()
    if variant == "native":
        out, _ = ocr(arr)
        boxes = M699.parse_ocr_result(out)
    elif variant in ("up15", "up2"):
        s = 1.5 if variant == "up15" else 2.0
        im = Image.fromarray(arr).resize((int(round(W * s)), int(round(H * s))), Image.LANCZOS)
        out, _ = ocr(np.asarray(im))
        boxes = M699.parse_ocr_result(out)
        for b in boxes:
            x, y, w, h = b["rect"]
            b["rect"] = [round(x / s, 1), round(y / s, 1), round(w / s, 1), round(h / s, 1)]
            cx, cy = b["center"]
            b["center"] = [round(cx / s, 1), round(cy / s, 1)]
    elif variant in ("tile2_native", "tile2_up15"):
        s = 1.0 if variant == "tile2_native" else 1.5
        boxes = []
        tw, th = W // 2, H // 2
        for ty in (0, th):
            for tx in (0, tw):
                tile = arr[ty:ty + th, tx:tx + tw]
                if s != 1.0:
                    im = Image.fromarray(tile).resize((int(round(tw * s)), int(round(th * s))), Image.LANCZOS)
                    tile_in = np.asarray(im)
                else:
                    tile_in = tile
                out, _ = ocr(tile_in)
                tb = M699.parse_ocr_result(out)
                for b in tb:
                    x, y, w, h = b["rect"]
                    x, y, w, h = x / s, y / s, w / s, h / s
                    b["rect"] = [round(x + tx, 1), round(y + ty, 1), round(w, 1), round(h, 1)]
                    cx, cy = b["center"]
                    b["center"] = [round(cx / s + tx, 1), round(cy / s + ty, 1)]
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
        rec = {"app": a["app"], "state": a["state"], "label": lab, "rect": a["rect"],
               "is_dup": a["is_dup"], "is_first": a["is_first"],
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
            "chance_area_mean": round(float(np.mean([r["chance_area"] for r in rows])), 7)}


def subset_rows(rows, key):
    return [r for r in rows if r[key]]


def main():
    t_all = time.time()
    from rapidocr_onnxruntime import RapidOCR
    t_load = time.time()
    ocr = RapidOCR()
    load_sec = round(time.time() - t_load, 2)
    print(f"[rapidocr] loaded {load_sec}s", flush=True)

    ck = __import__("torch").load(str(CKPT_OLD), map_location="cpu", weights_only=False)
    vocab = list(ck["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    vset = set(vocab)

    # ---- Part A: GT duplicate audit across datasets ----
    audit = {"datasets": {}, "worst_screens": [], "legacy_holdout": {}}
    all_screens = []
    for path in DATASETS:
        d = json.load(open(path, encoding="utf-8"))
        tag = path.stem.split("_")[0]
        n_sc = len(d["screens"])
        n_ann = 0
        n_exact_dup = 0
        dup_anns = 0
        uniq_anns = 0
        per_app = Counter()
        by_state = Counter()
        for sc in d["screens"]:
            anns = sc["annotations"]
            labs = [M699.norm_label(a["text"]) for a in anns]
            lc = Counter(labs)
            n_ann += len(anns)
            dups = sum(1 for l in labs if lc[l] > 1)
            dup_anns += dups
            uniq_anns += len(anns) - dups
            per_app[sc["app"]] += len(anns)
            by_state[(sc["app"], sc["state"])] += len(anns)
            keys = Counter((M699.norm_label(a["text"]), tuple(a["rect"]), a.get("role")) for a in anns)
            ne = sum(c - 1 for c in keys.values() if c > 1)
            n_exact_dup += ne
            if dups > 0:
                top_l = [(l, c) for l, c in lc.most_common(8) if c > 1]
                audit["worst_screens"].append({
                    "dataset": tag, "app": sc["app"], "state": sc["state"], "n_anns": len(anns),
                    "n_dup_anns": dups, "dup_frac": round(dups / max(1, len(anns)), 4),
                    "top_dup_labels": top_l,
                    "max_repeat": max(lc.values()) if lc else 0})
            all_screens.append({"dataset": tag, "app": sc["app"], "state": sc["state"],
                                "screenshot": sc["screenshot"], "annotations": anns})
        audit["datasets"][tag] = {
            "screens": n_sc, "annotations": n_ann, "unique_label_anns": uniq_anns,
            "duplicate_label_anns": dup_anns,
            "duplicate_rate": round(dup_anns / max(1, n_ann), 4),
            "exact_text_rect_role_extra_dups": n_exact_dup,
            "annotations_by_app": dict(per_app)}
    audit["worst_screens"].sort(key=lambda x: (-x["n_dup_anns"], -x["dup_frac"]))
    audit["worst_screens"] = audit["worst_screens"][:15]
    print("[audit] datasets:", json.dumps(audit["datasets"], ensure_ascii=False), flush=True)
    print("[audit] worst:", json.dumps(audit["worst_screens"][:5], ensure_ascii=False), flush=True)

    # ---- Part B: OCR preprocessing sweep on same 14 screens as M699 ----
    legacy_screens = M687.load_all_screens()  # first 4 datasets old format
    legacy_screens = [{"app": sc["app"], "state": sc["state"], "screenshot": sc["screenshot"],
                       "annotations": sc["annotations"], "set": sc["set"]} for sc in legacy_screens]
    hold_screens = [s for s in legacy_screens if s["app"] in OLD_HOLDOUT_APPS]
    train_idx = [i for i, sc in enumerate(legacy_screens) if sc["app"] not in OLD_HOLDOUT_APPS]
    by_key = {}
    for i in train_idx:
        key = (legacy_screens[i]["app"], legacy_screens[i]["set"])
        if key not in by_key:
            by_key[key] = i
    train_pick = [legacy_screens[by_key[k]] for k in sorted(by_key.keys())[:8]]
    # selected holdout screens with annotated matched labels (sumatrapdf 6)
    eval_hold_screens = [s for s in hold_screens if any(M699.norm_label(a["text"]) in vset for a in s["annotations"])]

    def build_anns(screens):
        out = {}
        total = 0
        for sc in screens:
            anns_raw = [a for a in sc["annotations"] if M699.norm_label(a["text"]) in vset]
            lc = Counter(M699.norm_label(a["text"]) for a in anns_raw)
            seen = set()
            alist = []
            for a in anns_raw:
                lab = M699.norm_label(a["text"])
                is_first = lab not in seen
                seen.add(lab)
                alist.append({"app": sc["app"], "state": sc["state"], "label": lab, "rect": a["rect"],
                              "is_dup": lc[lab] > 1, "is_first": is_first})
            out[(sc["app"], sc["state"], sc["screenshot"])] = alist
            total += len(alist)
        return out, total

    hold_anns_map, n_hold = build_anns(eval_hold_screens)
    train_anns_map, n_train = build_anns(train_pick)
    audit["legacy_holdout"] = {
        "screens": len(eval_hold_screens), "annotations": n_hold,
        "unique_only_anns": sum(1 for al in hold_anns_map.values() for a in al if not a["is_dup"]),
        "dup_label_anns": sum(1 for al in hold_anns_map.values() for a in al if a["is_dup"]),
        "dedup_first_anns": sum(1 for al in hold_anns_map.values() for a in al if a["is_first"]),
    }
    print("[legacy holdout audit]", audit["legacy_holdout"], flush=True)

    cache_arr = {}

    def get_arr(sc):
        key = sc["screenshot"]
        if key not in cache_arr:
            cache_arr[key] = np.asarray(Image.open(ROOT / sc["screenshot"]).convert("RGB"))
        return cache_arr[key]

    sweep = {}
    hold_rows_store = {}
    train_rows_store = {}
    for variant in VARIANTS:
        t0 = time.time()
        hold_rows, hold_meta = [], []
        for sc in eval_hold_screens:
            boxes, sec = run_ocr_variant(ocr, get_arr(sc), variant)
            anns = hold_anns_map[(sc["app"], sc["state"], sc["screenshot"])]
            rows = eval_rows(boxes, anns)
            hold_rows.extend(rows)
            hold_meta.append({"app": sc["app"], "state": sc["state"], "n_boxes": len(boxes),
                              "ocr_seconds": sec,
                              "top_texts_sample": [b["text"] for b in boxes[:8]]})
        train_rows, train_meta = [], []
        for sc in train_pick:
            boxes, sec = run_ocr_variant(ocr, get_arr(sc), variant)
            anns = train_anns_map[(sc["app"], sc["state"], sc["screenshot"])]
            rows = eval_rows(boxes, anns)
            train_rows.extend(rows)
            train_meta.append({"app": sc["app"], "state": sc["state"], "n_boxes": len(boxes),
                               "ocr_seconds": sec,
                               "top_texts_sample": [b["text"] for b in boxes[:8]]})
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
        hold_rows_store[variant] = hold_rows
        train_rows_store[variant] = train_rows
        print(f"[{variant}] holdout strict overall={res_v['holdout']['strict']['overall']['top1_hit_rate']} "
              f"cov={res_v['holdout']['strict']['overall']['coverage_rate']} "
              f"unique_top1={res_v['holdout']['strict']['unique_subset']['top1_hit_rate']} | "
              f"train strict cov={res_v['train']['strict']['overall']['coverage_rate']} "
              f"top1={res_v['train']['strict']['overall']['top1_hit_rate']} "
              f"cond={res_v['train']['strict']['overall']['conditional_top1_hit_rate']} | "
              f"loose cov={res_v['train']['loose']['overall']['coverage_rate']} "
              f"top1={res_v['train']['loose']['overall']['top1_hit_rate']} "
              f"cond={res_v['train']['loose']['overall']['conditional_top1_hit_rate']} | "
              f"{res_v['ocr_seconds_per_screen_avg']}s/screen {res_v['ocr_boxes_per_screen_avg']}boxes", flush=True)

    # ---- Part C: frozen M687 crop model dedup re-evaluation on legacy 333 crops ----
    import torch
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    screens687 = M687.load_all_screens()
    bank, samples = M687.load_bank(screens687, vmap)
    hold_s = [s for s in samples if s["is_holdout"]]
    # annotate duplicate status among holdout matched annotations per screen
    per_screen_labels = {}
    for smp in hold_s:
        per_screen_labels.setdefault(smp["screen"], []).append(smp["label"])
    screen_lc = {si: Counter(labs) for si, labs in per_screen_labels.items()}
    rng = np.random.RandomState(M687.SEED + 29)
    crops = []
    for ai, smp in enumerate(hold_s):
        lc = screen_lc[smp["screen"]]
        rec_meta = {"ann_id": ai, "label": smp["label"], "is_dup": lc[smp["label"]] > 1,
                    "is_first": False}
        crops.append({"ann_id": ai, "smp": smp, "meta": rec_meta})
    # first occurrence per (screen,label)
    seen_first = set()
    for c in crops:
        key = (c["smp"]["screen"], c["smp"]["label"])
        if key not in seen_first:
            seen_first.add(key)
            c["meta"]["is_first"] = True
    crop_list = []
    crop_meta = []
    for c in crops:
        smp = c["smp"]
        for _ in range(M687.EVAL_CROPS_PER_ANN):
            r = M687.sample_crop_fixed(rng, smp["rect"])
            if r is None:
                continue
            x0, y0, box = r
            crop_list.append({"screen": smp["screen"], "word_idx": smp["word_idx"], "x0": x0, "y0": y0,
                              "box": box, "label": smp["label"], "app": smp["app"], "state": smp["state"],
                              "set": smp["set"], "area_frac": round((box[2] * box[3]) / (M687.CW * M687.CH), 6)})
            crop_meta.append(c["meta"])
    model = M687.GuiGroundV5(len(vocab)).to(dev)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    hits = []
    with torch.no_grad():
        for i in range(0, len(crop_list), 64):
            chunk = crop_list[i:i + 64]
            xs = [bank[c["screen"]][:, c["y0"]:c["y0"] + M687.CH, c["x0"]:c["x0"] + M687.CW] for c in chunk]
            xb = M687.norm(torch.stack(xs)).to(dev)
            widx = torch.tensor([c["word_idx"] for c in chunk], device=dev)
            logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), widx]
            pred = sel.view(sel.shape[0], -1).argmax(dim=1).cpu().numpy()
            for k, c in enumerate(chunk):
                row_, col_ = divmod(int(pred[k]), 128)
                px, py = (col_ + 0.5) * 4, (row_ + 0.5) * 4
                bx, by, bw, bh = c["box"]
                hits.append(bool(bx <= px <= bx + bw and by <= py <= by + bh))
    assert len(crop_list) == 333, len(crop_list)
    assert len(crop_meta) == len(hits)

    def hsum(bool_key):
        n = len(hits)
        h = sum(1 for x in hits if x)
        return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4)}

    dup_hits = [h for h, m in zip(hits, crop_meta) if m["is_dup"]]
    uniq_hits = [h for h, m in zip(hits, crop_meta) if not m["is_dup"]]
    first_hits = [h for h, m in zip(hits, crop_meta) if m["is_first"]]
    notfirst_hits = [h for h, m in zip(hits, crop_meta) if not m["is_first"]]
    by_label = {}
    for lab in sorted({m["label"] for m in crop_meta}):
        idx = [i for i, m in enumerate(crop_meta) if m["label"] == lab]
        hh = sum(1 for i in idx if hits[i])
        by_label[lab] = {"n": len(idx), "hit_n": hh, "hit_rate": round(hh / max(1, len(idx)), 4),
                         "is_dup": bool(crop_meta[idx[0]]["is_dup"])}
    m687_reeval = {
        "overall": hsum(None),
        "duplicate_label_anns": {"n": len(dup_hits), "hit_n": sum(dup_hits),
                                 "hit_rate": round(sum(dup_hits) / max(1, len(dup_hits)), 4)},
        "unique_label_anns": {"n": len(uniq_hits), "hit_n": sum(uniq_hits),
                              "hit_rate": round(sum(uniq_hits) / max(1, len(uniq_hits)), 4)},
        "dedup_first_anns": {"n": len(first_hits), "hit_n": sum(first_hits),
                             "hit_rate": round(sum(first_hits) / max(1, len(first_hits)), 4)},
        "non_first_anns": {"n": len(notfirst_hits), "hit_n": sum(notfirst_hits),
                           "hit_rate": round(sum(notfirst_hits) / max(1, len(notfirst_hits)), 4)},
        "by_label": by_label,
    }
    print("[m687_reeval]", json.dumps(m687_reeval, ensure_ascii=False), flush=True)

    res = {"status": "ok",
           "meta": {"note": "M700 blocking-instrument (0 train/0 collect): RapidOCR preprocessing recall sweep "
                            "(native/up15/up2/tile2_native/tile2_up15) on 14 screens + GT duplicate audit across "
                            "M679-M696 + frozen M687 crop model reeval on legacy 333 crops split dup vs unique anns; "
                            "original datasets not modified",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 946,
                    "rapidocr_load_seconds": load_sec},
           "gt_audit": audit,
           "ocr_sweep": sweep,
           "m687_crop_reeval_legacy333": m687_reeval,
           "verdict": "700-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 700-ok elapsed {res['meta']['seconds']}s out={OUT}", flush=True)


if __name__ == "__main__":
    main()
