"""M215: generic instruction-template relabeling augmentation for the fresh55 student.

Prereg: results/paper/M215_PREREG.md
- Base 2153 rows (audit 216 + m1d_train 1102 + demo 835 excluding fresh55 images).
- Add one generic copy for rows whose instruction has 'button' and not 'combobox'
  ("Click the button"), and 8 copies for rows whose instruction has 'combobox'
  ("Click the combobox"); features/targets unchanged from caches.
- Retrain coarse + weighted S256/S512 (same architecture/hyperparams), evaluate
  unchanged fresh55 set.
"""
import gc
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
OUT = ROOT / "results/computer_use/m215_template_augment.json"
PT_DIM = 128


def main():
    t_all = time.time()
    fresh = M13.load_fresh()
    fresh_imgs = {M13.norm(r["path"]) for r in fresh}
    assert len(fresh) == 55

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
    demo = []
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
            demo.append({"id": r["id"], "image": str(sp), "instr": r["instruction"], "W": W, "H": H,
                         "center": [(L + R) / 2.0 * W / sw, (T0 + B) / 2.0 * H / sh]})
    assert len(audit) == 216 and len(gt) == 1102 and len(demo) == 835
    base_rows = audit + gt + demo
    base_instr = [r["instr"] for r in base_rows]
    btn_idx = [i for i, s in enumerate(base_instr) if "button" in (s or "").lower() and "combobox" not in (s or "").lower()]
    combo_idx = [i for i, s in enumerate(base_instr) if "combobox" in (s or "").lower()]
    aug_combo = combo_idx * 8
    train_idx = list(range(len(base_rows))) + btn_idx + aug_combo
    print(f"[data] base={len(base_rows)} button_rows={len(btn_idx)} combobox_rows={len(combo_idx)} "
          f"aug={len(train_idx)} (btn+{len(btn_idx)}, combo+{len(aug_combo)})", flush=True)

    # rebuild rel arrays for base ordering (same deterministic specs as M214)
    def specs_seq(items, lim, seed=20261216):
        rng = np.random.RandomState(seed)
        out = []
        for kind, r in items:
            off = rng.uniform(-lim, lim, size=2)
            tgt = r["center"] if kind == "center" else (r["gt_px"] if kind == "gt" else r["center"])
            out.append((r["image"], tgt[0] + off[0], tgt[1] + off[1], tgt))
        return out

    def relize(specs, size):
        out = []
        for path, cx, cy, tgt in specs:
            im = Image.open(path)
            W, H = im.size
            x0, y0, w, h = M13.crop_sz(im, cx, cy, size)[1]
            out.append(((tgt[0] - x0) / w, (tgt[1] - y0) / h))
        return np.array(out, dtype=np.float32)

    old_items = [("center", r) for r in audit] + [("gt", r) for r in gt]
    rel256_base = np.concatenate([relize(specs_seq(old_items, 100.0), 256),
                                  relize(specs_seq([("center", r) for r in demo], 100.0), 256)], axis=0)
    rel512_base = np.concatenate([relize(specs_seq(old_items, 200.0), 512),
                                  relize(specs_seq([("center", r) for r in demo], 200.0), 512)], axis=0)
    y_base = np.concatenate([
        np.array([[r["a1_px"][0] / r["W"], r["a1_px"][1] / r["H"]] for r in audit], dtype=np.float32),
        np.array([[r["gt_px"][0] / r["W"], r["gt_px"][1] / r["H"]] for r in gt], dtype=np.float32),
        np.array([[r["center"][0] / r["W"], r["center"][1] / r["H"]] for r in demo], dtype=np.float32),
    ], axis=0)

    # text embeddings (base + fresh + generic templates)
    uniq = set(base_instr) | {r["instr"] for r in fresh} | {"Click the button", "Click the combobox"}
    txt = M8.instr_embed(uniq)
    base_txt = np.stack([txt[s] for s in base_instr])
    base_set = len(base_rows)
    train_txt = np.empty((len(train_idx), 768), dtype=np.float32)
    train_txt[:base_set] = base_txt
    for j, i in enumerate(train_idx[base_set:], start=base_set):
        if i in set(btn_idx):
            train_txt[j] = txt["Click the button"]
        else:
            train_txt[j] = txt["Click the combobox"]

    def gather(old_path, demo_path):
        old = np.load(old_path, mmap_mode="r")
        dem = np.load(demo_path, mmap_mode="r")
        out = np.empty((len(train_idx), 576, 128), dtype=np.float16)
        for j, i in enumerate(train_idx):
            if i < 1318:
                out[j] = old[i]
            else:
                out[j] = dem[i - 1318]
        return out

    # coarse head
    t0 = time.time()
    tok = gather(ART / "m208_full_feats.npy", ART / "m214_demo_full.npy")
    coarse = M8.train_pointer(tok, train_txt, y_base[train_idx])
    del tok
    gc.collect()
    torch.cuda.empty_cache()
    print(f"[train] coarse {len(train_idx)} rows in {time.time() - t0:.1f}s", flush=True)
    # refiner 256
    t0 = time.time()
    tok = gather(ART / "m209_crop256_train.npy", ART / "m214_demo_crop256.npy")
    rel_t = rel256_base[train_idx]
    m256 = M11.train_pointer_weighted(tok, train_txt, rel_t, M11.sample_weight(rel_t))
    del tok
    gc.collect()
    torch.cuda.empty_cache()
    print(f"[train] refiner256 in {time.time() - t0:.1f}s", flush=True)
    # refiner 512
    t0 = time.time()
    tok = gather(ART / "m210_crop512_train.npy", ART / "m214_demo_crop512.npy")
    rel_t = rel512_base[train_idx]
    m512 = M11.train_pointer_weighted(tok, train_txt, rel_t, M11.sample_weight(rel_t))
    del tok
    gc.collect()
    torch.cuda.empty_cache()
    print(f"[train] refiner512 in {time.time() - t0:.1f}s", flush=True)

    # fresh55 eval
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

    imgs = [Image.open(r["path"]).convert("RGB") for r in fresh]
    fresh_txt = np.stack([txt[r["instr"]] for r in fresh])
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
    res = {"meta": {"base_rows": 2153, "button_rows": len(btn_idx), "combobox_rows": len(combo_idx),
                    "train_total": len(train_idx), "aug_button": len(btn_idx), "aug_combobox": len(aug_combo),
                    "fresh_rows": n, "fresh_eval": "same fresh55 as M213/M214",
                    "seconds": round(time.time() - t_all, 1)},
           "student": ov, "by_instruction": by_instr, "per_row": per_row,
           "baseline_8b_same_set": 9 / 55,
           "strong_pass_ge_40_and_gt_8b": bool(ov["hit_blend"] >= 0.40 and ov["hit_blend"] > 9 / 55),
           "partial_20_40": bool(0.20 <= ov["hit_blend"] < 0.40),
           "fail_lt_20": bool(ov["hit_blend"] < 0.20)}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", ov, "by_instr", by_instr, flush=True)
    print("[verdict] strong", res["strong_pass_ge_40_and_gt_8b"], "partial", res["partial_20_40"], "fail", res["fail_lt_20"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
