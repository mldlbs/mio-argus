"""M206: distill cached GUI-Actor-2B A1/A3u active-zoom outputs into a 10^8 ViT student.

Prereg: results/paper/M206_PREREG.md
- 216 frozen real-QGIS rows (audit_manifest.json), 52 task groups, 5-fold group CV.
- Teacher A1 = layered_A1.json, teacher A3u final = layered_A3u1024.json.
- Student features: frozen ViT-base-patch16-224 CLS (86M) + hashed instruction BoW 258-d.
- coarse_mlp on full screenshot -> teacher A1 point; refine_mlp on 512 crop around
  teacher-A1 point -> teacher A3u relative point.
- Eval: target-rect hit (same criterion as layered_eval) and image-pixel distance.
"""
import hashlib
import json
import math
import re
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import ViTModel  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
PRED = ART / "audit_predictions"
VIT_SNAP = sorted((ROOT / "artifacts/hf_cache/models--google--vit-base-patch16-224/snapshots").glob("*"))[0]
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
TOK = re.compile(r"[a-z0-9]+|[\u4e00-\u9fff]")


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


def instr_feat(ins):
    s = (ins or "").lower()
    v = np.zeros(256, dtype=np.float32)
    for t in TOK.findall(s):
        h = int(hashlib.md5(t.encode("utf-8")).hexdigest()[:8], 16)
        v[h % 256] += 1.0
    n = math.sqrt(float((v * v).sum())) or 1.0
    v /= n
    return np.concatenate([v, [len(s) / 80.0, float("'" in s or "’" in s)]], axis=0).astype(np.float32)


def vit_cls(vit, images, batch=32):
    out = []
    for i in range(0, len(images), batch):
        arr = np.stack([img_tensor(im) for im in images[i:i + batch]])
        x = torch.from_numpy(arr).half().to("cuda")
        with torch.no_grad():
            y = vit(pixel_values=x).last_hidden_state[:, 0].float().cpu().numpy()
        out.append(y)
    return np.concatenate(out, axis=0)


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
    model = Head(X.shape[1], 128)
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    xt = torch.tensor((X - mu) / sd, dtype=torch.float32)
    yt = torch.tensor(Y, dtype=torch.float32)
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
        return model(torch.tensor((X - mu) / sd, dtype=torch.float32)).numpy()


def main():
    t_all = time.time()
    man = json.load(open(ART / "audit_manifest.json", encoding="utf-8"))
    a1 = {r["id"]: r for r in json.load(open(PRED / "layered_A1.json", encoding="utf-8"))["rows"]}
    a3 = {r["id"]: r for r in json.load(open(PRED / "layered_A3u1024.json", encoding="utf-8"))["rows"]}
    rows = []
    for r in man["rows"]:
        pa = a1.get(r["id"], {})
        pb = a3.get(r["id"], {})
        if pa.get("px") is None or pb.get("px") is None:
            continue
        W, H = r["image_size"]
        L, T, R, B = r["rect_img"]
        task = r.get("task") or r["id"].split(":")[0]
        rows.append({"id": r["id"], "task": task, "image": r["image"], "instr": r["instruction"],
                     "W": W, "H": H, "rect": [L, T, R, B],
                     "a1_px": [float(v) for v in pa["px"]], "a3_px": [float(v) for v in pb["px"]],
                     "fold": int(hashlib.sha256(task.encode("utf-8")).hexdigest()[:8], 16) % 5})
    print(f"[data] rows={len(rows)} tasks={len({r['task'] for r in rows})} "
          f"teacher A1 hits={sum(1 for r in rows if r['rect'][0] <= r['a1_px'][0] <= r['rect'][2] and r['rect'][1] <= r['a1_px'][1] <= r['rect'][3])}/{len(rows)} "
          f"A3u hits={sum(1 for r in rows if r['rect'][0] <= r['a3_px'][0] <= r['rect'][2] and r['rect'][1] <= r['a3_px'][1] <= r['rect'][3])}/{len(rows)}", flush=True)
    for i, r in enumerate(rows):
        r["idx"] = i

    vit = ViTModel.from_pretrained(str(VIT_SNAP), local_files_only=True,
                                   torch_dtype=torch.float16).to("cuda").eval()
    print(f"[vit] loaded in {time.time() - t_all:.1f}s", flush=True)

    # full-image and teacher-A1-crop features
    t1 = time.time()
    full_imgs = [Image.open(r["image"]).convert("RGB") for r in rows]
    crops, boxes = [], []
    for r, img in zip(rows, full_imgs):
        c, box = crop512(img, r["a1_px"][0], r["a1_px"][1], 512)
        crops.append(c)
        boxes.append(box)
    full_cls = vit_cls(vit, full_imgs)
    crop_cls = vit_cls(vit, crops)
    print(f"[vit] full+crop features {full_cls.shape} in {time.time() - t1:.1f}s", flush=True)
    for i, r in enumerate(rows):
        r["full_cls"] = full_cls[i]
        r["crop_cls"] = crop_cls[i]
        r["instr"] = instr_feat(r["instr"])
        r["a1_norm"] = [r["a1_px"][0] / r["W"], r["a1_px"][1] / r["H"]]
        x0, y0, w, h = boxes[i]
        # teacher final relative to teacher-A1 crop (clip to [0,1] only if numerical edge)
        r["a3_rel"] = [(r["a3_px"][0] - x0) / w, (r["a3_px"][1] - y0) / h]

    per_row = []
    fold_reports = []
    for k in range(5):
        train = [r for r in rows if r["fold"] != k]
        test = [r for r in rows if r["fold"] == k]
        if not test:
            continue
        Xc = np.stack([np.concatenate([r["full_cls"], r["instr"]]) for r in train])
        Yc = np.stack([r["a1_norm"] for r in train])
        coarse = train_head(Xc, Yc)
        Xr = np.stack([np.concatenate([r["crop_cls"], r["instr"]]) for r in train])
        Yr = np.stack([r["a3_rel"] for r in train])
        refine = train_head(Xr, Yr)
        # test predictions
        Xt_full = np.stack([np.concatenate([r["full_cls"], r["instr"]]) for r in test])
        coarse_p = predict_head(coarse, Xt_full)
        # student coarse crops (for cascade)
        stu_crops, stu_boxes = [], []
        for r, p in zip(test, coarse_p):
            c, box = crop512(full_imgs[r["idx"]], p[0] * r["W"], p[1] * r["H"], 512)
            stu_crops.append(c)
            stu_boxes.append(box)
        stu_cls = vit_cls(vit, stu_crops)
        Xt_stu = np.stack([np.concatenate([stu_cls[i], test[i]["instr"]]) for i in range(len(test))])
        stu_rel = predict_head(refine, Xt_stu)
        # oracle teacher-crop refiner
        Xt_oracle = np.stack([np.concatenate([r["crop_cls"], r["instr"]]) for r in test])
        oracle_rel = predict_head(refine, Xt_oracle)

        def hit_of(px, r):
            L, T, R, B = r["rect"]
            return bool(L <= px[0] <= R and T <= px[1] <= B)

        def dist_of(px, r):
            L, T, R, B = r["rect"]
            return math.dist(px, ((L + R) / 2, (T + B) / 2))

        fold_rows = []
        for i, r in enumerate(test):
            W, H = r["W"], r["H"]
            coarse_px = [coarse_p[i][0] * W, coarse_p[i][1] * H]
            x0, y0, w, h = stu_boxes[i]
            casc_px = [x0 + stu_rel[i][0] * w, y0 + stu_rel[i][1] * h]
            x0t, y0t, wt, ht = boxes[r["idx"]]
            oracle_px = [x0t + oracle_rel[i][0] * wt, y0t + oracle_rel[i][1] * ht]
            rec = {"id": r["id"], "fold": k, "task": r["task"],
                   "coarse_hit": hit_of(coarse_px, r), "oracle_ref_hit": hit_of(oracle_px, r),
                   "cascade_hit": hit_of(casc_px, r),
                   "teacher_a1_hit": hit_of(r["a1_px"], r), "teacher_a3_hit": hit_of(r["a3_px"], r),
                   "coarse_px": [round(float(v), 1) for v in coarse_px],
                   "oracle_px": [round(float(v), 1) for v in oracle_px],
                   "cascade_px": [round(float(v), 1) for v in casc_px],
                   "coarse_dist": round(float(dist_of(coarse_px, r)), 1),
                   "oracle_dist": round(float(dist_of(oracle_px, r)), 1),
                   "cascade_dist": round(float(dist_of(casc_px, r)), 1)}
            fold_rows.append(rec)
            per_row.append(rec)
        def rate(key, rs=fold_rows):
            return sum(1 for x in rs if x[key]) / max(len(rs), 1)
        fr = {"fold": k, "n_test": len(test), "n_train": len(train),
              "coarse_hit": round(rate("coarse_hit"), 3),
              "oracle_ref_hit": round(rate("oracle_ref_hit"), 3),
              "cascade_hit": round(rate("cascade_hit"), 3),
              "teacher_a1_hit": round(rate("teacher_a1_hit"), 3),
              "teacher_a3_hit": round(rate("teacher_a3_hit"), 3)}
        fold_reports.append(fr)
        print("[fold]", fr, flush=True)

    n = len(per_row)
    def overall(key):
        return sum(1 for x in per_row if x[key]) / max(n, 1)
    res = {
        "meta": {"rows": len(rows), "tasks": len({r["task"] for r in rows}), "folds": 5,
                 "seed": 20261216, "vit": "ViT-base-patch16-224 frozen", "backbone_params": "86M",
                 "teacher": "GUI-Actor-2B A1 / A3u1024 cached predictions",
                 "seconds": round(time.time() - t_all, 1)},
        "overall": {"n": n, "coarse_hit": round(overall("coarse_hit"), 4),
                    "oracle_ref_hit": round(overall("oracle_ref_hit"), 4),
                    "cascade_hit": round(overall("cascade_hit"), 4),
                    "teacher_a1_hit": round(overall("teacher_a1_hit"), 4),
                    "teacher_a3_hit": round(overall("teacher_a3_hit"), 4)},
        "folds": fold_reports,
        "pass_strong": bool(overall("cascade_hit") >= 0.50 and overall("oracle_ref_hit") >= 0.55),
        "partial": bool(0.30 <= overall("cascade_hit") < 0.50),
        "fail": bool(overall("cascade_hit") < 0.30),
        "per_row": per_row,
    }
    out = ROOT / "results/computer_use/m206_teacher_distillation.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", res["overall"], "strong", res["pass_strong"], "partial", res["partial"], "fail", res["fail"], flush=True)
    print(f"[out] {out}", flush=True)


if __name__ == "__main__":
    main()
