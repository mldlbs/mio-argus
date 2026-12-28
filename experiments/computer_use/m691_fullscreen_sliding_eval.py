"""M691: full-screen 2560x1440 sliding-window localization evaluation of best M687 crop
model (GuiGroundV5 197,360 params) on held-out SumatraPDF screens and train sanity screens.
Evaluation only: 0 training, 0 collection. Prereg: results/paper/M691_PREREG.md.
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

OUT = ROOT / "results/computer_use/m691_fullscreen_sliding_eval.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
GW, GH = W0 // CELL, H0 // CELL  # 640 x 360
HOLDOUT_APPS = {"sumatrapdf", "explorer", "obsidian", "freecad"}


def load_model(dev):
    ck = torch.load(str(CKPT), map_location="cpu", weights_only=False)
    vocab = list(ck["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    model = M687.GuiGroundV5(len(vocab)).to(dev)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    return model, vocab, vmap


def eval_screen(model, img, anns, vmap, dev, stride_x=128, stride_y=96, bs=64):
    # img uint8 [3,H0,W0]; anns list of dict with label/rect
    words = sorted({vmap[a["label"]] for a in anns if a["label"] in vmap})
    maps = {wi: np.full((GH, GW), -1e9, dtype=np.float32) for wi in words}
    positions = [(x, y) for y in range(0, H0 - CH + 1, stride_y) for x in range(0, W0 - CW + 1, stride_x)]
    t0 = time.time()
    with torch.no_grad():
        for i in range(0, len(positions), bs):
            chunk = positions[i:i + bs]
            xs = [img[:, y:y + CH, x:x + CW] for x, y in chunk]
            xb = M687.norm(torch.stack(xs)).to(dev)
            logits = model(xb).cpu().numpy()  # [B,V,72,128]
            for wi in words:
                arr = logits[:, wi]  # [B,72,128]
                for b, (x, y) in enumerate(chunk):
                    gx, gy = x // CELL, y // CELL
                    np.maximum(maps[wi][gy:gy + 72, gx:gx + 128], arr[b], out=maps[wi][gy:gy + 72, gx:gx + 128])
    elapsed = time.time() - t0
    rows = []
    for a in anns:
        if a["label"] not in vmap:
            continue
        wi = vmap[a["label"]]
        m = maps[wi]
        gi = int(np.argmax(m))
        row_, col_ = divmod(gi, GW)
        px = (col_ + 0.5) * CELL
        py = (row_ + 0.5) * CELL
        rx, ry, rw, rh = a["rect"]
        hit = bool(rx <= px <= rx + rw and ry <= py <= ry + rh)
        center_hit = bool(rx <= W0 / 2 <= rx + rw and ry <= H0 / 2 <= ry + rh)
        rows.append({"app": a["app"], "state": a["state"], "label": a["label"], "rect": a["rect"],
                     "pred_xy": [round(px, 1), round(py, 1)], "hit": hit,
                     "chance_area": round((rw * rh) / (W0 * H0), 7), "center_prior_hit": center_hit})
    return rows, {"n_windows": len(positions), "stride": [stride_x, stride_y], "seconds": round(elapsed, 2)}


def summarize(rows):
    n = len(rows)
    h = sum(1 for r in rows if r["hit"])
    c = sum(1 for r in rows if r["center_prior_hit"])
    by_app = {}
    for app in sorted({r["app"] for r in rows}):
        sub = [r for r in rows if r["app"] == app]
        by_app[app] = {"n": len(sub), "hit": sum(1 for r in sub if r["hit"]),
                       "hit_rate": round(sum(1 for r in sub if r["hit"]) / max(1, len(sub)), 4)}
    return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
            "chance_area_mean": round(float(np.mean([r["chance_area"] for r in rows])), 7) if rows else None,
            "center_prior_hit_n": c,
            "center_prior_hit_rate": round(c / max(1, n), 4),
            "by_app": by_app,
            "hit_labels": dict(Counter(r["label"] for r in rows if r["hit"]).most_common(20))}


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, vocab, vmap = load_model(dev)
    print(f"[model] M687 GuiGroundV5 params={sum(p.numel() for p in model.parameters())} vocab={len(vocab)}", flush=True)
    screens = M687.load_all_screens()
    # select screens
    hold_screens = [i for i, sc in enumerate(screens) if sc["app"] in HOLDOUT_APPS]
    train_idx = [i for i, sc in enumerate(screens) if sc["app"] not in HOLDOUT_APPS]
    # deterministic 8 train screens spread across apps/sets
    by_key = {}
    for i in train_idx:
        sc = screens[i]
        key = (sc["app"], sc["set"])
        if key not in by_key:
            by_key[key] = i
    train_pick = [by_key[k] for k in sorted(by_key.keys())][:8]
    print(f"[screens] holdout={len(hold_screens)} train_pick={len(train_pick)}", flush=True)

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

    results = {}
    # holdout stride 128x96
    rows_h, meta_h = [], []
    for si in hold_screens:
        anns = screen_anns(si)
        if not anns:
            continue
        r, m = eval_screen(model, load_img(si), anns, vmap, dev, 128, 96)
        rows_h.extend(r)
        meta_h.append({"screen": si, "app": screens[si]["app"], "state": screens[si]["state"],
                       "n_anns": len(anns), **m})
    results["holdout_128x96"] = {"summary": summarize(rows_h), "screens": meta_h, "rows": rows_h[:200]}
    print("[holdout 128x96]", json.dumps(results["holdout_128x96"]["summary"], ensure_ascii=False), flush=True)
    # holdout stride 64x48
    rows_h2, meta_h2 = [], []
    for si in hold_screens:
        anns = screen_anns(si)
        if not anns:
            continue
        r, m = eval_screen(model, load_img(si), anns, vmap, dev, 64, 48)
        rows_h2.extend(r)
        meta_h2.append({"screen": si, "app": screens[si]["app"], "state": screens[si]["state"],
                        "n_anns": len(anns), **m})
    results["holdout_64x48"] = {"summary": summarize(rows_h2), "screens": meta_h2, "rows": rows_h2[:200]}
    print("[holdout 64x48]", json.dumps(results["holdout_64x48"]["summary"], ensure_ascii=False), flush=True)
    # train sanity 8 screens stride 128x96
    rows_t, meta_t = [], []
    for si in train_pick:
        anns = screen_anns(si)
        if not anns:
            continue
        r, m = eval_screen(model, load_img(si), anns, vmap, dev, 128, 96)
        rows_t.extend(r)
        meta_t.append({"screen": si, "app": screens[si]["app"], "state": screens[si]["state"],
                       "n_anns": len(anns), **m})
    results["train_8screens_128x96"] = {"summary": summarize(rows_t), "screens": meta_t, "rows": rows_t[:200]}
    print("[train 8screens 128x96]", json.dumps(results["train_8screens_128x96"]["summary"], ensure_ascii=False), flush=True)
    res = {"status": "ok",
           "meta": {"note": "M691 full-screen 2560x1440 sliding-window evaluation of frozen M687 GuiGroundV5 crop model "
                            "(197,360 params, vocab80) on holdout SumatraPDF screens and 8 train_apps screens; "
                            "per-window logits mapped to 640x360 (4px cell) full-screen max heatmap; global argmax -> "
                            "click; hit if inside GT box; compare crop-oracle M687 holdout 42/333=12.61%; 0 train/0 collect",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 934,
                    "n_holdout_screens": len(hold_screens), "n_train_screens": len(train_pick)},
           "results": results,
           "verdict": "691-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 691-ok elapsed {res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
