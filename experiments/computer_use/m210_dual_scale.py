"""M210: dual-scale refiner (256 + 512 crops) with attention-confidence selection.

Prereg: results/paper/M210_PREREG.md
- Reuse M208 out-of-fold coarse_px; 4 task groups LOOCV.
- S256: cached m209_crop256_train.npy (GT center + U[-100,100]^2 offset).
- S512: new m210_crop512_train.npy (GT center + U[-200,200]^2 offset), 512 crop resize 768.
- Same frozen Florence spatial-token + GPT2-wte + pointer head recipe as M208/M209.
- Primary arm: per row pick 256 if max-attention confidence >= 512 else 512.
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
C256 = ART / "m209_crop256_train.npy"
C512 = ART / "m210_crop512_train.npy"
OUT = ROOT / "results/computer_use/m210_dual_scale.json"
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


def pred_with_conf(model, tok_np, txt_np, batch=256):
    tok = torch.tensor(tok_np, dtype=torch.float32, device="cuda")
    txt = torch.tensor(txt_np, dtype=torch.float32, device="cuda")
    coords, confs = [], []
    with torch.no_grad():
        for i in range(0, len(tok), batch):
            tk = tok[i:i + batch]
            tx = txt[i:i + batch]
            q = model.q(tx).unsqueeze(1)
            k = model.k(tk)
            v = model.v(tk)
            logits = (k * q).sum(-1) / math.sqrt(q.shape[-1])
            att = torch.softmax(logits, dim=-1)
            ctx = (att.unsqueeze(-1) * v).sum(dim=1)
            csoft = (att.unsqueeze(-1) * model.grid.unsqueeze(0)).sum(dim=1)
            res = model.res(torch.cat([ctx, q.squeeze(1)], dim=-1))
            coord = csoft + 0.05 * torch.tanh(res)
            coords.append(coord.cpu().numpy())
            confs.append(att.max(dim=-1).values.cpu().numpy())
    return np.concatenate(coords, 0), np.concatenate(confs, 0)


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
    print(f"[data] audit={len(audit)} gt={len(gt)} groups={sorted({r['task'] for r in audit})}", flush=True)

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
            box = crop_sz(im, cx, cy, size)[1]
            x0, y0, w, h = box
            out.append(((tgt[0] - x0) / w, (tgt[1] - y0) / h))
        return np.array(out, dtype=np.float32)

    specs256 = make_specs(100.0)
    specs512 = make_specs(200.0)
    rel256 = relize(specs256, 256)
    rel512 = relize(specs512, 512)
    print(f"[specs] 256 valid={((rel256>=0)&(rel256<=1)).all(1).sum()}/{len(rel256)} "
          f"512 valid={((rel512>=0)&(rel512<=1)).all(1).sum()}/{len(rel512)}", flush=True)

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

    # 512 training crop features
    if C512.exists():
        feat512 = np.load(C512, mmap_mode="r")
        if feat512.shape[0] != len(specs512):
            feat512 = None
    else:
        feat512 = None
    if feat512 is None:
        t0 = time.time()
        out = []
        for i in range(0, len(specs512), 32):
            chunk = specs512[i:i + 32]
            ims = []
            for path, cx, cy, _tgt in chunk:
                im = Image.open(path).convert("RGB")
                ims.append(crop_sz(im, cx, cy, 512)[0])
            out.append(encode_imgs(ims, batch=16))
            if (i // 32) % 10 == 0:
                print(f"[feat512] {min(i+32, len(specs512))}/{len(specs512)} {time.time()-t0:.0f}s", flush=True)
        feat512 = np.concatenate(out, axis=0)
        np.save(C512, feat512)
        print(f"[feat512] saved {feat512.shape} in {time.time()-t0:.1f}s", flush=True)
    else:
        print(f"[feat512] cache loaded {feat512.shape}", flush=True)
    feat256 = np.load(C256, mmap_mode="r")
    print(f"[feat256] cache loaded {feat256.shape}", flush=True)

    # test crop features at M208 coarse
    stu256, stu512 = [], []
    box256, box512 = [], []
    im_cache = {}
    for r in audit:
        im = Image.open(r["image"]).convert("RGB")
        cp = m208[r["id"]]["coarse_px"]
        c2, b2 = crop_sz(im, cp[0], cp[1], 256)
        c5, b5 = crop_sz(im, cp[0], cp[1], 512)
        stu256.append(c2); box256.append(b2)
        stu512.append(c5); box512.append(b5)
    print("[feat] test student crops 256/512...", flush=True)
    t256 = encode_imgs(stu256, batch=16)
    t512 = encode_imgs(stu512, batch=16)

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
        idx = tr_a + [len(audit) + i for i in tr_g]
        txt_tr = np.concatenate([audit_txt[tr_a], gt_txt[tr_g]], axis=0)
        # 256 head
        tok256 = np.stack([np.asarray(feat256[i], dtype=np.float16) for i in idx], axis=0)
        m256 = M8.train_pointer(tok256.astype(np.float32), txt_tr, rel256[idx])
        # 512 head
        tok512 = np.stack([np.asarray(feat512[i], dtype=np.float16) for i in idx], axis=0)
        m512 = M8.train_pointer(tok512.astype(np.float32), txt_tr, rel512[idx])
        c256, cf256 = pred_with_conf(m256, np.stack([t256[i] for i in te_a], 0).astype(np.float32), audit_txt[te_a])
        c512, cf512 = pred_with_conf(m512, np.stack([t512[i] for i in te_a], 0).astype(np.float32), audit_txt[te_a])

        def map_pt(rel, box):
            x0, y0, w, h = box
            return [float(x0 + rel[0] * w), float(y0 + rel[1] * h)]

        def hit(px, r):
            L, T0, R, B = r["rect"]
            return bool(L <= px[0] <= R and T0 <= px[1] <= B)

        def inside(pt, box):
            x0, y0, w, h = box
            return bool(x0 <= pt[0] <= x0 + w and y0 <= pt[1] <= y0 + h)

        fr = []
        for j, i in enumerate(te_a):
            r = audit[i]
            px256 = map_pt(c256[j], box256[i])
            px512 = map_pt(c512[j], box512[i])
            use256 = bool(cf256[j] >= cf512[j])
            sel = px256 if use256 else px512
            rec = {"id": r["id"], "fold": g, "task": r["task"],
                   "hit256": hit(px256, r), "hit512": hit(px512, r),
                   "hit_select": hit(sel, r), "use_256": use256,
                   "hit_any": hit(px256, r) or hit(px512, r),
                   "conf256": round(float(cf256[j]), 4), "conf512": round(float(cf512[j]), 4),
                   "inside256": inside(r["center"], box256[i]),
                   "inside512": inside(r["center"], box512[i]),
                   "px256": [round(v, 1) for v in px256], "px512": [round(v, 1) for v in px512],
                   "coarse_hit": m208[r["id"]]["coarse_hit"]}
            per_row.append(rec); fr.append(rec)
        rate = lambda k, rs=fr: round(sum(1 for x in rs if x[k]) / max(len(rs), 1), 3)
        rr = {"fold_group": g, "n_test": len(te_a), "n_train": len(idx),
              "hit256": rate("hit256"), "hit512": rate("hit512"), "hit_select": rate("hit_select"),
              "hit_any": rate("hit_any"), "chose256": round(sum(1 for x in fr if x["use_256"]) / max(len(fr), 1), 3),
              "inside256": rate("inside256"), "inside512": rate("inside512")}
        fold_rows.append(rr)
        print("[fold]", rr, flush=True)

    n = len(per_row)
    def overall(k):
        return round(sum(1 for x in per_row if x[k]) / max(n, 1), 4)
    overall_d = {"n": n, "hit256": overall("hit256"), "hit512": overall("hit512"),
                 "hit_select": overall("hit_select"), "hit_any": overall("hit_any"),
                 "chose256_frac": overall("use_256"), "inside256": overall("inside256"),
                 "inside512": overall("inside512"), "coarse_hit": overall("coarse_hit")}
    res = {"meta": {"rows": n, "task_groups": groups, "teacher": "A1/A3u cached; M208 coarse out-of-fold",
                    "gt_rows": len(gt), "crops": "S256 U[-100,100]^2; S512 U[-200,200]^2; both resize 768",
                    "selection": "confidence = max attention prob over 576 tokens; pick 256 if conf256>=conf512 else 512",
                    "seconds": round(time.time() - t_all, 1)},
           "overall": overall_d, "folds": fold_rows,
           "pass_strong": bool(overall_d["hit_select"] >= 0.55),
           "partial": bool(0.50 <= overall_d["hit_select"] < 0.55),
           "fail": bool(overall_d["hit_select"] < 0.50),
           "per_row": per_row}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", overall_d, "strong", res["pass_strong"], "partial", res["partial"], "fail", res["fail"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
