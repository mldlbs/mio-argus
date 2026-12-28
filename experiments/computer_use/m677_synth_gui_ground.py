"""M677: procedural synthetic non-canvas GUI renderer + compact (<1e8 params) screenshot-only
control-grounding model (instruction word + screenshot -> heatmap over control center).
Train on 3000 synthetic images (exact boxes); eval synthetic holdout 500 + zero-shot transfer
to M676 real app screenshots/annotations (no real training/tuning). 1 training run, 0 collect.
Prereg: results/paper/M677_PREREG.md.
"""
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m677_synth_gui_ground.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m677.pt"
M676 = ROOT / "results/computer_use/m676_grounding_dataset.json"
SYNTH = ROOT / "artifacts/computer_use/m5v/synth_gui/m677"
W, H = 512, 288
CELL = 16
GW, GH = W // CELL, H // CELL  # 32 x 18
N_TRAIN = 3000
N_HOLD = 500
EPOCHS = 25
BATCH = 64
SEED = 0

VOCAB = [
    ("文件", "menuitem"), ("编辑", "menuitem"), ("查看", "menuitem"), ("插入", "menuitem"),
    ("格式", "menuitem"), ("工具", "menuitem"), ("表格", "menuitem"), ("窗口", "menuitem"),
    ("帮助", "menuitem"), ("取消", "button"), ("确定", "button"), ("保存", "button"),
    ("打开", "button"), ("打印", "button"), ("关闭", "button"), ("设置", "button"),
    ("搜索", "button"), ("新建", "button"), ("属性", "button"), ("另存为", "button"),
    ("File", "menuitem"), ("Edit", "menuitem"), ("View", "menuitem"), ("Insert", "menuitem"),
    ("Format", "menuitem"), ("Tools", "menuitem"), ("Help", "menuitem"), ("Cancel", "button"),
    ("OK", "button"), ("Save", "button"), ("Open", "button"), ("Print", "button"),
    ("Close", "button"), ("Settings", "button"), ("Search", "button"), ("New", "button"),
    ("Properties", "button"), ("Save As", "button"), ("Name", "edit"), ("Search...", "edit"),
    ("Remember", "checkbox"), ("Auto Save", "checkbox"), ("Recent", "listitem"),
    ("Documents", "listitem"), ("General", "tabitem"), ("Advanced", "tabitem"),
]
WORDS = [v[0] for v in VOCAB]
ROLE_OF = {v[0]: v[1] for v in VOCAB}
V = len(VOCAB)

FONT_CANDIDATES = [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf",
                   r"C:\Windows\Fonts\simsun.ttc", r"C:\Windows\Fonts\arial.ttf"]


def load_font(size):
    for fp in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(fp, size)
        except Exception:
            continue
    return ImageFont.load_default()


THEMES = [
    {"bg": (245, 245, 247), "bar": (228, 230, 235), "panel": (255, 255, 255), "text": (25, 25, 30),
     "accent": (48, 110, 220), "border": (150, 155, 165)},
    {"bg": (38, 42, 48), "bar": (55, 60, 68), "panel": (48, 52, 60), "text": (230, 232, 238),
     "accent": (90, 150, 250), "border": (100, 110, 125)},
    {"bg": (235, 242, 248), "bar": (205, 220, 235), "panel": (250, 252, 255), "text": (20, 30, 45),
     "accent": (30, 120, 180), "border": (120, 150, 180)},
    {"bg": (240, 246, 238), "bar": (215, 230, 210), "panel": (252, 255, 250), "text": (25, 40, 25),
     "accent": (50, 140, 70), "border": (130, 165, 130)},
]


def needs_cjk(text):
    return any(ord(ch) > 127 for ch in text)


def font_for(text, size):
    if needs_cjk(text):
        for fp in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\simsun.ttc"]:
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    for fp in [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\msyh.ttc"]:
        try:
            return ImageFont.truetype(fp, size)
        except Exception:
            pass
    return ImageFont.load_default()


def text_size(draw, text, font):
    b = draw.textbbox((0, 0), text, font=font)
    return b[2] - b[0], b[3] - b[1]


def draw_control(draw, theme, x, y, w, h, text, role, rng):
    bd = theme["border"]
    if role == "button":
        fill = theme["accent"] if rng.random() < 0.25 else theme["panel"]
        draw.rectangle([x, y, x + w, y + h], fill=fill, outline=bd, width=1)
        tc = (255, 255, 255) if fill == theme["accent"] else theme["text"]
    elif role == "edit":
        fill = theme["panel"]
        draw.rectangle([x, y, x + w, y + h], fill=fill, outline=bd, width=1)
        tc = theme["text"]
    elif role == "checkbox":
        fill = theme["panel"]
        draw.rectangle([x, y, x + w, y + h], fill=fill, outline=bd, width=1)
        bx = x + 3
        by = y + h // 2 - 5
        draw.rectangle([bx, by, bx + 10, by + 10], outline=bd, fill=(255, 255, 255))
        if rng.random() < 0.5:
            draw.line([bx + 2, by + 5, bx + 5, by + 8], fill=theme["accent"], width=2)
            draw.line([bx + 5, by + 8, bx + 8, by + 2], fill=theme["accent"], width=2)
        tc = theme["text"]
    elif role == "listitem":
        fill = theme["card"] if "card" in theme else theme["panel"]
        if rng.random() < 0.2:
            fill = theme["accent"]
            tc = (255, 255, 255)
        else:
            tc = theme["text"]
        draw.rectangle([x, y, x + w, y + h], fill=fill, outline=bd, width=1)
    elif role == "tabitem":
        fill = theme["panel"]
        draw.rectangle([x, y, x + w, y + h], fill=fill, outline=bd, width=1)
        tc = theme["text"]
    else:  # menuitem
        fill = theme["bar"]
        draw.rectangle([x, y, x + w, y + h], fill=fill, outline=bd, width=1)
        tc = theme["text"]
    fs = max(9, min(15, int(h * 0.55)))
    font = font_for(text, fs)
    tw, th = text_size(draw, text, font)
    tx = x + (w - tw) // 2
    ty = y + (h - th) // 2 - 1
    if role == "checkbox":
        tx = x + 17
    if role == "edit":
        tx = x + 6
    draw.text((tx, ty), text, fill=tc, font=font)


def render_scene(rng, target_word=None):
    theme = rng.choice(THEMES)
    img = Image.new("RGB", (W, H), theme["bg"])
    draw = ImageDraw.Draw(img)
    anns = []
    # window title bar
    draw.rectangle([0, 0, W, 20], fill=theme["bar"], outline=theme["border"])
    title_font = font_for("Window", 11)
    draw.text((8, 4), "App - Window", fill=theme["text"], font=title_font)
    draw.rectangle([W - 30, 3, W - 18, 15], outline=theme["border"])
    draw.rectangle([W - 16, 3, W - 4, 15], outline=theme["border"])
    # menu bar
    mb_y = 20
    mb_h = 20
    draw.rectangle([0, mb_y, W, mb_y + mb_h], fill=theme["bar"], outline=theme["border"])
    menu_words = rng.sample([w for w in WORDS if ROLE_OF[w] == "menuitem"], k=min(rng.randint(3, 6), 6))
    if target_word and ROLE_OF.get(target_word) == "menuitem" and target_word not in menu_words:
        menu_words[rng.randrange(len(menu_words))] = target_word
    mx = 3
    menu_boxes = []
    for mw in menu_words:
        mfont = font_for(mw, 12)
        tw, _ = text_size(draw, mw, mfont)
        bw = max(30, tw + 14)
        x, y, w, h = mx, mb_y + 2, bw, mb_h - 4
        draw_control(draw, theme, x, y, w, h, mw, "menuitem", rng)
        anns.append({"text": mw, "role": "menuitem", "box": [x, y, w, h]})
        menu_boxes.append((x, y, w, h))
        mx += bw + 2
        if mx > W - 60:
            break
    # optional open dropdown menu
    if rng.random() < 0.45:
        dx = rng.randint(4, max(5, W - 150))
        dy = mb_y + mb_h + 1
        li_pool = [w for w in WORDS if ROLE_OF[w] == "listitem"]
        items = rng.sample(li_pool, k=min(len(li_pool), rng.randint(2, 4)))
        if target_word and ROLE_OF.get(target_word) == "listitem" and target_word not in items:
            items[rng.randrange(len(items))] = target_word
        for it in items:
            h = 20
            w = rng.randint(70, 130)
            if dx + w > W - 4:
                w = W - 4 - dx
            draw_control(draw, theme, dx, dy, w, h, it, "listitem", rng)
            anns.append({"text": it, "role": "listitem", "box": [dx, dy, w, h]})
            dy += h + 1
    # optional dialog panel
    if rng.random() < 0.75:
        pw = rng.randint(170, 260)
        ph = rng.randint(120, 190)
        px = rng.randint(10, W - pw - 10)
        py = rng.randint(max(60, 40), max(61, H - ph - 10))
        draw.rectangle([px, py, px + pw, py + ph], fill=theme["panel"], outline=theme["border"], width=2)
        draw.rectangle([px, py, px + pw, py + 18], fill=theme["bar"], outline=theme["border"])
        draw.text((px + 6, py + 3), "Dialog", fill=theme["text"], font=font_for("Dialog", 10))
        # controls inside dialog (grid-ish)
        cw_list = [w for w in WORDS if ROLE_OF[w] in ("button", "edit", "checkbox", "tabitem")]
        n_ctrl = rng.randint(3, 6)
        chosen = []
        if target_word and ROLE_OF.get(target_word) in ("button", "edit", "checkbox", "tabitem"):
            chosen.append(target_word)
        while len(chosen) < n_ctrl:
            w = rng.choice(cw_list)
            if w not in chosen:
                chosen.append(w)
        cy = py + 24
        for cw_word in chosen:
            role = ROLE_OF[cw_word]
            if role == "button":
                bw = rng.randint(46, 86)
                bh = rng.randint(18, 24)
                bx = px + rng.randint(6, max(7, pw - bw - 6))
                by = cy
                if by + bh > py + ph - 4:
                    break
                draw_control(draw, theme, bx, by, bw, bh, cw_word, role, rng)
                anns.append({"text": cw_word, "role": role, "box": [bx, by, bw, bh]})
                cy += bh + 4
            elif role == "edit":
                bw = rng.randint(90, pw - 20)
                bh = rng.randint(18, 22)
                bx = px + 8
                by = cy
                if by + bh > py + ph - 4:
                    break
                draw_control(draw, theme, bx, by, bw, bh, cw_word, role, rng)
                anns.append({"text": cw_word, "role": role, "box": [bx, by, bw, bh]})
                cy += bh + 5
            elif role == "checkbox":
                bw = rng.randint(70, 120)
                bh = rng.randint(17, 21)
                bx = px + 8 + rng.randint(0, 20)
                by = cy
                if by + bh > py + ph - 4:
                    break
                draw_control(draw, theme, bx, by, bw, bh, cw_word, role, rng)
                anns.append({"text": cw_word, "role": role, "box": [bx, by, bw, bh]})
                cy += bh + 4
            else:  # tabitem
                bw = rng.randint(55, 90)
                bh = rng.randint(17, 21)
                bx = px + 6
                by = cy
                if by + bh > py + ph - 4:
                    break
                draw_control(draw, theme, bx, by, bw, bh, cw_word, role, rng)
                anns.append({"text": cw_word, "role": role, "box": [bx, by, bw, bh]})
                cy += bh + 6
    # ensure target word present as a control (fallback add a button/control in free lower area)
    if target_word is not None and not any(a["text"] == target_word for a in anns):
        role = ROLE_OF[target_word]
        bw = rng.randint(60, 105) if role != "edit" else rng.randint(90, 140)
        bh = rng.randint(20, 26)
        # place in bottom-left/free band with random x, y avoiding top area mostly
        bx = rng.randint(8, W - bw - 8)
        by = rng.randint(H - 40 - bh, H - bh - 8) if rng.random() < 0.5 else rng.randint(64, max(65, H // 2))
        draw_control(draw, theme, bx, by, bw, bh, target_word, role, rng)
        anns.append({"text": target_word, "role": role, "box": [bx, by, bw, bh]})
    return img, anns


def make_dataset(n, prefix, out_dir, rng, balanced=True):
    out_dir.mkdir(parents=True, exist_ok=True)
    recs = []
    for i in range(n):
        tw = WORDS[i % V] if balanced else rng.choice(WORDS)
        img, anns = render_scene(rng, target_word=tw)
        path = out_dir / f"{prefix}_{i:05d}.png"
        img.save(path)
        cand = [a for a in anns if a["text"] == tw]
        a = cand[0] if cand else None
        if a is None:
            continue
        recs.append({"image": str(path.relative_to(ROOT)).replace("\\", "/"),
                     "instruction": f"Click the '{a['text']}' {a['role']}",
                     "word": a["text"], "word_idx": WORDS.index(a["text"]), "role": a["role"],
                     "box": a["box"], "n_controls": len(anns)})
    return recs


class GuiGroundNet(nn.Module):
    def __init__(self, vocab=V, emb=32):
        super().__init__()
        self.enc = nn.Sequential(
            nn.Conv2d(3, 24, 5, stride=2, padding=2), nn.ReLU(inplace=True),
            nn.Conv2d(24, 32, 3, stride=2, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(32, 48, 3, stride=2, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(48, 64, 3, stride=2, padding=1), nn.ReLU(inplace=True),
        )
        self.emb = nn.Embedding(vocab, emb)
        self.head = nn.Sequential(
            nn.Conv2d(64 + emb, 64, 3, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(64, 1, 1),
        )

    def forward(self, img, widx):
        f = self.enc(img)
        e = self.emb(widx)[:, :, None, None].expand(-1, -1, f.shape[2], f.shape[3])
        out = self.head(torch.cat([f, e], dim=1)).squeeze(1)
        return out


def boxes_to_target(boxes):
    # boxes: tensor [B,4] x,y,w,h in 512x288 -> heatmap [B,GH,GW] gaussian sigma=1 cell
    B = boxes.shape[0]
    cx = (boxes[:, 0] + boxes[:, 2] / 2.0) / CELL
    cy = (boxes[:, 1] + boxes[:, 3] / 2.0) / CELL
    ys = torch.arange(GH, device=boxes.device, dtype=torch.float32).view(1, GH, 1)
    xs = torch.arange(GW, device=boxes.device, dtype=torch.float32).view(1, 1, GW)
    g = torch.exp(-((xs - cx.view(B, 1, 1)) ** 2 + (ys - cy.view(B, 1, 1)) ** 2) / (2 * 1.0 ** 2))
    return g


def load_synth(recs, root):
    imgs = torch.empty((len(recs), 3, H, W), dtype=torch.uint8)
    for i, r in enumerate(recs):
        im = Image.open(root / r["image"]).convert("RGB")
        imgs[i] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)
    return imgs


def norm(x):
    return x.float().div(255.0).sub(0.5).div(0.5)


def eval_synth(model, imgs, recs, dev, bs=64):
    model.eval()
    hits = 0
    rows = []
    with torch.no_grad():
        for i in range(0, len(recs), bs):
            x = norm(imgs[i:i + bs]).to(dev)
            widx = torch.tensor([r["word_idx"] for r in recs[i:i + bs]], device=dev)
            logits = model(x, widx)
            pred_cell = logits.view(logits.shape[0], -1).argmax(dim=1).cpu().numpy()
            for k, r in enumerate(recs[i:i + bs]):
                gi = int(pred_cell[k])
                row_, col_ = divmod(gi, GW)
                px = (col_ + 0.5) * CELL
                py = (row_ + 0.5) * CELL
                bx, by, bw, bh = r["box"]
                hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
                hits += int(hit)
                rows.append({"word": r["word"], "role": r["role"], "box": r["box"],
                             "pred_xy": [round(px, 1), round(py, 1)], "hit": hit})
    return {"n": len(rows), "hit_n": hits, "hit_rate": round(hits / max(1, len(rows)), 4)}, rows


def eval_real(model, dev, max_per_img=2000):
    d = json.loads(M676.read_text(encoding="utf-8"))
    vocab_map = {w.lower(): i for i, w in enumerate(WORDS)}
    # normalize real control text: strip tab shortcut, strip accelerators (&X / (X) suffix), lowercase
    def match_vocab(t):
        s = (t or "").split("\t")[0].strip()
        for suf in ["...", "…"]:
            if s.endswith(suf):
                s = s[:-len(suf)].strip()
        # remove trailing "(X)" or "(Ctrl + O)" or shortcut suffix
        import re
        s2 = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
        for cand in (s, s2):
            k = cand.lower()
            if k in vocab_map:
                return vocab_map[k], WORDS[vocab_map[k]]
        # Chinese/English menu items may have & prefix
        s3 = s2.replace("&", "").strip()
        if s3.lower() in vocab_map:
            return vocab_map[s3.lower()], WORDS[vocab_map[s3.lower()]]
        return None, None

    rows = []
    cache = {}
    for sc in d["screens"]:
        img = Image.open(ROOT / sc["screenshot"]).convert("RGB").resize((W, H), Image.BILINEAR)
        x = norm(torch.from_numpy(np.asarray(img)).permute(2, 0, 1)).unsqueeze(0).to(dev)
        per_img_hits = 0
        per_img_n = 0
        for a in sc["annotations"]:
            wi, wmatch = match_vocab(a["text"])
            if wi is None:
                continue
            with torch.no_grad():
                logits = model(x, torch.tensor([wi], device=dev))
            gi = int(logits.view(-1).argmax().item())
            row_, col_ = divmod(gi, GW)
            px = (col_ + 0.5) * CELL
            py = (row_ + 0.5) * CELL
            sx, sy = W / 2560.0, H / 1440.0
            rx, ry, rw, rh = a["rect"]
            bx, by, bw, bh = rx * sx, ry * sy, rw * sx, rh * sy
            hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
            area_frac = (bw * bh) / (W * H)
            rows.append({"app": sc["app"], "state": sc["state"], "text": a["text"], "vocab_word": wmatch,
                         "role": a["role"], "box_scaled": [round(bx, 1), round(by, 1), round(bw, 1), round(bh, 1)],
                         "pred_xy": [round(px, 1), round(py, 1)], "hit": hit, "area_frac": round(area_frac, 5)})
            per_img_hits += int(hit)
            per_img_n += 1
            if per_img_n >= max_per_img:
                break
    n = len(rows)
    hits = sum(1 for r in rows if r["hit"])
    by_app = {}
    for app in sorted({r["app"] for r in rows}):
        sub = [r for r in rows if r["app"] == app]
        by_app[app] = {"n": len(sub), "hit": sum(1 for r in sub if r["hit"])}
    holdout_apps = {"sumatrapdf", "explorer"}
    ho = [r for r in rows if r["app"] in holdout_apps]
    tr = [r for r in rows if r["app"] not in holdout_apps]
    return {
        "n_matched": n, "hit_n": hits, "hit_rate": round(hits / max(1, n), 4),
        "chance_area_frac_mean": None if not rows else round(float(np.mean([r["area_frac"] for r in rows])), 5),
        "by_app": by_app,
        "holdout_apps": {"n": len(ho), "hit": sum(1 for r in ho if r["hit"]),
                         "hit_rate": round(sum(1 for r in ho if r["hit"]) / max(1, len(ho)), 4)},
        "train_apps": {"n": len(tr), "hit": sum(1 for r in tr if r["hit"]),
                       "hit_rate": round(sum(1 for r in tr if r["hit"]) / max(1, len(tr)), 4)},
        "rows_sample": rows[:150],
        "n_vocab": V,
    }


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    SYNTH.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED + 100)
    t0 = time.time()
    train_recs = make_dataset(N_TRAIN, "train", SYNTH / "train", rng, balanced=True)
    hold_recs = make_dataset(N_HOLD, "hold", SYNTH / "hold", rng, balanced=True)
    print(f"[render] train={len(train_recs)} hold={len(hold_recs)} seconds={round(time.time()-t0,1)}", flush=True)
    (SYNTH / "train_manifest.json").write_text(json.dumps(train_recs, ensure_ascii=False), encoding="utf-8")
    (SYNTH / "hold_manifest.json").write_text(json.dumps(hold_recs, ensure_ascii=False), encoding="utf-8")
    t_load = time.time()
    x_train = load_synth(train_recs, ROOT)
    x_hold = load_synth(hold_recs, ROOT)
    print(f"[load] tensors {tuple(x_train.shape)} {round(time.time()-t_load,1)}s", flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = GuiGroundNet().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    w_idx_tr = torch.tensor([r["word_idx"] for r in train_recs], dtype=torch.long)
    box_tr = torch.tensor([r["box"] for r in train_recs], dtype=torch.float32)
    hist = []
    t_train = time.time()
    n = len(train_recs)
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(n)
        tot, nb = 0.0, 0
        for i in range(0, n, BATCH):
            idx = perm[i:i + BATCH]
            xb = norm(x_train[idx]).to(dev)
            wb = w_idx_tr[idx].to(dev)
            bb = box_tr[idx].to(dev)
            tgt = boxes_to_target(bb)
            logits = model(xb, wb)
            loss = F.binary_cross_entropy_with_logits(logits, tgt)
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        avg = round(tot / nb, 5)
        if ep == 0 or (ep + 1) % 5 == 0 or ep == EPOCHS - 1:
            hist.append({"epoch": ep + 1, "bce": avg})
            print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} elapsed={round(time.time()-t_train,1)}s", flush=True)
    train_s = round(time.time() - t_train, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundNet", "n_params": n_params,
                "vocab": VOCAB, "canvas": [W, H], "cell": CELL, "epochs": EPOCHS, "batch": BATCH,
                "lr": 1e-3, "version": "m677_synth_gui_ground"}, CKPT)
    syn_metrics, syn_rows = eval_synth(model, x_hold, hold_recs, dev)
    print("[synth holdout]", syn_metrics, flush=True)
    real = eval_real(model, dev)
    print("[real transfer]", {k: real[k] for k in ("n_matched", "hit_n", "hit_rate", "chance_area_frac_mean",
                                                   "by_app", "holdout_apps", "train_apps")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M677 procedural synthetic non-canvas GUI renderer (512x288, 46-word vocab, 4 themes, "
                            "menus/dialogs/buttons/edits/checks/lists/tabs) + compact screenshot-only GuiGroundNet "
                            "(4-layer stride2 CNN + word embedding broadcast -> 32x18 heatmap); train 3000 synthetic "
                            "images 25 epochs; eval synthetic holdout 500 + zero-shot transfer to M676 real 13 "
                            "screenshots/annotations (no real training/tuning); 1 training run, 0 collection",
                    "params": n_params, "train_seconds": train_s, "render_seconds": round(t_load - t0, 1),
                    "elapsed_seconds": round(time.time() - t_all, 1),
                    "vocab_size": V, "canvas": [W, H], "cell": CELL, "epochs": EPOCHS, "batch": BATCH,
                    "n_train": len(train_recs), "n_holdout": len(hold_recs),
                    "loss_history": hist},
           "results": {"synthetic_holdout_500": syn_metrics, "real_zero_shot_transfer": real},
           "rows": {"synthetic_holdout_sample": syn_rows[:100],
                    "real_sample": real["rows_sample"]},
           "verdict": "677-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 677-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
