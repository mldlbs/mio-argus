"""M209: 256-crop (3x) GT-supervised refiner on top of M208 coarse predictions.

Prereg: results/paper/M209_PREREG.md
- Reuse M208 out-of-fold coarse_px from m208_pointer_distillation.json for test.
- Train refiner pointer from scratch per fold on 256x256 crops (resize 768) centred at
  GT target center/click + deterministic uniform offset in [-100,100]^2 (image coords).
- Features: frozen Florence-2 spatial tokens 24x24x768 -> fixed random proj 128;
  text GPT2-wte mean 768; same Pointer head/hyperparams as M208.
- Eval: cascade (M208 coarse crop -> refiner) and oracle-inside (teacher A1 crop -> refiner).
"""
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoModelForCausalLM, AutoProcessor  # noqa: E402

import m208_pointer_distill as M8  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
PRED = ART / "audit_predictions"
C256_CACHE = ART / "m209_crop256_train.npy"
OUT = ROOT / "results/computer_use/m209_refiner_256.json"
PT_DIM = 128


def crop256(img, cx, cy, size=256):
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
    m208 = {r["id"]: r for r in json.load(open(ROOT / "results/computer_use/m208_pointer_distillation.json", encoding="utf-8"))["per_row"]}
    audit = []
    for r in man["rows"]:
        pa, pb = a1.get(r["id"], {}), a3.get(r["id"], {})
        if pa.get("px") is None or pb.get("px") is None:
            continue
        W, H = r["image_size"]
        L, T0, R, B = r["rect_img"]
        cx, cy = (L + R) / 2.0, (T0 + B) / 2.0
        audit.append({"id": r["id"], "task": r.get("task") or r["id"].split(":")[0],
                      "image": r["image"], "instr": r["instruction"], "W": W, "H": H,
                      "rect": [L, T0, R, B], "center": [cx, cy],
                      "a1_px": [float(v) for v in pa["px"]],
                      "a3_px": [float(v) for v in pb["px"]]})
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
    print(f"[data] audit={len(audit)} gt={len(gt)} groups={sorted({r['task'] for r in audit})}", flush=True)

    # deterministic training crop specs (256 around GT target + uniform offset in [-100,100]^2)
    rng = np.random.RandomState(20261216)
    specs = []
    for r in audit:
        off = rng.uniform(-100.0, 100.0, size=2)
        specs.append((r["image"], r["center"][0] + off[0], r["center"][1] + off[1], r["center"]))
    for r in gt:
        off = rng.uniform(-100.0, 100.0, size=2)
        specs.append((r["image"], r["gt_px"][0] + off[0], r["gt_px"][1] + off[1], r["gt_px"]))

    # load Florence feature encoder
    flor = AutoModelForCausalLM.from_pretrained(M8.P_FLOR, trust_remote_code=True,
                                                torch_dtype=torch.float16).to("cuda").eval()
    proc = AutoProcessor.from_pretrained(M8.P_FLOR, trust_remote_code=True)
    rngR = np.random.RandomState(20261216)
    Rproj = rngR.normal(0.0, 1.0 / math.sqrt(768.0), size=(768, PT_DIM)).astype(np.float32)
    Rproj_t = torch.from_numpy(Rproj).cuda()

    def encode_imgs(ims, batch=16):
        outs = []
        for i in range(0, len(ims), batch):
            x = proc(images=ims[i:i + batch], return_tensors="pt")["pixel_values"].half().to("cuda")
            with torch.no_grad():
                f = flor._encode_image(x)[:, 1:, :].float() @ Rproj_t
            outs.append(f.half().cpu().numpy())
        return np.concatenate(outs, axis=0)

    if C256_CACHE.exists():
        crop_feats = np.load(C256_CACHE, mmap_mode="r")
        if crop_feats.shape[0] != len(specs):
            crop_feats = None
    else:
        crop_feats = None
    if crop_feats is None:
        t0 = time.time()
        out = []
        for i in range(0, len(specs), 32):
            chunk = specs[i:i + 32]
            ims = []
            for path, cx, cy, _tgt in chunk:
                im = Image.open(path).convert("RGB")
                c, _box = crop256(im, cx, cy, 256)
                ims.append(c)
            out.append(encode_imgs(ims, batch=16))
            if (i // 32) % 10 == 0:
                print(f"[feat] {min(i + 32, len(specs))}/{len(specs)} {time.time() - t0:.0f}s", flush=True)
        crop_feats = np.concatenate(out, axis=0)
        np.save(C256_CACHE, crop_feats)
        print(f"[feat] saved {crop_feats.shape} in {time.time() - t0:.1f}s", flush=True)
    else:
        print(f"[feat] cache loaded {crop_feats.shape}", flush=True)

    # compute rel labels from actual clamped crop boxes
    for i, (path, cx, cy, tgt) in enumerate(specs):
        W, H = Image.open(path).size
        # compute box without re-encoding image
        half = 128
        x0 = max(0, min(W - 1, int(cx) - half)); y0 = max(0, min(H - 1, int(cy) - half))
        x1 = min(W, x0 + 256); y1 = min(H, y0 + 256)
        x0 = max(0, x1 - 256); y0 = max(0, y1 - 256)
        rel = [(tgt[0] - x0) / (x1 - x0), (tgt[1] - y0) / (y1 - y0)]
        specs[i] = (path, cx, cy, tgt, (x0, y0, x1 - x0, y1 - y0), rel)
    rels = np.array([s[5] for s in specs], dtype=np.float32)
    valid = ((rels >= 0) & (rels <= 1)).all(axis=1)
    print(f"[data] rel valid {valid[:len(audit)].sum()}/{len(audit)} audit, {valid[len(audit):].sum()}/{len(gt)} gt", flush=True)

    # test crop features: student M208 coarse crops + oracle teacher A1 crops
    stu_crop_imgs, stu_boxes = [], []
    ora_crop_imgs, ora_boxes = [], []
    for r in audit:
        im = Image.open(r["image"]).convert("RGB")
        cp = m208[r["id"]]["coarse_px"]
        c, box = crop256(im, cp[0], cp[1], 256)
        stu_crop_imgs.append(c); stu_boxes.append(box)
        c2, box2 = crop256(im, r["a1_px"][0], r["a1_px"][1], 256)
        ora_crop_imgs.append(c2); ora_boxes.append(box2)
    print("[feat] test student/oracle crops...", flush=True)
    stu_feats = encode_imgs(stu_crop_imgs, batch=16)
    ora_feats = encode_imgs(ora_crop_imgs, batch=16)

    uniq = {r["instr"] for r in audit} | {r["instr"] for r in gt}
    txt = M8.instr_embed(uniq)
    audit_txt = np.stack([txt[r["instr"]] for r in audit])
    gt_txt = np.stack([txt[r["instr"]] for r in gt])

    groups = sorted({r["task"] for r in audit})
    per_row, fold_rows = [], []
    for g in groups:
        tr_a = [i for i, r in enumerate(audit) if r["task"] != g]
        te_a = [i for i, r in enumerate(audit) if r["task"] == g]
        test_screens = {str(audit[i]["image"]).lower() for i in te_a}
        tr_g = [i for i, r in enumerate(gt) if r["prefix"] != g and str(r["image"]).lower() not in test_screens]
        tr_a = [i for i in tr_a if valid[i]]
        tr_g = [i for i in tr_g if valid[len(audit) + i]]
        tok = np.concatenate([
            np.stack([np.asarray(crop_feats[i], dtype=np.float16) for i in tr_a], axis=0),
            np.stack([np.asarray(crop_feats[len(audit) + i], dtype=np.float16) for i in tr_g], axis=0),
        ], axis=0)
        txt_tr = np.concatenate([audit_txt[tr_a], gt_txt[tr_g]], axis=0)
        y_tr = np.concatenate([rels[tr_a], rels[[len(audit) + i for i in tr_g]]], axis=0)
        refine = M8.train_pointer(tok.astype(np.float32), txt_tr, y_tr)
        # test eval
        sp = M8.pred_pointer(refine, np.stack([stu_feats[i] for i in te_a], axis=0).astype(np.float32), audit_txt[te_a])
        op = M8.pred_pointer(refine, np.stack([ora_feats[i] for i in te_a], axis=0).astype(np.float32), audit_txt[te_a])

        def hit(px, r):
            L, T0, R, B = r["rect"]
            return bool(L <= px[0] <= R and T0 <= px[1] <= B)

        def inside(pt, box):
            x0, y0, w, h = box
            return bool(x0 <= pt[0] <= x0 + w and y0 <= pt[1] <= y0 + h)

        fr = []
        for j, i in enumerate(te_a):
            r = audit[i]
            sx0, sy0, sw, sh = stu_boxes[i]
            casc_px = [float(sx0 + sp[j, 0] * sw), float(sy0 + sp[j, 1] * sh)]
            ox0, oy0, ow, oh = ora_boxes[i]
            oracle_px = [float(ox0 + op[j, 0] * ow), float(oy0 + op[j, 1] * oh)]
            rec = {"id": r["id"], "fold": g, "task": r["task"],
                   "coarse_px": m208[r["id"]]["coarse_px"],
                   "coarse_hit": m208[r["id"]]["coarse_hit"],
                   "cascade_hit": hit(casc_px, r),
                   "oracle_hit": hit(oracle_px, r),
                   "target_inside_student": inside(r["center"], stu_boxes[i]),
                   "target_inside_oracle": inside(r["center"], ora_boxes[i]),
                   "teacher_a1_hit": hit(r["a1_px"], r), "teacher_a3_hit": hit(r["a3_px"], r),
                   "cascade_px": [round(v, 1) for v in casc_px],
                   "oracle_px": [round(v, 1) for v in oracle_px]}
            per_row.append(rec); fr.append(rec)
        def rate(pred, rs=fr):
            z = [r for r in rs if pred(r)]
            return round(sum(1 for r in z if r["cascade_hit"]) / max(len(z), 1), 3), len(z)
        rr = {"fold_group": g, "n_test": len(te_a), "n_train_audit": len(tr_a), "n_train_gt": len(tr_g),
              "coarse_hit": round(sum(1 for r in fr if r["coarse_hit"]) / max(len(fr), 1), 3),
              "cascade_hit": round(sum(1 for r in fr if r["cascade_hit"]) / max(len(fr), 1), 3),
              "oracle_raw_hit": round(sum(1 for r in fr if r["oracle_hit"]) / max(len(fr), 1), 3),
              "cascade_inside_rate": rate(lambda r: r["target_inside_student"])[0],
              "oracle_inside_rate": (lambda z: round(sum(1 for r in z if r["oracle_hit"]) / max(len(z), 1), 3))(
                  [r for r in fr if r["target_inside_oracle"]]),
              "n_inside_student": sum(1 for r in fr if r["target_inside_student"]),
              "n_inside_oracle": sum(1 for r in fr if r["target_inside_oracle"])}
        fold_rows.append(rr)
        print("[fold]", rr, flush=True)

    n = len(per_row)
    def overall(k):
        return sum(1 for x in per_row if x[k]) / max(n, 1)
    oracle_inside = [x for x in per_row if x["target_inside_oracle"]]
    oracle_inside_rate = sum(1 for x in oracle_inside if x["oracle_hit"]) / max(len(oracle_inside), 1)
    res = {"meta": {"rows": n, "task_groups": groups, "teacher": "A1/A3u cached; M208 coarse_px out-of-fold",
                    "gt_rows": len(gt), "crop": "256x256 around coarse/teacher A1, resize 768 (3x)",
                    "train_supervision": "GT target center/click + deterministic offset uniform[-100,100]^2",
                    "pointer_head": "same as M208 (d=192, 80 ep, batch256, lr1e-3 wd1e-4)",
                    "seconds": round(time.time() - t_all, 1)},
           "overall": {"n": n, "coarse_hit": round(overall("coarse_hit"), 4),
                       "cascade_hit": round(overall("cascade_hit"), 4),
                       "oracle_raw_hit": round(overall("oracle_hit"), 4),
                       "n_oracle_inside": len(oracle_inside),
                       "oracle_inside_hit": round(oracle_inside_rate, 4),
                       "n_inside_student": sum(1 for x in per_row if x["target_inside_student"]),
                       "cascade_inside_hit": round(
                           sum(1 for x in per_row if x["target_inside_student"] and x["cascade_hit"]) /
                           max(sum(1 for x in per_row if x["target_inside_student"]), 1), 4)},
           "folds": fold_rows,
           "pass_strong": bool(overall("cascade_hit") >= 0.50 and oracle_inside_rate >= 0.70),
           "partial": bool(0.30 <= overall("cascade_hit") < 0.50),
           "fail": bool(overall("cascade_hit") < 0.30),
           "per_row": per_row}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", res["overall"], "strong", res["pass_strong"], "partial", res["partial"], "fail", res["fail"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
