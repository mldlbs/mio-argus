"""M212: independent fresh-image validation of the M211 primary refiner.

Prereg: results/paper/M212_PREREG.md
- Train final coarse (M208 recipe) + weighted S256/S512 refiners (M211 recipe) on all
  1318 training rows (audit 216 + m1d_train 1102), no fresh rows.
- Fresh validation: m1d_val_frozen rows whose screenshot is neither in m1d_train nor
  audit_manifest (63 rows / 63 images), target_rect xyxy screen -> image.
- Report coarse/S256/S512/D-blend (0.75/0.25) hit@target_rect; sealed criterion >=40%.
"""
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoModelForCausalLM, AutoProcessor  # noqa: E402

import m208_pointer_distill as M8  # noqa: E402
import m211_calibrated_blend as M11  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
PRED = ART / "audit_predictions"
F_FULL = ART / "m208_full_feats.npy"
F_CROP256 = ART / "m209_crop256_train.npy"
F_CROP512 = ART / "m210_crop512_train.npy"
OUT = ROOT / "results/computer_use/m212_independent_val.json"
PT_DIM = 128


def crop_sz(img, cx, cy, size):
    W, H = img.size
    half = size // 2
    x0 = max(0, min(W - 1, int(cx) - half))
    y0 = max(0, min(H - 1, int(cy) - half))
    x1 = min(W, x0 + size)
    y1 = min(H, y0 + size)
    x0 = max(0, x1 - size)
    y0 = max(0, y1 - size)
    return img.crop((x0, y0, x1, y1)), (x0, y0, x1 - x0, y1 - y0)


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
        L, T0, R, B = r["rect_img"]
        audit.append({"id": r["id"], "task": r.get("task") or r["id"].split(":")[0],
                      "image": r["image"], "instr": r["instruction"], "W": W, "H": H,
                      "rect": [L, T0, R, B], "center": [(L + R) / 2.0, (T0 + B) / 2.0],
                      "a1_px": [float(v) for v in pa["px"]], "a3_px": [float(v) for v in pb["px"]]})
    m1d = json.load(open(ROOT / "results/computer_use/m1d_train.json", encoding="utf-8"))
    gt = []
    for r in m1d:
        p = r["params"]
        path = Path(r["screenshot"])
        if not path.exists():
            continue
        W, H = Image.open(path).size
        sw, sh = r["screen"][:2]
        gx, gy = p["x"] * W / sw, p["y"] * H / sh
        gt.append({"id": r["id"], "prefix": r["id"].split(":")[0], "image": str(path),
                   "instr": r["instruction"], "W": W, "H": H, "gt_px": [gx, gy]})
    assert len(audit) == 216 and len(gt) == 1102, (len(audit), len(gt))

    # rel arrays exactly as M211
    def make_specs(lim):
        rng = np.random.RandomState(20261216)
        sp = []
        for r in audit:
            off = rng.uniform(-lim, lim, size=2)
            sp.append((r["image"], r["center"][0] + off[0], r["center"][1] + off[1], r["center"]))
        for r in gt:
            off = rng.uniform(-lim, lim, size=2)
            sp.append((r["image"], r["gt_px"][0] + off[0], r["gt_px"][1] + off[1], r["gt_px"]))
        return sp

    def relize(specs, size):
        out = []
        for path, cx, cy, tgt in specs:
            im = Image.open(path)
            W, H = im.size
            x0, y0, w, h = crop_sz(im, cx, cy, size)[1]
            out.append(((tgt[0] - x0) / w, (tgt[1] - y0) / h))
        return np.array(out, dtype=np.float32)

    rel256 = relize(make_specs(100.0), 256)
    rel512 = relize(make_specs(200.0), 512)
    w256 = M11.sample_weight(rel256)
    w512 = M11.sample_weight(rel512)
    print("[data] train audit=216 gt=1102", flush=True)

    # unique instructions for train + fresh
    va_all = json.load(open(ROOT / "results/computer_use/m1d_val_frozen.json", encoding="utf-8"))
    train_imgs = {str(r["image"]).lower() for r in audit} | {str(r["image"]).lower() for r in gt}
    train_paths_m1d = {str(Path(r["screenshot"])).lower() for r in m1d}
    fresh = []
    for r in va_all:
        sp = Path(r["screenshot"])
        sp_abs = sp if sp.is_absolute() else ROOT / sp
        key = str(sp).lower()
        key_abs = str(sp_abs).lower()
        if key in train_paths_m1d or key in train_imgs or key_abs in train_paths_m1d:
            continue
        img = Image.open(sp_abs).convert("RGB")
        W, H = img.size
        sw, sh = r["screen"][:2]
        L, T0, R, B = r["target_rect"]
        rect_img = [L * W / sw, T0 * H / sh, R * W / sw, B * H / sh]
        fresh.append({"id": r["id"], "path": str(sp_abs), "instr": r["instruction"],
                      "W": W, "H": H, "rect": rect_img,
                      "center": [(rect_img[0] + rect_img[2]) / 2.0, (rect_img[1] + rect_img[3]) / 2.0]})
    print(f"[fresh] n={len(fresh)} unique_images={len({r['path'] for r in fresh})}", flush=True)

    uniq = {r["instr"] for r in audit} | {r["instr"] for r in gt} | {r["instr"] for r in fresh}
    txt = M8.instr_embed(uniq)
    audit_txt = np.stack([txt[r["instr"]] for r in audit])
    gt_txt = np.stack([txt[r["instr"]] for r in gt])
    fresh_txt = np.stack([txt[r["instr"]] for r in fresh])
    txt_all = np.concatenate([audit_txt, gt_txt], axis=0)

    f_full = np.load(F_FULL, mmap_mode="r")
    f_256 = np.load(F_CROP256, mmap_mode="r")
    f_512 = np.load(F_CROP512, mmap_mode="r")
    print(f"[feat] train caches full={f_full.shape} c256={f_256.shape} c512={f_512.shape}", flush=True)

    # Train final heads on all 1318 rows
    t0 = time.time()
    tok_full = np.stack([np.asarray(f_full[i], dtype=np.float16) for i in range(1318)], axis=0).astype(np.float32)
    y_coarse = np.concatenate([
        np.array([[r["a1_px"][0] / r["W"], r["a1_px"][1] / r["H"]] for r in audit], dtype=np.float32),
        np.array([[r["gt_px"][0] / r["W"], r["gt_px"][1] / r["H"]] for r in gt], dtype=np.float32),
    ], axis=0)
    coarse = M8.train_pointer(tok_full, txt_all, y_coarse)
    del tok_full
    tok256 = np.stack([np.asarray(f_256[i], dtype=np.float16) for i in range(1318)], axis=0).astype(np.float32)
    m256 = M11.train_pointer_weighted(tok256, txt_all, rel256, w256)
    del tok256
    tok512 = np.stack([np.asarray(f_512[i], dtype=np.float16) for i in range(1318)], axis=0).astype(np.float32)
    m512 = M11.train_pointer_weighted(tok512, txt_all, rel512, w512)
    del tok512
    print(f"[train] final 3 heads on 1318 rows in {time.time() - t0:.1f}s", flush=True)

    # extract fresh full features + predict coarse
    flor = AutoModelForCausalLM.from_pretrained(M8.P_FLOR, trust_remote_code=True,
                                                torch_dtype=torch.float16).to("cuda").eval()
    proc = AutoProcessor.from_pretrained(M8.P_FLOR, trust_remote_code=True)
    Rproj = np.random.RandomState(20261216).normal(0.0, 1.0 / math.sqrt(768.0), size=(768, PT_DIM)).astype(np.float32)
    Rproj_t = torch.from_numpy(Rproj).cuda()

    def encode_imgs(ims, batch=16):
        outs = []
        for i in range(0, len(ims), batch):
            x = proc(images=ims[i:i + batch], return_tensors="pt")["pixel_values"].half().to("cuda")
            with torch.no_grad():
                f = flor._encode_image(x)[:, 1:, :].float() @ Rproj_t
            outs.append(f.half().cpu().numpy())
        return np.concatenate(outs, axis=0)

    fresh_imgs = [Image.open(r["path"]).convert("RGB") for r in fresh]
    tval = encode_imgs(fresh_imgs)
    cp = M8.pred_pointer(coarse, tval.astype(np.float32), fresh_txt)  # normalized

    # crops around predicted coarse
    crops256, crops512, boxes256, boxes512 = [], [], [], []
    for r, im, p in zip(fresh, fresh_imgs, cp):
        c2, b2 = crop_sz(im, p[0] * r["W"], p[1] * r["H"], 256)
        c5, b5 = crop_sz(im, p[0] * r["W"], p[1] * r["H"], 512)
        crops256.append(c2); crops512.append(c5)
        boxes256.append(b2); boxes512.append(b5)
    c256 = M8.pred_pointer(m256, encode_imgs(crops256).astype(np.float32), fresh_txt)
    c512 = M8.pred_pointer(m512, encode_imgs(crops512).astype(np.float32), fresh_txt)

    per_row = []
    for i, r in enumerate(fresh):
        def map_pt(rel, box):
            x0, y0, w, h = box
            return [float(x0 + rel[0] * w), float(y0 + rel[1] * h)]
        p_coarse = [float(cp[i, 0] * r["W"]), float(cp[i, 1] * r["H"])]
        p256 = map_pt(c256[i], boxes256[i])
        p512 = map_pt(c512[i], boxes512[i])
        pbl = [0.75 * p256[0] + 0.25 * p512[0], 0.75 * p256[1] + 0.25 * p512[1]]
        L, T0, R, B = r["rect"]
        def hit(p):
            return bool(L <= p[0] <= R and T0 <= p[1] <= B)
        rec = {"id": r["id"], "instr": r["instr"], "rect": [round(v, 1) for v in r["rect"]],
               "coarse_px": [round(v, 1) for v in p_coarse],
               "p256": [round(v, 1) for v in p256], "p512": [round(v, 1) for v in p512],
               "pblend": [round(v, 1) for v in pbl],
               "coarse_hit": hit(p_coarse), "hit256": hit(p256), "hit512": hit(p512),
               "hit_blend": hit(pbl)}
        per_row.append(rec)

    def rate(k):
        return round(sum(1 for r in per_row if r[k]) / max(len(per_row), 1), 4)
    ov = {"n": len(per_row), "coarse_hit": rate("coarse_hit"), "hit256": rate("hit256"),
          "hit512": rate("hit512"), "hit_blend": rate("hit_blend"),
          "hit_any": round(sum(1 for r in per_row if r["hit256"] or r["hit512"]) / max(len(per_row), 1), 4)}
    res = {"meta": {"fresh_rows": len(fresh), "unique_images": len({r["path"] for r in fresh}),
                    "train_rows": 1318, "model": "M208 coarse + M211 weighted S256/S512 + 0.75/0.25 blend",
                    "target": "m1d_val_frozen target_rect xyxy, fresh images not in m1d_train/audit",
                    "seconds": round(time.time() - t_all, 1)},
           "overall": ov, "per_row": per_row,
           "pass_ge_40": bool(ov["hit_blend"] >= 0.40),
           "partial_30_40": bool(0.30 <= ov["hit_blend"] < 0.40),
           "fail_lt_30": bool(ov["hit_blend"] < 0.30)}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", ov, "pass>=40", res["pass_ge_40"], "partial", res["partial_30_40"], "fail", res["fail_lt_30"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
