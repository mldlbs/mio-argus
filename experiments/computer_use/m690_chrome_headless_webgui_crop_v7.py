"""M690: offline Chrome-headless rendered local HTML web-GUI dataset (real browser fonts,
exact CSS boxes, M687 vocab80 labels) merged with real app annotations -> crop v7
(GuiGroundV5 197,360 params, M687 config, 35 epochs). Eval real holdout SumatraPDF crops
(same eval crops as M687) + real train sanity + web holdout crops. 1 train, 0 collection.
Prereg: results/paper/M690_PREREG.md.
"""
import json
import random
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687

OUT_WEB = ROOT / "results/computer_use/m690_web_dataset.json"
OUT = ROOT / "results/computer_use/m690_crop_v7.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m690_crop_v7.pt"
M687_CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
WEB_DIR = ROOT / "artifacts/computer_use/m5v/noncanvas_ground/m690_web"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
EPOCHS = 35
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
TRAIN_EVAL_SAMPLE_ANNS = 400
N_WEB_TRAIN = 60
N_WEB_HOLD = 15
WEB_HOLD_EVAL_ANNS = 250
EVAL_CROPS_PER_ANN = 3

THEMES = [
    {"bg": "#f3f4f6", "bar": "#1f2937", "bar_text": "#f9fafb", "panel": "#ffffff", "text": "#111827",
     "accent": "#2563eb", "border": "#d1d5db", "hover": "#e5e7eb"},
    {"bg": "#0f172a", "bar": "#1e293b", "bar_text": "#e2e8f0", "panel": "#1e293b", "text": "#e5e7eb",
     "accent": "#3b82f6", "border": "#475569", "hover": "#334155"},
    {"bg": "#eef6ef", "bar": "#14532d", "bar_text": "#ecfdf5", "panel": "#ffffff", "text": "#14532d",
     "accent": "#16a34a", "border": "#9ca3af", "hover": "#dcfce7"},
    {"bg": "#f5f0ff", "bar": "#4c1d95", "bar_text": "#f5f3ff", "panel": "#ffffff", "text": "#2e1065",
     "accent": "#7c3aed", "border": "#c4b5fd", "hover": "#ede9fe"},
]


def make_page(rng, vocab):
    th = rng.choice(THEMES)
    base_fs = rng.choice([16, 18, 20, 22, 24])
    words = list(vocab)
    rng.shuffle(words)

    def next_word():
        if not words:
            words.extend(vocab)
            rng.shuffle(words)
        return words.pop()

    controls = []
    parts = []
    # top app bar
    parts.append(f'<div style="position:absolute;left:0;top:0;width:{W0}px;height:50px;background:{th["bar"]};'
                 f'color:{th["bar_text"]};font:600 22px \'Segoe UI\',\'Microsoft YaHei\',sans-serif;'
                 f'line-height:50px;padding-left:20px;box-sizing:border-box">Web App {rng.randint(1, 99)}</div>')
    # menubar
    fs = base_fs
    x = 12
    for _ in range(rng.randint(6, 9)):
        w = next_word()
        width = int(len(w) * fs * 1.15 + 30)
        if x + width > W0 - 20:
            break
        top, h = 52, int(fs * 2.0)
        style = (f"left:{x}px;top:{top}px;width:{width}px;height:{h}px;background:{th['panel']};"
                 f"color:{th['text']};border:1px solid {th['border']};font:{fs}px 'Microsoft YaHei','Segoe UI',sans-serif;"
                 f"display:flex;align-items:center;justify-content:center;box-sizing:border-box")
        parts.append(f'<div style="{style}">{w}</div>')
        controls.append({"text": w, "role": "menuitem", "rect": [x, top, width, h]})
        x += width + 6
    # toolbar
    x = 12
    ty = 52 + int(fs * 2.0) + 8
    th_h = int(fs * 2.1)
    for _ in range(rng.randint(6, 11)):
        w = next_word()
        width = rng.randint(max(84, int(len(w) * fs * 1.1 + 30)), max(100, int(len(w) * fs * 1.5 + 50)))
        if x + width > W0 - 20:
            break
        bg = th["accent"] if rng.random() < 0.25 else th["panel"]
        tc = "#ffffff" if bg == th["accent"] else th["text"]
        style = (f"left:{x}px;top:{ty}px;width:{width}px;height:{th_h}px;background:{bg};color:{tc};"
                 f"border:1px solid {th['border']};font:{max(14, fs - 2)}px 'Microsoft YaHei','Segoe UI',sans-serif;"
                 f"display:flex;align-items:center;justify-content:center;box-sizing:border-box")
        parts.append(f'<div style="{style}">{w}</div>')
        controls.append({"text": w, "role": "button", "rect": [x, ty, width, th_h]})
        x += width + 8
    # left sidebar list
    sy = ty + th_h + 14
    sx, sw = 12, 340
    n_list = rng.randint(5, 8)
    row_h = int(fs * 2.3)
    for i in range(n_list):
        y = sy + i * (row_h + 6)
        if y + row_h > H0 - 20:
            break
        w = next_word()
        bg = th["accent"] if i == 0 and rng.random() < 0.4 else th["panel"]
        tc = "#ffffff" if bg == th["accent"] else th["text"]
        style = (f"left:{sx}px;top:{y}px;width:{sw}px;height:{row_h}px;background:{bg};color:{tc};"
                 f"border:1px solid {th['border']};font:{fs}px 'Microsoft YaHei','Segoe UI',sans-serif;"
                 f"display:flex;align-items:center;padding-left:14px;box-sizing:border-box")
        parts.append(f'<div style="{style}">{w}</div>')
        controls.append({"text": w, "role": "listitem", "rect": [sx, y, sw, row_h]})
    # main 3 columns grid
    col_x = [370, 1090, 1820]
    col_w = [680, 690, 700]
    ny = sy
    for col in range(3):
        y = sy
        n_rows = rng.randint(6, 9)
        for _ in range(n_rows):
            role = rng.choice(["button", "edit", "checkbox", "listitem", "tabitem"])
            w = next_word()
            if role == "button":
                ww = rng.randint(130, 220)
                hh = int(fs * 2.1)
                x0 = col_x[col] + rng.randint(0, max(1, col_w[col] - ww))
            elif role == "edit":
                ww = min(col_w[col] - 20, rng.randint(280, 460))
                hh = int(fs * 2.0)
                x0 = col_x[col] + 10
            elif role == "checkbox":
                ww = rng.randint(170, 280)
                hh = int(fs * 2.0)
                x0 = col_x[col] + rng.randint(0, max(1, col_w[col] - ww))
            elif role == "tabitem":
                ww = rng.randint(110, 180)
                hh = int(fs * 2.0)
                x0 = col_x[col] + rng.randint(0, max(1, col_w[col] - ww))
            else:
                ww = rng.randint(230, 340)
                hh = int(fs * 1.9)
                x0 = col_x[col] + rng.randint(0, max(1, col_w[col] - ww))
            if y + hh > H0 - 16:
                break
            s = (f"left:{x0}px;top:{y}px;width:{ww}px;height:{hh}px;background:{th['panel']};color:{th['text']};"
                 f"border:1px solid {th['border']};font:{max(14, fs - 1)}px 'Microsoft YaHei','Segoe UI',sans-serif;"
                 f"display:flex;align-items:center;justify-content:center;box-sizing:border-box")
            parts.append(f'<div style="{s}">{w}</div>')
            controls.append({"text": w, "role": role, "rect": [x0, y, ww, hh]})
            y += hh + rng.randint(8, 18)
    # optional modal dialog overlay
    if rng.random() < 0.65:
        dw = rng.randint(820, 1100)
        dh = rng.randint(420, 620)
        dx = rng.randint(560, max(561, W0 - dw - 80))
        dy = rng.randint(220, max(221, H0 - dh - 80))
        parts.append(f'<div style="position:absolute;left:{dx}px;top:{dy}px;width:{dw}px;height:{dh}px;'
                     f'background:{th["panel"]};border:2px solid {th["accent"]};box-shadow:0 12px 40px rgba(0,0,0,0.35);'
                     f'box-sizing:border-box"></div>')
        parts.append(f'<div style="position:absolute;left:{dx}px;top:{dy}px;width:{dw}px;height:44px;'
                     f'background:{th["bar"]};color:{th["bar_text"]};font:600 20px \'Segoe UI\',sans-serif;'
                     f'line-height:44px;padding-left:16px;box-sizing:border-box">Dialog</div>')
        cy = dy + 60
        n_d = rng.randint(4, 7)
        for _ in range(n_d):
            role = rng.choice(["button", "edit", "checkbox", "tabitem"])
            w = next_word()
            if role == "button":
                ww = rng.randint(120, 200)
                hh = int(fs * 2.1)
                x0 = dx + rng.randint(20, max(21, dw - ww - 20))
            elif role == "edit":
                ww = min(dw - 50, rng.randint(280, 420))
                hh = int(fs * 2.0)
                x0 = dx + 24
            elif role == "checkbox":
                ww = rng.randint(160, 260)
                hh = int(fs * 2.0)
                x0 = dx + rng.randint(20, max(21, dw - ww - 20))
            else:
                ww = rng.randint(100, 160)
                hh = int(fs * 2.0)
                x0 = dx + rng.randint(20, max(21, dw - ww - 20))
            if cy + hh > dy + dh - 12:
                break
            s = (f"left:{x0}px;top:{cy}px;width:{ww}px;height:{hh}px;background:{th['bg']};color:{th['text']};"
                 f"border:1px solid {th['accent']};font:{max(14, fs - 1)}px 'Microsoft YaHei','Segoe UI',sans-serif;"
                 f"display:flex;align-items:center;justify-content:center;box-sizing:border-box")
            parts.append(f'<div style="{s}">{w}</div>')
            controls.append({"text": w, "role": role, "rect": [x0, cy, ww, hh]})
            cy += hh + 14
    html = ("<!doctype html><html><head><meta charset='utf-8'><style>html,body{margin:0;padding:0;"
            f"width:{W0}px;height:{H0}px;background:{th['bg']};overflow:hidden}}</style></head><body>"
            + "".join(parts) + "</body></html>")
    return html, controls


def render_web_dataset(vocab):
    profile = Path(tempfile.mkdtemp(prefix="m690_chrome_"))
    pages = []
    for split, n, seed0 in [("train", N_WEB_TRAIN, 1001), ("hold", N_WEB_HOLD, 9001)]:
        out_dir = WEB_DIR / split
        out_dir.mkdir(parents=True, exist_ok=True)
        for i in range(n):
            rng = random.Random(seed0 + i)
            html, controls = make_page(rng, vocab)
            hp = out_dir / f"page_{i:03d}.html"
            pp = out_dir / f"page_{i:03d}.png"
            hp.write_text(html, encoding="utf-8")
            url = hp.resolve().as_uri()
            ok = False
            for attempt in range(2):
                cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                       f"--user-data-dir={profile}", f"--window-size={W0},{H0}", "--hide-scrollbars",
                       f"--screenshot={pp}", url]
                try:
                    subprocess.run(cmd, timeout=30, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except Exception:
                    pass
                if pp.exists():
                    try:
                        im = Image.open(pp)
                        if im.size == (W0, H0):
                            ok = True
                            break
                    except Exception:
                        pass
            if not ok:
                print(f"[web] render failed {split}/{i}", flush=True)
                continue
            pages.append({"split": split, "page": i, "screenshot": str(pp.relative_to(ROOT)).replace("\\", "/"),
                          "n_controls": len(controls), "annotations": controls})
        print(f"[web] {split} rendered {sum(1 for p in pages if p['split']==split)}/{n}", flush=True)
    # cleanup temp profile + kill leftover chrome with marker
    try:
        import psutil
        for q in psutil.process_iter(["pid", "cmdline"]):
            try:
                if str(profile) in " ".join(q.info.get("cmdline") or []):
                    q.kill()
            except Exception:
                pass
    except Exception:
        pass
    shutil.rmtree(profile, ignore_errors=True)
    return pages


def eval_web_crops(model, pages, vocab_map, dev, rng, n_anns=WEB_HOLD_EVAL_ANNS):
    hold_pages = [p for p in pages if p["split"] == "hold"]
    # build bank
    bank = []
    samples = []
    for si, pg in enumerate(hold_pages):
        im = Image.open(ROOT / pg["screenshot"]).convert("RGB")
        bank.append(torch.from_numpy(np.asarray(im)).permute(2, 0, 1))
        for a in pg["annotations"]:
            lab = a["text"]
            if lab not in vocab_map:
                continue
            samples.append({"screen": si, "page": pg["page"], "label": lab, "word_idx": vocab_map[lab],
                            "rect": a["rect"], "role": a["role"]})
    if len(samples) > n_anns:
        sel = sorted(rng.choice(len(samples), size=n_anns, replace=False).tolist())
        samples = [samples[i] for i in sel]
    crops = []
    for smp in samples:
        for _ in range(EVAL_CROPS_PER_ANN):
            r = M687.sample_crop_fixed(rng, smp["rect"])
            if r is None:
                continue
            x0, y0, box = r
            crops.append({"screen": smp["screen"], "app": "web", "state": f"page_{smp['page']}",
                          "set": "m690web", "label": smp["label"], "word_idx": smp["word_idx"],
                          "x0": x0, "y0": y0, "box": box,
                          "area_frac": round((box[2] * box[3]) / (CW * CH), 6)})
    bank2 = torch.stack(bank) if bank else torch.empty((0, 3, H0, W0), dtype=torch.uint8)
    ev = M687.eval_crops(model, bank2, crops, dev)
    ev["n_hold_pages"] = len(hold_pages)
    ev["n_std_annotations_matched"] = len(samples)
    return ev


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    ck687 = torch.load(str(M687_CKPT), map_location="cpu", weights_only=False)
    vocab = list(ck687["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    V = len(vocab)
    print(f"[vocab] from M687 ckpt V={V}", flush=True)
    t_web = time.time()
    pages = render_web_dataset(vocab)
    stats = {
        "n_pages": len(pages),
        "pages_by_split": dict(Counter(p["split"] for p in pages)),
        "controls_by_split": dict(Counter(p["split"] for p in pages for _ in p["annotations"])),
        "controls_total": sum(len(p["annotations"]) for p in pages),
    }
    print("[web stats]", json.dumps(stats, ensure_ascii=False), "seconds", round(time.time() - t_web, 1), flush=True)
    OUT_WEB.write_text(json.dumps({"status": "ok", "meta": {"note": "M690 Chrome headless rendered local HTML "
                                                              "web-GUI dataset (2560x1440, real fonts, exact CSS "
                                                              "boxes, M687 vocab80 labels)",
                                                             "render_seconds": round(time.time() - t_web, 1)},
                                   "stats": stats, "pages": pages}, ensure_ascii=False, indent=1), encoding="utf-8")
    # ---- merged training data: real M679-M686 + web train pages ----
    screens = M687.load_all_screens()
    real_bank, real_samples = M687.load_bank(screens, vmap)
    real_train = [s for s in real_samples if not s["is_holdout"]]
    hold_s = [s for s in real_samples if s["is_holdout"]]
    n_real_screens = len(screens)
    web_train_pages = [p for p in pages if p["split"] == "train"]
    web_bank = torch.empty((len(web_train_pages), 3, H0, W0), dtype=torch.uint8)
    web_train = []
    for wi, pg in enumerate(web_train_pages):
        im = Image.open(ROOT / pg["screenshot"]).convert("RGB")
        web_bank[wi] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)
        for a in pg["annotations"]:
            lab = a["text"]
            if lab not in vmap:
                continue
            web_train.append({"screen": n_real_screens + wi, "app": "web", "state": f"page_{pg['page']}",
                              "set": "m690web", "label": lab, "word_idx": vmap[lab], "role": a["role"],
                              "rect": a["rect"], "is_holdout": False})
    bank = torch.cat([real_bank, web_bank], dim=0)
    train_s = real_train + web_train
    print(f"[data] real_train={len(real_train)} web_train={len(web_train)} total_train={len(train_s)} "
          f"real_holdout={len(hold_s)} screens={bank.shape[0]}", flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M687.GuiGroundV5(V).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] GuiGroundV5(V={V}) params={n_params}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    gen = torch.Generator(device=dev)
    gen.manual_seed(SEED)
    rng_tr = np.random.RandomState(SEED)
    hist = []
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        n_sel = min(MAX_TRAIN_ANN_PER_EP, len(train_s))
        idx = rng_tr.choice(len(train_s), size=n_sel, replace=False)
        crops = []
        for j in idx:
            smp = train_s[int(j)]
            r = M687.sample_crop_aug(rng_tr, smp["rect"])
            if r is None:
                continue
            x0, y0, rw, rh, box = r
            crops.append({"screen": smp["screen"], "word_idx": smp["word_idx"], "x0": x0, "y0": y0,
                          "rw": rw, "rh": rh, "box": box})
        rng_tr.shuffle(crops)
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
            print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} crops={len(crops)} elapsed={round(time.time()-t_train,1)}s",
                  flush=True)
    train_sec = round(time.time() - t_train, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV5", "n_params": n_params,
                "vocab": vocab, "vocab_map": vmap, "crop": [CW, CH], "cell": CELL,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m690_crop_v7"}, CKPT)
    print(f"[train] done {train_sec}s", flush=True)
    # ---- eval: same real holdout/train crops as M687 ----
    eval_rng = np.random.RandomState(SEED + 29)
    hold_crops = M687.make_eval_crops(hold_s, eval_rng)
    tr_samp = real_train
    if len(tr_samp) > TRAIN_EVAL_SAMPLE_ANNS:
        sel = sorted(eval_rng.choice(len(tr_samp), size=TRAIN_EVAL_SAMPLE_ANNS, replace=False).tolist())
        tr_samp = [tr_samp[i] for i in sel]
    train_crops = M687.make_eval_crops(tr_samp, eval_rng)
    ev_hold = M687.eval_crops(model, bank, hold_crops, dev)
    ev_train = M687.eval_crops(model, bank, train_crops, dev)
    ev_web = eval_web_crops(model, pages, vmap, dev, np.random.RandomState(77))
    print("[real holdout crops]", {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")}, flush=True)
    print("[real train sanity]", {k: ev_train[k] for k in ("overall", "by_app")}, flush=True)
    print("[web holdout crops]", {k: ev_web[k] for k in ("overall", "by_app", "hit_label_counts")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M690 crop v7: Chrome headless local HTML web-GUI train pages (60) merged with real app "
                            "annotations (M679+M683+M685+M686 = 77 screens/1876 train) vocab80; GuiGroundV5 197,360 "
                            "params M687 config 35ep batch32 lr1e-3 seed0; eval same real SumatraPDF holdout crops "
                            "as M687 + real train sanity + web holdout pages crops; 1 train, 0 collection",
                    "vocab_size": V, "params": n_params, "train_seconds": train_sec,
                    "web_render_seconds": round(t_web - t_all, 1), "elapsed_seconds": round(time.time() - t_all, 1),
                    "epochs": EPOCHS, "batch": BATCH, "lr": LR, "pos_weight": POS_W,
                    "n_real_train": len(real_train), "n_web_train": len(web_train),
                    "n_holdout_real": len(hold_s), "n_web_pages": len(pages),
                    "web_stats": stats, "loss_history": hist},
           "results": {"real_holdout_sumatrapdf_crops": {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")},
                       "real_train_crops_sanity": {k: ev_train[k] for k in ("overall", "by_app", "hit_label_counts")},
                       "web_holdout_crops": {k: ev_web[k] for k in ("overall", "by_app", "hit_label_counts",
                                                                    "n_hold_pages", "n_std_annotations_matched")}},
           "hits": {"real_holdout": ev_hold["hits_sample"], "web_holdout": ev_web["hits_sample"]},
           "verdict": "690-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 690-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
