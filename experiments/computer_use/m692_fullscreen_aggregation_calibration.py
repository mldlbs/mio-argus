"""M692: full-screen sliding-window aggregation calibration evaluation for frozen M687
GuiGroundV5 model: raw_max, prob_max (per-cell 80-word softmax), margin_max (top2),
prob_mean (overlapping window mean), best_window_margin. 0 training, 0 collection.
Prereg: results/paper/M692_PREREG.md.
"""
import json
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch
from PIL import Image

import sys
ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687

OUT = ROOT / "results/computer_use/m692_fullscreen_aggregation_calibration.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
GW, GH = W0 // CELL, H0 // CELL  # 640 x 360
HOLDOUT_APPS = {"sumatrapdf", "explorer", "obsidian", "freecad"}
METHODS = ["raw_max", "prob_max", "margin_max", "prob_mean", "best_window_margin"]


def load_model(dev):
    ck = torch.load(str(CKPT), map_location="cpu", weights_only=False)
    vocab = list(ck["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    model = M687.GuiGroundV5(len(vocab)).to(dev)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    return model, vocab, vmap


def eval_screen(model, img, anns, vmap, dev, stride_x=128, stride_y=96, bs=64):
    words = sorted({vmap[a["label"]] for a in anns if a["label"] in vmap})
    maps = {m: {wi: np.full((GH, GW), -1e9 if m in ("raw_max", "margin_max") else 0.0, dtype=np.float32)
                for wi in words} for m in ("raw_max", "prob_max", "margin_max", "prob_mean")}
    counts = np.zeros((GH, GW), dtype=np.float32)
    best_win = {wi: {"score": -1e9, "px": None, "py": None} for wi in words}
    positions = [(x, y) for y in range(0, H0 - CH + 1, stride_y) for x in range(0, W0 - CW + 1, stride_x)]
    t0 = time.time()
    with torch.no_grad():
        for i in range(0, len(positions), bs):
            chunk = positions[i:i + bs]
            xs = [img[:, y:y + CH, x:x + CW] for x, y in chunk]
            xb = M687.norm(torch.stack(xs)).to(dev)
            logits = model(xb)  # [B,V,72,128]
            probs = torch.softmax(logits, dim=1)
            top2 = torch.topk(logits, 2, dim=1)
            topv, topi = top2.values, top2.indices  # [B,2,72,128]
            lmax = logits.max(dim=1).values  # [B,72,128]
            lnp = torch.logsumexp(logits, dim=1)  # [B,72,128]
            B = len(chunk)
            for wi in words:
                lw = logits[:, wi].cpu().numpy()
                pw = probs[:, wi].cpu().numpy()
                # other max: if top1 index == wi use top2 else top1
                is_top = (topi[:, 0] == wi)
                other = torch.where(is_top, topv[:, 1], topv[:, 0]).cpu().numpy()
                margin = lw - other
                for b, (x, y) in enumerate(chunk):
                    gx, gy = x // CELL, y // CELL
                    sl = np.s_[gy:gy + 72, gx:gx + 128]
                    np.maximum(maps["raw_max"][wi][sl], lw[b], out=maps["raw_max"][wi][sl])
                    np.maximum(maps["prob_max"][wi][sl], pw[b], out=maps["prob_max"][wi][sl])
                    np.maximum(maps["margin_max"][wi][sl], margin[b], out=maps["margin_max"][wi][sl])
                    maps["prob_mean"][wi][sl] += pw[b]
                    # window-level margin best window
                    sc = float(lw[b].max() - other[b].max())
                    if sc > best_win[wi]["score"]:
                        r_, c_ = np.unravel_index(int(lw[b].argmax()), lw[b].shape)
                        best_win[wi] = {"score": sc,
                                        "px": float((x // CELL + c_ + 0.5) * CELL),
                                        "py": float((y // CELL + r_ + 0.5) * CELL)}
            for b, (x, y) in enumerate(chunk):
                gx, gy = x // CELL, y // CELL
                counts[gy:gy + 72, gx:gx + 128] += 1.0
    counts = np.maximum(counts, 1.0)
    for wi in words:
        maps["prob_mean"][wi] /= counts
    elapsed = time.time() - t0
    rows = {m: [] for m in METHODS}
    for a in anns:
        if a["label"] not in vmap:
            continue
        wi = vmap[a["label"]]
        rx, ry, rw, rh = a["rect"]
        for m in ["raw_max", "prob_max", "margin_max", "prob_mean"]:
            mp = maps[m][wi]
            gi = int(np.argmax(mp))
            row_, col_ = divmod(gi, GW)
            px, py = (col_ + 0.5) * CELL, (row_ + 0.5) * CELL
            hit = bool(rx <= px <= rx + rw and ry <= py <= ry + rh)
            rows[m].append({"app": a["app"], "state": a["state"], "label": a["label"], "rect": a["rect"],
                            "pred_xy": [round(px, 1), round(py, 1)], "hit": hit,
                            "chance_area": round((rw * rh) / (W0 * H0), 7)})
        bw = best_win[wi]
        if bw["px"] is None:
            px = py = -1.0
            hit = False
        else:
            px, py = bw["px"], bw["py"]
            hit = bool(rx <= px <= rx + rw and ry <= py <= ry + rh)
        rows["best_window_margin"].append({"app": a["app"], "state": a["state"], "label": a["label"],
                                           "rect": a["rect"], "pred_xy": [round(px, 1), round(py, 1)],
                                           "hit": hit, "chance_area": round((rw * rh) / (W0 * H0), 7)})
    return rows, {"n_windows": len(positions), "stride": [stride_x, stride_y], "seconds": round(elapsed, 2)}


def summarize(rows):
    n = len(rows)
    h = sum(1 for r in rows if r["hit"])
    by_app = {}
    for app in sorted({r["app"] for r in rows}):
        sub = [r for r in rows if r["app"] == app]
        by_app[app] = {"n": len(sub), "hit": sum(1 for r in sub if r["hit"])}
    return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
            "chance_area_mean": round(float(np.mean([r["chance_area"] for r in rows])), 7) if rows else None,
            "by_app": by_app,
            "hit_labels": dict(Counter(r["label"] for r in rows if r["hit"]).most_common(20))}


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, vocab, vmap = load_model(dev)
    screens = M687.load_all_screens()
    hold_screens = [i for i, sc in enumerate(screens) if sc["app"] in HOLDOUT_APPS]
    train_idx = [i for i, sc in enumerate(screens) if sc["app"] not in HOLDOUT_APPS]
    by_key = {}
    for i in train_idx:
        key = (screens[i]["app"], screens[i]["set"])
        if key not in by_key:
            by_key[key] = i
    train_pick = [by_key[k] for k in sorted(by_key.keys())][:8]
    cache = {}

    def load_img(si):
        if si not in cache:
            im = Image.open(ROOT / screens[si]["screenshot"]).convert("RGB")
            if im.size != (W0, H0):
                im = im.resize((W0, H0), Image.BILINEAR)
            cache[si] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1).contiguous()
        return cache[si]

    def screen_anns(si):
        sc = screens[si]
        out = []
        for a in sc["annotations"]:
            lab = M687.norm_label(a["text"])
            if lab in vmap:
                out.append({"app": sc["app"], "state": sc["state"], "label": lab, "rect": a["rect"]})
        return out

    hold_rows = {m: [] for m in METHODS}
    train_rows = {m: [] for m in METHODS}
    times = {"holdout": 0.0, "train": 0.0}
    for si in hold_screens:
        anns = screen_anns(si)
        if not anns:
            continue
        rows, meta = eval_screen(model, load_img(si), anns, vmap, dev)
        times["holdout"] += meta["seconds"]
        for m in METHODS:
            hold_rows[m].extend(rows[m])
    for si in train_pick:
        anns = screen_anns(si)
        if not anns:
            continue
        rows, meta = eval_screen(model, load_img(si), anns, vmap, dev)
        times["train"] += meta["seconds"]
        for m in METHODS:
            train_rows[m].extend(rows[m])
    res_methods = {}
    for m in METHODS:
        hs = summarize(hold_rows[m])
        ts = summarize(train_rows[m])
        res_methods[m] = {"holdout_sumatrapdf": hs, "train_8screens": ts}
        print(f"[{m}] holdout={hs['hit_n']}/{hs['n']}={hs['hit_rate']} train={ts['hit_n']}/{ts['n']}={ts['hit_rate']}",
              flush=True)
    res = {"status": "ok",
           "meta": {"note": "M692 full-screen sliding-window aggregation calibration eval of frozen M687 GuiGroundV5 "
                            "(197,360 params, vocab80): raw_max vs per-cell 80-word softmax prob max, top2 margin max, "
                            "prob mean over overlapping windows, best window-level margin; holdout SumatraPDF 6 screens/"
                            "111 matched annotations + train 8 screens/351; stride 128x96; 0 train/0 collect",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 935,
                    "eval_seconds": {k: round(v, 2) for k, v in times.items()},
                    "n_holdout_screens": len(hold_screens), "n_train_screens": len(train_pick)},
           "results": res_methods,
           "verdict": "692-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 692-ok elapsed {res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
