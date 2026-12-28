"""M678: non-canvas screenshot-only GUI grounding v2 - per-word independent heatmap heads
(46 channels), stride-4 fine heatmap (128x72, cell=4px at 512x288), photometric online
augmentation, 30 epochs seed0. Reuses M677 synthetic dataset (train 3000/hold 500);
evaluates synthetic holdout + M676 real-app zero-shot transfer (no real training/tuning).
1 training run, 0 collection. Prereg: results/paper/M678_PREREG.md.
"""
import json
import random
import re
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m678_gui_ground_v2.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m678.pt"
M676 = ROOT / "results/computer_use/m676_grounding_dataset.json"
SYNTH = ROOT / "artifacts/computer_use/m5v/synth_gui/m677"
W, H = 512, 288
CELL = 4
GW, GH = W // CELL, H // CELL  # 128 x 72
EPOCHS = 30
BATCH = 64
SEED = 0
V = 46  # must match M677 vocab size (loaded from manifest word_idx max+1 check)

WORDS_FALLBACK = ["文件", "编辑", "查看", "插入", "格式", "工具", "表格", "窗口", "帮助", "取消", "确定", "保存",
                  "打开", "打印", "关闭", "设置", "搜索", "新建", "属性", "另存为", "File", "Edit", "View",
                  "Insert", "Format", "Tools", "Help", "Cancel", "OK", "Save", "Open", "Print", "Close",
                  "Settings", "Search", "New", "Properties", "Save As", "Name", "Search...", "Remember",
                  "Auto Save", "Recent", "Documents", "General", "Advanced"]


class GuiGroundV2(nn.Module):
    def __init__(self, vocab=V):
        super().__init__()
        self.enc = nn.Sequential(
            nn.Conv2d(3, 24, 5, stride=2, padding=2), nn.ReLU(inplace=True),   # 144x256
            nn.Conv2d(24, 32, 3, stride=2, padding=1), nn.ReLU(inplace=True),  # 72x128
            nn.Conv2d(32, 48, 3, stride=1, padding=1), nn.ReLU(inplace=True),
            nn.Conv2d(48, 64, 3, stride=1, padding=1), nn.ReLU(inplace=True),
        )
        self.head = nn.Conv2d(64, vocab, 1)

    def forward(self, img):
        return self.head(self.enc(img))  # [B,V,GH,GW]


def boxes_to_target(boxes):
    B = boxes.shape[0]
    cx = (boxes[:, 0] + boxes[:, 2] / 2.0) / CELL
    cy = (boxes[:, 1] + boxes[:, 3] / 2.0) / CELL
    ys = torch.arange(GH, device=boxes.device, dtype=torch.float32).view(1, GH, 1)
    xs = torch.arange(GW, device=boxes.device, dtype=torch.float32).view(1, 1, GW)
    return torch.exp(-((xs - cx.view(B, 1, 1)) ** 2 + (ys - cy.view(B, 1, 1)) ** 2) / (2 * 1.0 ** 2))


def load_recs(name):
    p = SYNTH / f"{name}_manifest.json"
    recs = json.loads(p.read_text(encoding="utf-8"))
    return recs


def load_imgs(recs):
    imgs = torch.empty((len(recs), 3, H, W), dtype=torch.uint8)
    for i, r in enumerate(recs):
        im = Image.open(ROOT / r["image"]).convert("RGB")
        imgs[i] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)
    return imgs


def norm(x):
    return x.float().div(255.0).sub(0.5).div(0.5)


def augment(x, gen):
    # x: [B,3,H,W] normalized; per-sample brightness scale 0.8-1.2 + gaussian noise sigma 0.02
    B = x.shape[0]
    scales = torch.empty(B, 1, 1, 1, device=x.device).uniform_(0.8, 1.2, generator=gen)
    noise = torch.randn(x.shape, device=x.device, generator=gen) * 0.02
    return x * scales + noise


def eval_synth(model, imgs, recs, dev, bs=64):
    model.eval()
    hits, rows = 0, []
    with torch.no_grad():
        for i in range(0, len(recs), bs):
            x = norm(imgs[i:i + bs]).to(dev)
            widx = torch.tensor([r["word_idx"] for r in recs[i:i + bs]], device=dev)
            logits = model(x)  # [B,V,GH,GW]
            sel = logits[torch.arange(logits.shape[0], device=dev), widx]  # [B,GH,GW]
            pred = sel.view(sel.shape[0], -1).argmax(dim=1).cpu().numpy()
            for k, r in enumerate(recs[i:i + bs]):
                row_, col_ = divmod(int(pred[k]), GW)
                px = (col_ + 0.5) * CELL
                py = (row_ + 0.5) * CELL
                bx, by, bw, bh = r["box"]
                hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
                hits += int(hit)
                rows.append({"word": r["word"], "box": r["box"], "pred_xy": [round(px, 1), round(py, 1)],
                             "hit": hit})
    return {"n": len(rows), "hit_n": hits, "hit_rate": round(hits / max(1, len(rows)), 4)}, rows


def eval_real(model, dev):
    d = json.loads(M676.read_text(encoding="utf-8"))
    vocab_map = {w.lower(): i for i, w in enumerate(WORDS_FALLBACK)}

    def match_vocab(t):
        s = (t or "").split("\t")[0].strip()
        for suf in ["...", "…"]:
            if s.endswith(suf):
                s = s[:-len(suf)].strip()
        s2 = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
        for cand in (s, s2, s2.replace("&", "").strip()):
            k = cand.lower()
            if k in vocab_map:
                return vocab_map[k], WORDS_FALLBACK[vocab_map[k]]
        return None, None

    rows = []
    for sc in d["screens"]:
        img = Image.open(ROOT / sc["screenshot"]).convert("RGB").resize((W, H), Image.BILINEAR)
        x = norm(torch.from_numpy(np.asarray(img)).permute(2, 0, 1)).unsqueeze(0).to(dev)
        with torch.no_grad():
            logits = model(x)[0]  # [V,GH,GW]
        sx, sy = W / 2560.0, H / 1440.0
        for a in sc["annotations"]:
            wi, wmatch = match_vocab(a["text"])
            if wi is None:
                continue
            hm = logits[wi]
            gi = int(hm.view(-1).argmax().item())
            row_, col_ = divmod(gi, GW)
            px = (col_ + 0.5) * CELL
            py = (row_ + 0.5) * CELL
            rx, ry, rw, rh = a["rect"]
            bx, by, bw, bh = rx * sx, ry * sy, rw * sx, rh * sy
            hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
            rows.append({"app": sc["app"], "state": sc["state"], "text": a["text"], "vocab_word": wmatch,
                         "role": a["role"], "box_scaled": [round(bx, 1), round(by, 1), round(bw, 1), round(bh, 1)],
                         "pred_xy": [round(px, 1), round(py, 1)], "hit": hit,
                         "area_frac": round((bw * bh) / (W * H), 5)})
    n = len(rows)
    hits = sum(1 for r in rows if r["hit"])
    by_app = {}
    for app in sorted({r["app"] for r in rows}):
        sub = [r for r in rows if r["app"] == app]
        by_app[app] = {"n": len(sub), "hit": sum(1 for r in sub if r["hit"])}
    holdout_apps = {"sumatrapdf", "explorer"}
    ho = [r for r in rows if r["app"] in holdout_apps]
    tr = [r for r in rows if r["app"] not in holdout_apps]
    hit_list = [r for r in rows if r["hit"]]
    top_left = sum(1 for r in hit_list if r["pred_xy"][0] < 20 and r["pred_xy"][1] < 20)
    return {"n_matched": n, "hit_n": hits, "hit_rate": round(hits / max(1, n), 4),
            "chance_area_frac_mean": None if not rows else round(float(np.mean([r["area_frac"] for r in rows])), 5),
            "by_app": by_app,
            "holdout_apps": {"n": len(ho), "hit": sum(1 for r in ho if r["hit"]),
                             "hit_rate": round(sum(1 for r in ho if r["hit"]) / max(1, len(ho)), 4)},
            "train_apps": {"n": len(tr), "hit": sum(1 for r in tr if r["hit"]),
                           "hit_rate": round(sum(1 for r in tr if r["hit"]) / max(1, len(tr)), 4)},
            "n_hits_top_left_coincidence": top_left,
            "rows_sample": rows[:150]}


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    train_recs = load_recs("train")
    hold_recs = load_recs("hold")
    Vv = max(r["word_idx"] for r in train_recs + hold_recs) + 1
    assert Vv == V, Vv
    print(f"[data] train={len(train_recs)} hold={len(hold_recs)} vocab={Vv}", flush=True)
    t0 = time.time()
    x_train = load_imgs(train_recs)
    x_hold = load_imgs(hold_recs)
    print(f"[load] tensors {tuple(x_train.shape)} {round(time.time()-t0,1)}s", flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = GuiGroundV2(V).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] params={n_params} dev={dev}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    w_idx_tr = torch.tensor([r["word_idx"] for r in train_recs], dtype=torch.long)
    box_tr = torch.tensor([r["box"] for r in train_recs], dtype=torch.float32)
    pos_weight = torch.tensor([20.0], device=dev)
    gen = torch.Generator(device=dev)
    gen.manual_seed(SEED)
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
            xb = augment(xb, gen)
            wb = w_idx_tr[idx].to(dev)
            tgt = boxes_to_target(box_tr[idx].to(dev))
            logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), wb]
            loss = F.binary_cross_entropy_with_logits(sel, tgt, pos_weight=pos_weight)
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
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV2", "n_params": n_params,
                "vocab": WORDS_FALLBACK, "canvas": [W, H], "cell": CELL, "epochs": EPOCHS,
                "batch": BATCH, "lr": 1e-3, "pos_weight": 20.0, "version": "m678_gui_ground_v2"}, CKPT)
    syn_m, syn_rows = eval_synth(model, x_hold, hold_recs, dev)
    print("[synth holdout]", syn_m, flush=True)
    real = eval_real(model, dev)
    print("[real transfer]", {k: real[k] for k in ("n_matched", "hit_n", "hit_rate", "chance_area_frac_mean",
                                                   "by_app", "holdout_apps", "train_apps",
                                                   "n_hits_top_left_coincidence")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M678 non-canvas screenshot-only GUI grounding v2: per-word 46-channel independent heatmap "
                            "head + stride-4 fine heatmap (128x72, cell 4px) + photometric augmentation; reuse M677 "
                            "synthetic train 3000/hold 500 (512x288, 46 words); 30 epochs batch64 lr1e-3 seed0; eval "
                            "synthetic holdout + M676 real zero-shot transfer (no real training/tuning); 1 train, 0 collect",
                    "params": n_params, "canvas": [W, H], "cell": CELL, "epochs": EPOCHS, "batch": BATCH,
                    "train_seconds": train_s, "elapsed_seconds": round(time.time() - t_all, 1),
                    "loss_history": hist},
           "results": {"synthetic_holdout_500": syn_m, "real_zero_shot_transfer": real},
           "rows": {"synthetic_holdout_sample": syn_rows[:100], "real_sample": real["rows_sample"]},
           "verdict": "678-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 678-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
