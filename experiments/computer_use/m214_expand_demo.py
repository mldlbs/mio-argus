"""M214: expand real QGIS training with unused demo click rows, re-evaluate fresh55.

Prereg: results/paper/M214_PREREG.md
- Train rows: old 1318 (audit 216 teacher/GT + m1d_train 1102 GT) + 835 demo.json
  click+target_rect rows whose resolved screenshot is NOT one of the 55 fresh images.
  Total 2153 rows. Coarse/refiner features: frozen Florence-2 spatial 24x24x768->128
  (full, 256 crop, 512 crop with deterministic GT-centered offsets), GPT2 wte text.
- Train 3 pointer heads on all 2153 rows; evaluate the unchanged fresh55 set.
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
import m211_calibrated_blend as M11  # noqa: E402
import m213_true_fresh_eval as M13  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
PRED = ART / "audit_predictions"
F_FULL = ART / "m208_full_feats.npy"
F_C256 = ART / "m209_crop256_train.npy"
F_C512 = ART / "m210_crop512_train.npy"
D_FULL = ART / "m214_demo_full.npy"
D_C256 = ART / "m214_demo_crop256.npy"
D_C512 = ART / "m214_demo_crop512.npy"
OUT = ROOT / "results/computer_use/m214_expand_demo.json"
PT_DIM = 128


def main():
    t_all = time.time()
    fresh = M13.load_fresh()
    fresh_imgs = {M13.norm(r["path"]) for r in fresh}
    assert len(fresh) == 55 and len(fresh_imgs) == 55

    # old training rows (same order as cached features: audit 216 + m1d_train 1102)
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
        audit.append({"id": r["id"], "image": r["image"], "instr": r["instruction"], "W": W, "H": H,
                      "center": [(L + R) / 2.0, (T0 + B) / 2.0], "a1_px": [float(v) for v in pa["px"]]})
    m1d = json.load(open(ROOT / "results/computer_use/m1d_train.json", encoding="utf-8"))
    gt = []
    for r in m1d:
        p = r["params"]
        path = Path(r["screenshot"])
        if not path.exists():
            continue
        W, H = Image.open(path).size
        sw, sh = r["screen"][:2]
        gt.append({"id": r["id"], "image": str(path), "instr": r["instruction"], "W": W, "H": H,
                   "gt_px": [p["x"] * W / sw, p["y"] * H / sh]})
    assert len(audit) == 216 and len(gt) == 1102

    # new demo click+rect rows excluding fresh images (resolved)
    demo, seen = [], set()
    for p in sorted((ART / "qgis").glob("*/demo.json")):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        for r in d:
            if r.get("action") != "click" or not r.get("target_rect") or not r.get("screenshot"):
                continue
            sp = Path(r["screenshot"])
            sp = sp if sp.is_absolute() else ROOT / sp
            if not sp.exists() or M13.norm(sp) in fresh_imgs:
                continue
            W, H = Image.open(sp).size
            sw, sh = r["screen"][:2]
            L, T0, R, B = r["target_rect"]
            cx, cy = (L + R) / 2.0 * W / sw, (T0 + B) / 2.0 * H / sh
            demo.append({"id": r["id"], "image": str(sp), "instr": r["instruction"], "W": W, "H": H,
                         "center": [cx, cy]})
            seen.add(M13.norm(sp))
    print(f"[data] audit={len(audit)} m1d={len(gt)} demo_new={len(demo)} unique_demo_imgs={len(seen)} "
          f"overlap_fresh={len(seen & fresh_imgs)}", flush=True)
    assert len(seen & fresh_imgs) == 0 and len(demo) == 835, len(demo)

    def specs_seq(items, lim, seed=20261216):
        # one RNG stream over items so old rows exactly match M209/M210 crop caches
        rng = np.random.RandomState(seed)
        out = []
        for kind, r in items:
            off = rng.uniform(-lim, lim, size=2)
            tgt = r["center"] if kind == "center" else (r["gt_px"] if kind == "gt" else r["center"])
            out.append((r["image"], tgt[0] + off[0], tgt[1] + off[1], tgt))
        return out

    def relize_rows(specs, size):
        out = []
        boxes = []
        for path, cx, cy, tgt in specs:
            im = Image.open(path)
            W, H = im.size
            x0, y0, w, h = M13.crop_sz(im, cx, cy, size)[1]
            out.append(((tgt[0] - x0) / w, (tgt[1] - y0) / h))
            boxes.append((x0, y0, w, h))
        return np.array(out, dtype=np.float32), boxes

    # rel labels for old + demo (old must use one RNG stream: audit then gt)
    old_items = [("center", r) for r in audit] + [("gt", r) for r in gt]
    old_specs256 = specs_seq(old_items, 100.0)
    old_specs512 = specs_seq(old_items, 200.0)
    demo_specs256 = specs_seq([("center", r) for r in demo], 100.0)
    demo_specs512 = specs_seq([("center", r) for r in demo], 200.0)
    rel256_old, _ = relize_rows(old_specs256, 256)
    rel512_old, _ = relize_rows(old_specs512, 512)
    rel256_demo, demo_boxes256 = relize_rows(demo_specs256, 256)
    rel512_demo, demo_boxes512 = relize_rows(demo_specs512, 512)
    print(f"[rel] old/demo valid 256={((rel256_old>=0)&(rel256_old<=1)).all(1).sum()}/{len(rel256_old)}/"
          f"{((rel256_demo>=0)&(rel256_demo<=1)).all(1).sum()}/{len(rel256_demo)}", flush=True)

    # Florence feature encoder for demo rows (cache)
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

    caches = [D_FULL, D_C256, D_C512]
    have = all(p.exists() for p in caches)
    if have:
        dfull = np.load(D_FULL, mmap_mode="r")
        dc256 = np.load(D_C256, mmap_mode="r")
        dc512 = np.load(D_C512, mmap_mode="r")
        have = all(a.shape[0] == len(demo) for a in (dfull, dc256, dc512))
    if not have:
        t0 = time.time()
        full_out, c256_out, c512_out = [], [], []
        chunk = 32
        for i in range(0, len(demo), chunk):
            rows = demo[i:i + chunk]
            sps = demo_specs256[i:i + chunk]
            sps5 = demo_specs512[i:i + chunk]
            im_full, im256, im512 = [], [], []
            for r, s2, s5 in zip(rows, sps, sps5):
                im = Image.open(r["image"]).convert("RGB")
                im_full.append(im)
                im256.append(M13.crop_sz(im, s2[1], s2[2], 256)[0])
                im512.append(M13.crop_sz(im, s5[1], s5[2], 512)[0])
            full_out.append(encode_imgs(im_full))
            c256_out.append(encode_imgs(im256))
            c512_out.append(encode_imgs(im512))
            if (i // chunk) % 5 == 0:
                print(f"[feat] {min(i+chunk, len(demo))}/{len(demo)} {time.time()-t0:.0f}s", flush=True)
        dfull = np.concatenate(full_out, 0)
        dc256 = np.concatenate(c256_out, 0)
        dc512 = np.concatenate(c512_out, 0)
        np.save(D_FULL, dfull)
        np.save(D_C256, dc256)
        np.save(D_C512, dc512)
        print(f"[feat] saved demo {dfull.shape}/{dc256.shape}/{dc512.shape} in {time.time()-t0:.1f}s", flush=True)
    else:
        print(f"[feat] demo cache loaded {dfull.shape}/{dc256.shape}/{dc512.shape}", flush=True)

    # text embeddings
    old_rows_instr = [r["instr"] for r in audit] + [r["instr"] for r in gt]
    demo_instr = [r["instr"] for r in demo]
    uniq = set(old_rows_instr) | set(demo_instr) | {r["instr"] for r in fresh}
    txt = M8.instr_embed(uniq)
    old_txt = np.stack([txt[s] for s in old_rows_instr])
    demo_txt = np.stack([txt[s] for s in demo_instr])
    fresh_txt = np.stack([txt[r["instr"]] for r in fresh])
    txt_all = np.concatenate([old_txt, demo_txt], axis=0)

    # coarse targets: audit a1, gt clicks, demo target centers
    y_coarse = np.concatenate([
        np.array([[r["a1_px"][0] / r["W"], r["a1_px"][1] / r["H"]] for r in audit], dtype=np.float32),
        np.array([[r["gt_px"][0] / r["W"], r["gt_px"][1] / r["H"]] for r in gt], dtype=np.float32),
        np.array([[r["center"][0] / r["W"], r["center"][1] / r["H"]] for r in demo], dtype=np.float32),
    ], axis=0)

    # train heads
    t0 = time.time()
    tok = np.concatenate([np.asarray(np.load(F_FULL, mmap_mode="r")[:1318], dtype=np.float16),
                          np.asarray(dfull, dtype=np.float16)], axis=0).astype(np.float32)
    coarse = M8.train_pointer(tok, txt_all, y_coarse)
    del tok
    rel256_all = np.concatenate([rel256_old, rel256_demo], axis=0)
    rel512_all = np.concatenate([rel512_old, rel512_demo], axis=0)
    tok = np.concatenate([np.asarray(np.load(F_C256, mmap_mode="r")[:1318], dtype=np.float16),
                          np.asarray(dc256, dtype=np.float16)], axis=0).astype(np.float32)
    m256 = M11.train_pointer_weighted(tok, txt_all, rel256_all, M11.sample_weight(rel256_all))
    del tok
    tok = np.concatenate([np.asarray(np.load(F_C512, mmap_mode="r")[:1318], dtype=np.float16),
                          np.asarray(dc512, dtype=np.float16)], axis=0).astype(np.float32)
    m512 = M11.train_pointer_weighted(tok, txt_all, rel512_all, M11.sample_weight(rel512_all))
    del tok
    print(f"[train] 2153-row 3 heads in {time.time()-t0:.1f}s", flush=True)

    # fresh55 evaluation (same loader/criterion as M213)
    imgs = [Image.open(r["path"]).convert("RGB") for r in fresh]
    tfull = encode_imgs(imgs)
    cp = M8.pred_pointer(coarse, tfull.astype(np.float32), fresh_txt)
    crops256, crops512, boxes256, boxes512 = [], [], [], []
    for r, im, p in zip(fresh, imgs, cp):
        W, H = im.size
        c2, b2 = M13.crop_sz(im, p[0] * W, p[1] * H, 256)
        c5, b5 = M13.crop_sz(im, p[0] * W, p[1] * H, 512)
        crops256.append(c2); crops512.append(c5); boxes256.append(b2); boxes512.append(b5)
    c256 = M8.pred_pointer(m256, encode_imgs(crops256).astype(np.float32), fresh_txt)
    c512 = M8.pred_pointer(m512, encode_imgs(crops512).astype(np.float32), fresh_txt)

    per_row = []
    for i, r in enumerate(fresh):
        im = imgs[i]
        W, H = im.size
        sw, sh = r["screen"][:2]
        L, T0, R, B = r["target_rect"]
        rect = [L * W / sw, T0 * H / sh, R * W / sw, B * H / sh]
        def mp(rel, box):
            x0, y0, w, h = box
            return [float(x0 + rel[0] * w), float(y0 + rel[1] * h)]
        pco = [float(cp[i, 0] * W), float(cp[i, 1] * H)]
        p2 = mp(c256[i], boxes256[i]); p5 = mp(c512[i], boxes512[i])
        pb = [0.75 * p2[0] + 0.25 * p5[0], 0.75 * p2[1] + 0.25 * p5[1]]
        def hit(p):
            return bool(rect[0] <= p[0] <= rect[2] and rect[1] <= p[1] <= rect[3])
        per_row.append({"id": r["id"], "chain": r["chain"], "instruction": r["instr"],
                        "target_rect": [round(v, 1) for v in rect],
                        "coarse_px": [round(v, 1) for v in pco],
                        "p256": [round(v, 1) for v in p2], "p512": [round(v, 1) for v in p5],
                        "blend": [round(v, 1) for v in pb],
                        "coarse_hit": hit(pco), "hit256": hit(p2), "hit512": hit(p5),
                        "hit_blend": hit(pb)})
    n = len(per_row)
    def rate(k, rows=per_row):
        return round(sum(1 for r in rows if r[k]) / max(len(rows), 1), 4)
    ov = {"n": n, "coarse_hit": rate("coarse_hit"), "hit256": rate("hit256"),
          "hit512": rate("hit512"), "hit_blend": rate("hit_blend"),
          "hit_any": round(sum(1 for r in per_row if r["hit256"] or r["hit512"]) / n, 4)}
    by_instr = {}
    for ins in sorted({r["instruction"] for r in per_row}):
        rs = [r for r in per_row if r["instruction"] == ins]
        by_instr[ins] = {"n": len(rs), "coarse_hit": rate("coarse_hit", rs),
                         "hit256": rate("hit256", rs), "hit512": rate("hit512", rs),
                         "hit_blend": rate("hit_blend", rs)}
    res = {"meta": {"train_rows": 2153, "old_rows": 1318, "demo_new_rows": len(demo),
                    "demo_unique_images": len(seen), "fresh_rows": n,
                    "fresh_overlap_demo_images": len(seen & fresh_imgs),
                    "fresh_eval": "same 55 fresh rows as M213", "teacher": "not used for demo; audit A1 coarse only",
                    "seconds": round(time.time() - t_all, 1)},
           "student": ov, "by_instruction": by_instr, "per_row": per_row,
           "baseline_8b_same_set_m213": 9 / 55,
           "strong_pass_ge_40_and_gt_8b": bool(ov["hit_blend"] >= 0.40 and ov["hit_blend"] > 9 / 55),
           "partial_20_40": bool(0.20 <= ov["hit_blend"] < 0.40),
           "fail_lt_20": bool(ov["hit_blend"] < 0.20)}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", ov, "by_instr", by_instr, flush=True)
    print("[verdict] strong", res["strong_pass_ge_40_and_gt_8b"], "partial", res["partial_20_40"], "fail", res["fail_lt_20"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
