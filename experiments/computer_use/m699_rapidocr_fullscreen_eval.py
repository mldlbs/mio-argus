"""M699: offline generic OCR (RapidOCR / rapidocr_onnxruntime) full-screen text-box
grounding feasibility eval. Blocking-instrument: 0 training, 0 collection.
Screens/protocol match M691 (holdout SumatraPDF 6 screens/111 matched anns;
train sanity 8 screens/351 anns). Prereg: results/paper/M699_PREREG.md.
"""
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687  # noqa: E402

OUT = ROOT / "results/computer_use/m699_rapidocr_fullscreen_eval.json"
CKPT_OLD = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
W0, H0 = 2560, 1440
HOLDOUT_APPS = {"sumatrapdf", "explorer", "obsidian", "freecad"}


def norm_label(t):
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    s = s.replace("&", "").strip()
    return s


def canon(s):
    return re.sub(r"\s+", "", (s or "")).casefold()


def parse_ocr_result(result):
    boxes = []
    if not result:
        return boxes
    for item in result:
        try:
            box, text, score = item[0], item[1], float(item[2])
        except Exception:
            continue
        pts = np.asarray(box, dtype=np.float32)
        x0, y0 = float(pts[:, 0].min()), float(pts[:, 1].min())
        x1, y1 = float(pts[:, 0].max()), float(pts[:, 1].max())
        boxes.append({"text": str(text), "score": score,
                      "rect": [round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)],
                      "center": [round((x0 + x1) / 2.0, 1), round((y0 + y1) / 2.0, 1)]})
    return boxes


def match_boxes(boxes, lab):
    cl = canon(lab)
    strict, loose = [], []
    for b in boxes:
        ct = canon(norm_label(b["text"]))
        if not ct:
            continue
        if ct == cl:
            strict.append(b)
            loose.append(b)
        elif cl and (cl in ct or ct in cl):
            loose.append(b)
    return strict, loose


def pick_top1(cands):
    if not cands:
        return None
    return sorted(cands, key=lambda b: (-b["score"], -(b["rect"][2] * b["rect"][3])))[0]


_OCR_CACHE = {}


def evaluate_screen(ocr, screen, anns, mode):
    key = screen["screenshot"]
    if key not in _OCR_CACHE:
        img_path = ROOT / screen["screenshot"]
        im = Image.open(img_path).convert("RGB")
        arr = np.asarray(im)
        t0 = time.time()
        result, elapse = ocr(arr)
        sec = round(time.time() - t0, 2)
        _OCR_CACHE[key] = (parse_ocr_result(result), sec, elapse)
    boxes, sec, elapse = _OCR_CACHE[key]
    rows = []
    for a in anns:
        lab = norm_label(a["text"])
        rx, ry, rw, rh = a["rect"]
        strict, loose = match_boxes(boxes, lab)
        cands = strict if mode == "strict" else loose
        top = pick_top1(cands)
        any_hit = False
        for b in cands:
            px, py = b["center"]
            if rx <= px <= rx + rw and ry <= py <= ry + rh:
                any_hit = True
                break
        top_hit = False
        if top is not None:
            px, py = top["center"]
            top_hit = bool(rx <= px <= rx + rw and ry <= py <= ry + rh)
        rows.append({"app": screen["app"], "state": screen["state"], "label": lab, "rect": a["rect"],
                     "n_strict": len(strict), "n_loose": len(loose),
                     "covered": bool(cands), "top_hit": top_hit, "oracle_hit": any_hit,
                     "top_pred_xy": None if top is None else top["center"],
                     "top_text": None if top is None else top["text"],
                     "chance_area": round((rw * rh) / (W0 * H0), 7),
                     "implicit_instruction": a.get("literal", None)})
    return rows, {"app": screen["app"], "state": screen["state"], "screenshot": screen["screenshot"],
                  "n_boxes": len(boxes), "ocr_seconds": sec, "elapse": elapse,
                  "top_texts_sample": [b["text"] for b in boxes[:20]]}


def summarize(rows):
    n = len(rows)
    if n == 0:
        return {"n": 0}
    cov = [r for r in rows if r["covered"]]
    hits = sum(1 for r in rows if r["top_hit"])
    orc = sum(1 for r in rows if r["oracle_hit"])
    by_label = {}
    for lab in sorted({r["label"] for r in rows}):
        sub = [r for r in rows if r["label"] == lab]
        by_label[lab] = {"n": len(sub), "covered": sum(1 for r in sub if r["covered"]),
                         "top_hit": sum(1 for r in sub if r["top_hit"]),
                         "oracle_hit": sum(1 for r in sub if r["oracle_hit"])}
    return {"n": n, "covered_n": len(cov), "coverage_rate": round(len(cov) / n, 4),
            "top1_hit_n": hits, "top1_hit_rate": round(hits / n, 4),
            "conditional_top1_hit_rate": round(hits / max(1, len(cov)), 4),
            "oracle_hit_n": orc, "oracle_hit_rate": round(orc / n, 4),
            "conditional_oracle_hit_rate": round(orc / max(1, len(cov)), 4),
            "chance_area_mean": round(float(np.mean([r["chance_area"] for r in rows])), 7),
            "hit_labels": dict(Counter(r["label"] for r in rows if r["top_hit"]).most_common(20)),
            "by_label": by_label}


def main():
    t_all = time.time()
    from rapidocr_onnxruntime import RapidOCR
    import rapidocr_onnxruntime as rp
    pkg = Path(rp.__file__).parent
    model_files = []
    for p in sorted(pkg.rglob("*")):
        if p.suffix.lower() in (".onnx", ".bin", ".pdmodel", ".pdiparams") and p.is_file():
            model_files.append({"file": str(p.relative_to(pkg)), "mb": round(p.stat().st_size / 1e6, 2)})
    print("[rapidocr] pkg", pkg, "models", model_files, flush=True)
    t_load = time.time()
    ocr = RapidOCR()
    load_sec = round(time.time() - t_load, 2)
    print(f"[rapidocr] loaded {load_sec}s", flush=True)

    screens_all = M687.load_all_screens()
    voc = list(M687.load_vocab_from_ckpt(CKPT_OLD)["vocab"]) if hasattr(M687, "load_vocab_from_ckpt") else None
    if voc is None:
        import torch
        ck = torch.load(str(CKPT_OLD), map_location="cpu", weights_only=False)
        voc = list(ck["vocab"])
    vset = set(voc)
    hold_screens = [s for s in screens_all if s["app"] in HOLDOUT_APPS]
    train_idx = [i for i, sc in enumerate(screens_all) if sc["app"] not in HOLDOUT_APPS]
    by_key = {}
    for i in train_idx:
        key = (screens_all[i]["app"], screens_all[i]["set"])
        if key not in by_key:
            by_key[key] = i
    train_pick = [screens_all[by_key[k]] for k in sorted(by_key.keys())[:8]]
    print(f"[screens] holdout={len(hold_screens)} train_pick={len(train_pick)}", flush=True)

    def anns_for(sc):
        out = []
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if lab in vset:
                out.append(a)
        return out

    # probe on first holdout screen
    probe_screen = hold_screens[0]
    probe_rows, probe_meta = evaluate_screen(ocr, probe_screen, anns_for(probe_screen)[:5], "loose")
    print("[probe]", probe_meta["n_boxes"], probe_meta["ocr_seconds"], "s",
          probe_meta["top_texts_sample"][:8], flush=True)

    results = {}
    all_meta = []
    for mode in ("strict", "loose"):
        hold_rows, hold_meta = [], []
        for sc in hold_screens:
            anns = anns_for(sc)
            if not anns:
                continue
            rows, meta = evaluate_screen(ocr, sc, anns, mode)
            hold_rows.extend(rows)
            hold_meta.append(meta)
        train_rows, train_meta = [], []
        for sc in train_pick:
            anns = anns_for(sc)
            if not anns:
                continue
            rows, meta = evaluate_screen(ocr, sc, anns, mode)
            train_rows.extend(rows)
            train_meta.append(meta)
        results[mode] = {
            "holdout_sumatrapdf": {"summary": summarize(hold_rows), "screens": hold_meta,
                                   "rows": hold_rows[:250]},
            "train_8screens": {"summary": summarize(train_rows), "screens": train_meta,
                               "rows": train_rows[:250]},
        }
        print(f"[{mode}] holdout:", json.dumps(results[mode]["holdout_sumatrapdf"]["summary"], ensure_ascii=False),
              flush=True)
        print(f"[{mode}] train:", json.dumps(results[mode]["train_8screens"]["summary"], ensure_ascii=False),
              flush=True)
        if mode == "loose":
            all_meta = hold_meta + train_meta
    res = {"status": "ok",
           "meta": {"note": "M699 offline generic OCR (RapidOCR) full-screen text-box grounding feasibility "
                            "(blocking-instrument; 0 train/0 collect): match normalized annotation text to OCR boxes "
                            "(strict = canon equal, loose = strict or substring), top1 = highest OCR score, hit if "
                            "box center in GT rect; holdout SumatraPDF 6 screens/111 old-vocab matched anns + train "
                            "sanity 8 screens/351 anns (same pick as M691); compare M691 sliding raw_max holdout "
                            "2/111=1.80% & train 261/351=74.36%, M687 crop-oracle holdout 42/333=12.61%",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 945,
                    "rapidocr": {"load_seconds": load_sec, "model_files": model_files,
                                 "probe_n_boxes": probe_meta["n_boxes"],
                                 "probe_ocr_seconds": probe_meta["ocr_seconds"]},
                    "ocr_screen_seconds_avg": round(float(np.mean([m["ocr_seconds"] for m in all_meta])), 2) if all_meta else None,
                    "ocr_boxes_per_screen_avg": round(float(np.mean([m["n_boxes"] for m in all_meta])), 1) if all_meta else None,
                    "n_holdout_screens": len(hold_screens), "n_train_screens": len(train_pick),
                    "chance_area_holdout": 0.0007865, "chance_area_train": 0.0003944},
           "results": results,
           "verdict": "699-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 699-ok elapsed {res['meta']['seconds']}s out={OUT}", flush=True)


if __name__ == "__main__":
    main()
