"""M207: high-resolution tiled 10^8 student + 1102 GT + GPT2-wte text embedding.

Prereg: results/paper/M207_PREREG.md
- Audit set: 216 real QGIS rows, teacher A1/A3u cached; 4 task groups LOOCV.
- Extra GT: 1102 m1d_train rows (click params -> image coords), excluding any m1d row sharing
  the held-out task prefix or screenshot path in each fold.
- Vision student: frozen ViT-base-224 on tiled inputs: full image 4x2 tiles (384x432 -> 224),
  512 refiner crop 2x2 tiles (256 -> 224). Text: frozen GPT2 wte mean embedding (768-d).
- Heads: coarse 6912->128->128->2; refiner 3840->128->128->2; smooth-L1 on normalized coords.
- Cascade: student coarse -> 512 crop at coarse point -> refiner -> full point; hit @rect_img.
"""
import hashlib
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import (AutoTokenizer, GPT2Model, ViTModel)  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
PRED = ART / "audit_predictions"
VIT_SNAP = sorted((ROOT / "artifacts/hf_cache/models--google--vit-base-patch16-224/snapshots").glob("*"))[0]
GPT2_SNAP = sorted((ROOT / "artifacts/hf_cache/models--gpt2/snapshots").glob("*"))[0]
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
CACHE = ART / "m207_feats.npz"


def img_tensor(img, size=224):
    im = img.convert("RGB").resize((size, size), Image.BICUBIC)
    a = np.asarray(im, dtype=np.float32) / 255.0
    a = (a - MEAN) / STD
    return np.transpose(a, (2, 0, 1))


def crop512(img, cx, cy, size=512):
    W, H = img.size
    half = size // 2
    x0 = max(0, min(W - 1, int(cx) - half))
    y0 = max(0, min(H - 1, int(cy) - half))
    x1 = min(W, x0 + size)
    y1 = min(H, y0 + size)
    x0 = max(0, x1 - size)
    y0 = max(0, y1 - size)
    return img.crop((x0, y0, x1, y1)), (x0, y0, x1 - x0, y1 - y0)


def extract_tiled(vit, images, grid, chunk=16, batch=64):
    cols, rows = grid
    ntiles = cols * rows
    outs = []
    t0 = time.time()
    for ci in range(0, len(images), chunk):
        chunk_imgs = images[ci:ci + chunk]
        tensors = []
        for im in chunk_imgs:
            W, H = im.size
            tw, th = W // cols, H // rows
            for r in range(rows):
                for c in range(cols):
                    x0, y0 = c * tw, r * th
                    x1 = W if c == cols - 1 else (c + 1) * tw
                    y1 = H if r == rows - 1 else (r + 1) * th
                    tensors.append(img_tensor(im.crop((x0, y0, x1, y1))))
        arr = np.stack(tensors)
        res = []
        with torch.no_grad():
            for j in range(0, len(arr), batch):
                x = torch.from_numpy(arr[j:j + batch]).half().to("cuda")
                y = vit(pixel_values=x).last_hidden_state[:, 0].float().cpu().numpy()
                res.append(y)
        res = np.concatenate(res, axis=0).reshape(len(chunk_imgs), ntiles * 768)
        outs.append(res)
        if (ci // chunk) % 10 == 0:
            print(f"  [tiles {grid}] {min(ci + chunk, len(images))}/{len(images)} {time.time() - t0:.0f}s", flush=True)
    return np.concatenate(outs, axis=0).astype(np.float32)


def instr_embed(unique_instrs):
    tok = AutoTokenizer.from_pretrained(str(GPT2_SNAP), local_files_only=True)
    tok.pad_token = tok.eos_token
    gm = GPT2Model.from_pretrained(str(GPT2_SNAP), local_files_only=True)
    wte = gm.wte.weight.detach().cpu().numpy().astype(np.float32)
    items = list(unique_instrs)
    enc = tok(items, padding=True, truncation=True, max_length=48, return_tensors="pt", add_special_tokens=False)
    ids, mask = enc["input_ids"].numpy(), enc["attention_mask"].numpy()
    out = {}
    for i, s in enumerate(items):
        n = max(int(mask[i].sum()), 1)
        v = wte[ids[i][:n]].mean(axis=0)
        out[s] = v.astype(np.float32)
    print(f"[text] GPT2 wte embeddings for {len(items)} unique instructions dim={wte.shape[1]}", flush=True)
    return out


class Head(nn.Module):
    def __init__(self, dim, hidden=128):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(dim, hidden), nn.ReLU(), nn.Dropout(0.2),
                                 nn.Linear(hidden, hidden), nn.ReLU(), nn.Linear(hidden, 2))

    def forward(self, x):
        return self.net(x)


def train_head(X, Y, seed=20261216, epochs=200, lr=1e-3, wd=1e-3):
    torch.manual_seed(seed)
    mu = X.mean(axis=0)
    sd = X.std(axis=0) + 1e-6
    model = Head(X.shape[1], 128).cuda()
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    xt = torch.tensor((X - mu) / sd, dtype=torch.float32, device="cuda")
    yt = torch.tensor(Y, dtype=torch.float32, device="cuda")
    model.train()
    for _ in range(epochs):
        opt.zero_grad()
        loss = nn.functional.smooth_l1_loss(model(xt), yt, beta=0.05)
        loss.backward()
        opt.step()
    model.eval()
    return model, mu, sd


def predict_head(bundle, X):
    model, mu, sd = bundle
    with torch.no_grad():
        xt = torch.tensor((X - mu) / sd, dtype=torch.float32, device="cuda")
        return model(xt).cpu().numpy()


def main():
    t_all = time.time()
    man = json.load(open(ART / "audit_manifest.json", encoding="utf-8"))
    a1 = {r["id"]: r for r in json.load(open(PRED / "layered_A1.json", encoding="utf-8"))["rows"]}
    a3 = {r["id"]: r for r in json.load(open(PRED / "layered_A3u1024.json", encoding="utf-8"))["rows"]}
    audit = []
    for r in man["rows"]:
        pa, pb = a1.get(r["id"], {}), a3.get(r["id"], {})
        if pa.get("px") is None or pb.get("px") is None:
            continue
        W, H = r["image_size"]
        L, T, R, B = r["rect_img"]
        task = r.get("task") or r["id"].split(":")[0]
        audit.append({"id": r["id"], "task": task, "image": r["image"], "instr": r["instruction"],
                      "W": W, "H": H, "rect": [L, T, R, B],
                      "a1_px": [float(v) for v in pa["px"]], "a3_px": [float(v) for v in pb["px"]]})
    m1d = json.load(open(ROOT / "results/computer_use/m1d_train.json", encoding="utf-8"))
    gt = []
    for i, r in enumerate(m1d):
        p = r["params"]
        path = Path(r["screenshot"])
        if not path.exists():
            continue
        W, H = Image.open(path).size
        sw, sh = r["screen"][:2]
        gx, gy = p["x"] * W / sw, p["y"] * H / sh
        gt.append({"id": r["id"], "prefix": r["id"].split(":")[0], "image": str(path),
                   "instr": r["instruction"], "W": W, "H": H, "gt_px": [gx, gy]})
    print(f"[data] audit={len(audit)} m1d_gt={len(gt)} task_groups={sorted({r['task'] for r in audit})}", flush=True)

    # teacher A1 offset distribution relative to target rect center (image coords)
    offsets = []
    for r in audit:
        L, T, R, B = r["rect"]
        cx, cy = (L + R) / 2.0, (T + B) / 2.0
        offsets.append((r["a1_px"][0] - cx, r["a1_px"][1] - cy))
    rng = np.random.RandomState(20261216)
    gt_samples = []
    for i, r in enumerate(gt):
        dx, dy = offsets[rng.randint(0, len(offsets))]
        # shrink offset slightly to keep target inside 512 crop more often
        dx, dy = dx * 0.8, dy * 0.8
        cx, cy = r["gt_px"][0] + dx, r["gt_px"][1] + dy
        W, H = r["W"], r["H"]
        half = 256
        x0 = max(0, min(W - 1, int(cx) - half)); y0 = max(0, min(H - 1, int(cy) - half))
        x1 = min(W, x0 + 512); y1 = min(H, y0 + 512)
        x0 = max(0, x1 - 512); y0 = max(0, y1 - 512)
        rx, ry = (r["gt_px"][0] - x0) / (x1 - x0), (r["gt_px"][1] - y0) / (y1 - y0)
        r["crop_center"] = (cx, cy)
        r["rel"] = [rx, ry]
        r["rel_valid"] = bool(0.0 <= rx <= 1.0 and 0.0 <= ry <= 1.0)
    print(f"[data] m1d jitter crops valid_rel={sum(r['rel_valid'] for r in gt)}/{len(gt)}", flush=True)

    # load/check feature cache
    use_cache = False
    if CACHE.exists():
        try:
            z = np.load(CACHE)
            if z["audit_full"].shape[0] == len(audit) and z["m1d_full"].shape[0] == len(gt):
                use_cache = True
                print("[cache] loaded", CACHE.name, flush=True)
        except Exception as e:  # noqa: BLE001
            print("[cache] unusable", e, flush=True)
    if use_cache:
        audit_full = z["audit_full"].astype(np.float32)
        m1d_full = z["m1d_full"].astype(np.float32)
        audit_crop = z["audit_crop"].astype(np.float32)
        m1d_crop = z["m1d_crop"].astype(np.float32)
    else:
        vit = ViTModel.from_pretrained(str(VIT_SNAP), local_files_only=True,
                                       torch_dtype=torch.float16).to("cuda").eval()
        print(f"[vit] loaded {time.time() - t_all:.1f}s", flush=True)
        # full images 4x2 tiles
        audit_imgs = [Image.open(r["image"]).convert("RGB") for r in audit]
        m1d_imgs = [Image.open(r["image"]).convert("RGB") for r in gt]
        print("[feat] audit full 4x2...", flush=True)
        audit_full = extract_tiled(vit, audit_imgs, (4, 2))
        print("[feat] m1d full 4x2...", flush=True)
        m1d_full = extract_tiled(vit, m1d_imgs, (4, 2))
        # audit teacher-A1 crops 2x2
        audit_crops = []
        for r, im in zip(audit, audit_imgs):
            c, box = crop512(im, r["a1_px"][0], r["a1_px"][1], 512)
            audit_crops.append(c)
            r["a1_box"] = box
            x0, y0, w, h = box
            r["a3_rel"] = [(r["a3_px"][0] - x0) / w, (r["a3_px"][1] - y0) / h]
        print("[feat] audit teacher crops 2x2...", flush=True)
        audit_crop = extract_tiled(vit, audit_crops, (2, 2))
        # m1d jitter crops 2x2
        m1d_crops = []
        valid_idx = []
        for i, (r, im) in enumerate(zip(gt, m1d_imgs)):
            c, box = crop512(im, r["crop_center"][0], r["crop_center"][1], 512)
            m1d_crops.append(c)
        print("[feat] m1d jitter crops 2x2...", flush=True)
        m1d_crop = extract_tiled(vit, m1d_crops, (2, 2))
        np.savez_compressed(CACHE, audit_full=audit_full.astype(np.float16),
                            m1d_full=m1d_full.astype(np.float16),
                            audit_crop=audit_crop.astype(np.float16),
                            m1d_crop=m1d_crop.astype(np.float16))
        print(f"[cache] saved {CACHE.name} ({time.time() - t_all:.0f}s)", flush=True)

    # audit a3_rel / a1_box need restore if cache loaded
    if use_cache:
        # recompute boxes cheaply
        for r in audit:
            im = Image.open(r["image"]).convert("RGB")
            c, box = crop512(im, r["a1_px"][0], r["a1_px"][1], 512)
            r["a1_box"] = box
            x0, y0, w, h = box
            r["a3_rel"] = [(r["a3_px"][0] - x0) / w, (r["a3_px"][1] - y0) / h]

    # text embeddings
    uniq = {r["instr"] for r in audit} | {r["instr"] for r in gt}
    txt = instr_embed(uniq)
    audit_txt = np.stack([txt[r["instr"]] for r in audit])
    m1d_txt = np.stack([txt[r["instr"]] for r in gt])
    audit_X_full = np.concatenate([audit_full, audit_txt], axis=1)
    m1d_X_full = np.concatenate([m1d_full, m1d_txt], axis=1)
    audit_X_crop = np.concatenate([audit_crop, audit_txt], axis=1)
    m1d_X_crop = np.concatenate([m1d_crop, m1d_txt], axis=1)
    print(f"[x] coarse dim={audit_X_full.shape[1]} refiner dim={audit_X_crop.shape[1]}", flush=True)

    # LOOCV over task groups
    groups = sorted({r["task"] for r in audit})
    per_row, fold_rows = [], []
    # cache loaded ViT for cascade test crops
    vit = ViTModel.from_pretrained(str(VIT_SNAP), local_files_only=True,
                                   torch_dtype=torch.float16).to("cuda").eval()
    for g in groups:
        tr_a = [i for i, r in enumerate(audit) if r["task"] != g]
        te_a = [i for i, r in enumerate(audit) if r["task"] == g]
        test_screens = {str(audit[i]["image"]).lower() for i in te_a}
        tr_g = [i for i, r in enumerate(gt)
                if r["prefix"] != g and str(r["image"]).lower() not in test_screens]
        # coarse data: teacher A1 targets + GT clicks
        Xco = np.concatenate([audit_X_full[tr_a], m1d_X_full[tr_g]], axis=0)
        Yco = np.array([[audit[i]["a1_px"][0] / audit[i]["W"], audit[i]["a1_px"][1] / audit[i]["H"]] for i in tr_a] +
                       [[gt[i]["gt_px"][0] / gt[i]["W"], gt[i]["gt_px"][1] / gt[i]["H"]] for i in tr_g],
                      dtype=np.float32)
        coarse = train_head(Xco, Yco)
        # refiner data: teacher A3u rel + GT jitter rel (valid only)
        tr_g_ref = [i for i in tr_g if gt[i]["rel_valid"]]
        Xrf = np.concatenate([audit_X_crop[tr_a], m1d_X_crop[tr_g_ref]], axis=0)
        Yrf = np.array([audit[i]["a3_rel"] for i in tr_a] + [gt[i]["rel"] for i in tr_g_ref], dtype=np.float32)
        refine = train_head(Xrf, Yrf)
        # test coarse
        cp = predict_head(coarse, audit_X_full[te_a])
        # test cascade crops
        stu_crops, stu_boxes = [], []
        for i, p in zip(te_a, cp):
            r = audit[i]
            im = Image.open(r["image"]).convert("RGB")
            c, box = crop512(im, p[0] * r["W"], p[1] * r["H"], 512)
            stu_crops.append(c)
            stu_boxes.append(box)
        stu_feat = extract_tiled(vit, stu_crops, (2, 2))
        stu_X = np.concatenate([stu_feat, audit_txt[te_a]], axis=1)
        sp = predict_head(refine, stu_X)
        # oracle-crop refiner on teacher-A1 crops
        op = predict_head(refine, audit_X_crop[te_a])
        def hit_of(px, r):
            L, T, R, B = r["rect"]
            return bool(L <= px[0] <= R and T <= px[1] <= B)
        fr = []
        for j, i in enumerate(te_a):
            r = audit[i]
            W, H = r["W"], r["H"]
            coarse_px = [float(cp[j][0] * W), float(cp[j][1] * H)]
            x0, y0, w, h = stu_boxes[j]
            casc_px = [float(x0 + sp[j][0] * w), float(y0 + sp[j][1] * h)]
            x0t, y0t, wt, ht = r["a1_box"]
            oracle_px = [float(x0t + op[j][0] * wt), float(y0t + op[j][1] * ht)]
            rec = {"id": r["id"], "fold": g, "task": r["task"],
                   "coarse_hit": hit_of(coarse_px, r), "oracle_ref_hit": hit_of(oracle_px, r),
                   "cascade_hit": hit_of(casc_px, r),
                   "teacher_a1_hit": hit_of(r["a1_px"], r), "teacher_a3_hit": hit_of(r["a3_px"], r),
                   "coarse_px": [round(v, 1) for v in coarse_px],
                   "cascade_px": [round(v, 1) for v in casc_px],
                   "oracle_px": [round(v, 1) for v in oracle_px]}
            per_row.append(rec)
            fr.append(rec)
        def rate(key, rs=fr):
            return round(sum(1 for x in rs if x[key]) / max(len(rs), 1), 3)
        rr = {"fold_group": g, "n_test": len(te_a), "n_train_audit": len(tr_a), "n_train_gt": len(tr_g),
              "gt_refiner_valid": len(tr_g_ref), "coarse_hit": rate("coarse_hit"),
              "oracle_ref_hit": rate("oracle_ref_hit"), "cascade_hit": rate("cascade_hit"),
              "teacher_a1_hit": rate("teacher_a1_hit"), "teacher_a3_hit": rate("teacher_a3_hit")}
        fold_rows.append(rr)
        print("[fold]", rr, flush=True)

    n = len(per_row)
    def overall(key):
        return sum(1 for x in per_row if x[key]) / max(n, 1)
    res = {"meta": {"rows": n, "task_groups": groups, "backbone": "ViT-base-224 frozen tiled + GPT2 wte mean (86M+38.6M) + MLP heads",
                    "coarse_tiles": "4x2", "refine_tiles": "2x2 of 512 crop", "teacher": "A1/A3u cached",
                    "gt_rows": len(gt), "seconds": round(time.time() - t_all, 1)},
           "overall": {"n": n, "coarse_hit": round(overall("coarse_hit"), 4),
                       "oracle_ref_hit": round(overall("oracle_ref_hit"), 4),
                       "cascade_hit": round(overall("cascade_hit"), 4),
                       "teacher_a1_hit": round(overall("teacher_a1_hit"), 4),
                       "teacher_a3_hit": round(overall("teacher_a3_hit"), 4)},
           "folds": fold_rows,
           "pass_strong": bool(overall("cascade_hit") >= 0.50 and overall("oracle_ref_hit") >= 0.55),
           "partial": bool(0.30 <= overall("cascade_hit") < 0.50),
           "fail": bool(overall("cascade_hit") < 0.30),
           "per_row": per_row}
    out = ROOT / "results/computer_use/m207_highres_distillation.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", res["overall"], "strong", res["pass_strong"], "partial", res["partial"], "fail", res["fail"], flush=True)
    print(f"[out] {out}", flush=True)


if __name__ == "__main__":
    main()
