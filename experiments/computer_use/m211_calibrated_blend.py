"""M211: center-weighted refiner training + fixed 0.75/0.25 dual-scale fusion.

Prereg: results/paper/M211_PREREG.md
- Reuse cached S256/S512 training crop features and rel labels; retrain heads with
  per-sample weight = 1 + 3*exp(-0.5*(d/0.15)^2), d=||rel-0.5||.
- Test crops (256/512 around M208 out-of-fold coarse) re-encoded with frozen Florence.
- Arms: A = 0.75*M210_px256 + 0.25*M210_px512 (diagnostic); B/C = weighted S256/S512 only;
  D (primary) = 0.75*weighted_S256 + 0.25*weighted_S512.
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
import torch.nn.functional as F  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoModelForCausalLM, AutoProcessor  # noqa: E402

import m208_pointer_distill as M8  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
PRED = ART / "audit_predictions"
C256 = ART / "m209_crop256_train.npy"
C512 = ART / "m210_crop512_train.npy"
M210 = ROOT / "results/computer_use/m210_dual_scale.json"
OUT = ROOT / "results/computer_use/m211_calibrated_blend.json"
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


def sample_weight(rel):
    d = np.sqrt(((rel - 0.5) ** 2).sum(axis=1))
    return (1.0 + 3.0 * np.exp(-0.5 * (d / 0.15) ** 2)).astype(np.float32)


def train_pointer_weighted(tok_np, txt_np, tgt_np, w_np, seed=20261216, epochs=80, batch=256, lr=1e-3, wd=1e-4):
    torch.manual_seed(seed)
    rng = np.random.RandomState(seed)
    model = M8.Pointer().cuda()
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    tok = torch.tensor(tok_np, dtype=torch.float32, device="cuda")
    txt = torch.tensor(txt_np, dtype=torch.float32, device="cuda")
    tgt = torch.tensor(tgt_np, dtype=torch.float32, device="cuda")
    w = torch.tensor(w_np, dtype=torch.float32, device="cuda")
    n = tok.shape[0]
    tx = tgt[:, 0].clamp(0.0, 0.9999)
    ty = tgt[:, 1].clamp(0.0, 0.9999)
    cell = (ty * M8.N).long() * M8.N + (tx * M8.N).long()
    model.train()
    for ep in range(epochs):
        order = rng.permutation(n)
        for i in range(0, n, batch):
            idx = torch.tensor(order[i:i + batch], device="cuda")
            coord, logits = model(tok[idx], txt[idx])
            ce = F.cross_entropy(logits, cell[idx], reduction="none")
            sl = F.smooth_l1_loss(coord, tgt[idx], beta=0.02, reduction="none").mean(dim=-1)
            ww = w[idx]
            loss = (ww * (ce + sl)).mean() / ww.mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
    model.eval()
    return model


def main():
    t_all = time.time()
    man = json.load(open(ART / "audit_manifest.json", encoding="utf-8"))
    a1 = {r["id"]: r for r in json.load(open(PRED / "layered_A1.json", encoding="utf-8"))["rows"]}
    a3 = {r["id"]: r for r in json.load(open(PRED / "layered_A3u1024.json", encoding="utf-8"))["rows"]}
    m208 = {r["id"]: r for r in json.load(open(ROOT / "results/computer_use/m208_pointer_distillation.json", encoding="utf-8"))["per_row"]}
    m210 = {r["id"]: r for r in json.load(open(M210, encoding="utf-8"))["per_row"]}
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

    rel256 = relize(make_specs(100.0), 256)
    rel512 = relize(make_specs(200.0), 512)
    w256 = sample_weight(rel256)
    w512 = sample_weight(rel512)
    print(f"[weights] 256 mean={w256.mean():.3f} max={w256.max():.2f} | 512 mean={w512.mean():.3f} max={w512.max():.2f}", flush=True)

    feat256 = np.load(C256, mmap_mode="r")
    feat512 = np.load(C512, mmap_mode="r")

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

    stu256, stu512, box256, box512 = [], [], [], []
    for r in audit:
        im = Image.open(r["image"]).convert("RGB")
        cp = m208[r["id"]]["coarse_px"]
        c2, b2 = crop_sz(im, cp[0], cp[1], 256)
        c5, b5 = crop_sz(im, cp[0], cp[1], 512)
        stu256.append(c2); box256.append(b2)
        stu512.append(c5); box512.append(b5)
    print("[feat] re-encoding test crops 256/512...", flush=True)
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
        tok256 = np.stack([np.asarray(feat256[i], dtype=np.float16) for i in idx], axis=0)
        m256 = train_pointer_weighted(tok256.astype(np.float32), txt_tr, rel256[idx], w256[idx])
        tok512 = np.stack([np.asarray(feat512[i], dtype=np.float16) for i in idx], axis=0)
        m512 = train_pointer_weighted(tok512.astype(np.float32), txt_tr, rel512[idx], w512[idx])
        c256 = M8.pred_pointer(m256, np.stack([t256[i] for i in te_a], 0).astype(np.float32), audit_txt[te_a])
        c512 = M8.pred_pointer(m512, np.stack([t512[i] for i in te_a], 0).astype(np.float32), audit_txt[te_a])

        def map_pt(rel, box):
            x0, y0, w, h = box
            return [float(x0 + rel[0] * w), float(y0 + rel[1] * h)]

        def hit(px, r):
            L, T0, R, B = r["rect"]
            return bool(L <= px[0] <= R and T0 <= px[1] <= B)

        fr = []
        for j, i in enumerate(te_a):
            r = audit[i]
            p256 = map_pt(c256[j], box256[i])
            p512 = map_pt(c512[j], box512[i])
            blend_d = [0.75 * p256[0] + 0.25 * p512[0], 0.75 * p256[1] + 0.25 * p512[1]]
            a256 = m210[r["id"]]["px256"]
            a512 = m210[r["id"]]["px512"]
            blend_a = [0.75 * a256[0] + 0.25 * a512[0], 0.75 * a256[1] + 0.25 * a512[1]]
            rec = {"id": r["id"], "fold": g, "task": r["task"],
                   "hit_A_blend_M210": hit(blend_a, r),
                   "hit_B_w256": hit(p256, r), "hit_C_w512": hit(p512, r),
                   "hit_D_wblend": hit(blend_d, r),
                   "hit_256_base": m210[r["id"]]["hit256"],
                   "hit_select_base": m210[r["id"]]["hit_select"],
                   "p256_w": [round(v, 1) for v in p256],
                   "p512_w": [round(v, 1) for v in p512],
                   "blendD": [round(v, 1) for v in blend_d]}
            per_row.append(rec); fr.append(rec)
        rate = lambda k, rs=fr: round(sum(1 for x in rs if x[k]) / max(len(rs), 1), 3)
        rr = {"fold_group": g, "n_test": len(te_a),
              "A_blend_M210": rate("hit_A_blend_M210"), "B_w256": rate("hit_B_w256"),
              "C_w512": rate("hit_C_w512"), "D_wblend": rate("hit_D_wblend"),
              "base_select": rate("hit_select_base")}
        fold_rows.append(rr)
        print("[fold]", rr, flush=True)

    n = len(per_row)
    def overall(k):
        return round(sum(1 for x in per_row if x[k]) / max(n, 1), 4)
    ov = {"n": n, "A_blend_M210": overall("hit_A_blend_M210"),
          "B_w256": overall("hit_B_w256"), "C_w512": overall("hit_C_w512"),
          "D_wblend": overall("hit_D_wblend"), "base_select": overall("hit_select_base")}
    res = {"meta": {"rows": n, "task_groups": groups, "teacher": "A1/A3u cached; M208 coarse out-of-fold",
                    "weight_formula": "1 + 3*exp(-0.5*(d/0.15)^2), d=||rel-0.5||",
                    "blend": "0.75*S256 + 0.25*S512",
                    "seconds": round(time.time() - t_all, 1)},
           "overall": ov, "folds": fold_rows,
           "pass_strong": bool(ov["D_wblend"] >= 0.55),
           "partial": bool(0.50 <= ov["D_wblend"] < 0.55),
           "fail": bool(ov["D_wblend"] < 0.50),
           "per_row": per_row}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", ov, "strong", res["pass_strong"], "partial", res["partial"], "fail", res["fail"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
