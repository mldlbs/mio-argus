"""M716: full-screen localization model/protocol ablation on M696 12 screens/
140 old-vocab matched annotations: M698/M702 raw_max stride 128x96; M687 stride
64x48; M687 prob_max/margin_max aggregation. Blocking-instrument: 0 train/0 collect.
Prereg: results/paper/M716_PREREG.md.
"""
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m691_fullscreen_sliding_eval as M691  # noqa: E402
import m692_fullscreen_aggregation_calibration as M692  # noqa: E402

OUT = ROOT / "results/computer_use/m716_fullscreen_ablation_m696.json"
D696 = ROOT / "results/computer_use/m696_real_dataset.json"
CKPTS = {
    "m687": ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt",
    "m698": ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m698_crop_v10.pt",
    "m702": ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m702_crop_v11_dedup.pt",
}


def norm_label(t):
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    s = s.replace("&", "").strip()
    return s


def load_model(path, dev):
    ck = torch.load(str(path), map_location="cpu", weights_only=False)
    vocab = list(ck["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    model = M687.GuiGroundV5(len(vocab)).to(dev)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    return model, vmap


def summ(rows):
    n = len(rows)
    if n == 0:
        return {"n": 0}
    h = sum(1 for r in rows if r["hit"])
    return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
            "chance_area_mean": round(float(np.mean([r["chance_area"] for r in rows])), 7),
            "hit_labels": dict(Counter(r["label"] for r in rows if r["hit"]).most_common(15))}


def attach_dup(rows, dup_map):
    for r in rows:
        r["is_dup"] = dup_map.get((r["app"], r["state"], r["label"], tuple(r["rect"])), False)
    return rows


def full_summary(rows):
    by_app = {app: summ([r for r in rows if r["app"] == app]) for app in sorted({r["app"] for r in rows})}
    return {"overall": summ(rows), "by_app": by_app,
            "unique_label_anns": summ([r for r in rows if not r["is_dup"]]),
            "duplicate_label_anns": summ([r for r in rows if r["is_dup"]])}


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ck0 = torch.load(str(CKPTS["m687"]), map_location="cpu", weights_only=False)
    vocab = list(ck0["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    d = json.loads(D696.read_text(encoding="utf-8"))
    screens = d["screens"]
    prepared = []
    dup_map = {}
    for si, sc in enumerate(screens):
        matched = [a for a in sc["annotations"] if norm_label(a["text"]) in vmap]
        if not matched:
            continue
        lc = Counter(norm_label(a["text"]) for a in matched)
        anns = []
        for a in matched:
            lab = norm_label(a["text"])
            rx, ry, rw, rh = a["rect"]
            anns.append({"app": sc["app"], "state": sc["state"], "label": lab, "rect": [rx, ry, rw, rh]})
            dup_map[(sc["app"], sc["state"], lab, tuple([rx, ry, rw, rh]))] = lc[lab] > 1
        img = Image.open(ROOT / sc["screenshot"]).convert("RGB")
        if img.size != (M691.W0, M691.H0):
            img = img.resize((M691.W0, M691.H0), Image.BILINEAR)
        img_t = torch.from_numpy(np.asarray(img).copy()).permute(2, 0, 1).contiguous()
        prepared.append({"si": si, "app": sc["app"], "state": sc["state"], "anns": anns, "img": img_t})
    print(f"[data] screens_with_matched={len(prepared)} anns={len(dup_map)}", flush=True)

    models = {}
    for key in ("m687", "m698", "m702"):
        models[key] = load_model(CKPTS[key], dev)

    variants = ["m698_raw_128x96", "m702_raw_128x96", "m687_raw_64x48", "m687_prob_max_128x96",
                "m687_margin_max_128x96"]
    all_rows = {v: [] for v in variants}
    times = {v: 0.0 for v in variants}
    for pi, p in enumerate(prepared):
        # M698/M702 raw stride 128x96
        for key, vname in (("m698", "m698_raw_128x96"), ("m702", "m702_raw_128x96")):
            m, vm = models[key]
            rows, meta = M691.eval_screen(m, p["img"], p["anns"], vm, dev, 128, 96)
            all_rows[vname].extend(attach_dup(rows, dup_map))
            times[vname] += meta["seconds"]
        # M687 stride 64x48 raw
        m, vm = models["m687"]
        rows, meta = M691.eval_screen(m, p["img"], p["anns"], vm, dev, 64, 48)
        all_rows["m687_raw_64x48"].extend(attach_dup(rows, dup_map))
        times["m687_raw_64x48"] += meta["seconds"]
        # M687 prob_max/margin_max at 128x96
        rows_dict, meta = M692.eval_screen(m, p["img"], p["anns"], vm, dev, 128, 96)
        for meth, vname in (("prob_max", "m687_prob_max_128x96"), ("margin_max", "m687_margin_max_128x96")):
            all_rows[vname].extend(attach_dup(rows_dict[meth], dup_map))
            times[vname] += meta["seconds"]
        print(f"[screen {pi+1}/{len(prepared)}] {p['app']}/{p['state']} n={len(p['anns'])} done", flush=True)

    results = {}
    for v in variants:
        results[v] = {"summary": full_summary(all_rows[v]), "seconds": round(times[v], 1)}
        s = results[v]["summary"]
        print(f"[{v}] overall={s['overall']['hit_n']}/{s['overall']['n']}={s['overall']['hit_rate']} "
              f"unique={s['unique_label_anns']['hit_n']}/{s['unique_label_anns']['n']} "
              f"by_app={ {k: (x['hit_n'], x['n'], x['hit_rate']) for k, x in s['by_app'].items()} } "
              f"sec={results[v]['seconds']}", flush=True)

    res = {"status": "ok",
           "meta": {"note": "M716 blocking-instrument full-screen ablation on M696 12 screens/140 matched anns "
                            "(0 train/0 collect): frozen M698/M702 raw_max stride 128x96; frozen M687 raw_max "
                            "stride 64x48; frozen M687 prob_max (per-cell 80-word softmax) and margin_max (top2 "
                            "target-other margin) aggregation at stride 128x96; compare M715 M687 raw_max 128x96 "
                            "75/140=0.5357",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 962,
                    "n_screens_with_matched": len(prepared), "n_anns": len(dup_map)},
           "results": results,
           "verdict": "716-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 716-ok elapsed={res['meta']['seconds']}s out={OUT}", flush=True)


if __name__ == "__main__":
    main()
