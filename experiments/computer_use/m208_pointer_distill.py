"""M208: Florence-2 vision spatial tokens + cross-modal pointer head distillation.

Prereg: results/paper/M208_PREREG.md
- Vision: frozen Florence-2-base _encode_image on 768 input -> drop spatial_avg_pool token (idx 0),
  keep 576 spatial tokens (24x24x768); fixed random projection 768->128.
- Text: frozen GPT2 wte mean embedding (768).
- Pointer head: query/q (768->192), keys/v (128->192), attention softmax over 576 cells;
  coord = soft-argmax(grid centers) + 0.05*tanh(residual MLP([ctx,q]));
  loss = CE(cell from target) + smooth_l1(coord, target, beta=0.02).
- Coarse (full image) trained on teacher A1 (audit) + GT click (m1d train filtered per fold);
  refiner (512 crop -> 768) trained on teacher A3u rel (audit crops) + GT jitter rel (m1d valid).
- 4 task groups leave-one-task-out on 216 audit rows; cascade coarse -> crop512 -> refiner -> hit@rect_img.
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
import torch.nn.functional as F  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoModelForCausalLM, AutoProcessor, AutoTokenizer, GPT2Model  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
PRED = ART / "audit_predictions"
FULL_CACHE = ART / "m208_full_feats.npy"
CROP_CACHE = ART / "m208_crop_feats.npy"
GPT2_SNAP = sorted((ROOT / "artifacts/hf_cache/models--gpt2/snapshots").glob("*"))[0]
P_FLOR = "microsoft/Florence-2-base"
PT_DIM = 128
N = 24
T = N * N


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


class Pointer(nn.Module):
    def __init__(self, img_dim=PT_DIM, txt_dim=768, d=192):
        super().__init__()
        self.q = nn.Linear(txt_dim, d)
        self.k = nn.Linear(img_dim, d)
        self.v = nn.Linear(img_dim, d)
        self.res = nn.Sequential(nn.Linear(2 * d, d), nn.ReLU(), nn.Linear(d, 2))
        yy, xx = torch.meshgrid(torch.arange(N, dtype=torch.float32),
                                torch.arange(N, dtype=torch.float32), indexing="ij")
        grid = torch.stack([(xx.reshape(-1) + 0.5) / N, (yy.reshape(-1) + 0.5) / N], dim=1)
        self.register_buffer("grid", grid)  # row-major 576 x 2

    def forward(self, tok, txt):
        q = self.q(txt).unsqueeze(1)                      # B,1,d
        k = self.k(tok)                                    # B,T,d
        v = self.v(tok)                                    # B,T,d
        logits = (k * q).sum(-1) / math.sqrt(q.shape[-1])  # B,T
        att = torch.softmax(logits, dim=-1)
        ctx = (att.unsqueeze(-1) * v).sum(dim=1)           # B,d
        csoft = (att.unsqueeze(-1) * self.grid.unsqueeze(0)).sum(dim=1)  # B,2
        res = self.res(torch.cat([ctx, q.squeeze(1)], dim=-1))
        coord = csoft + 0.05 * torch.tanh(res)
        return coord, logits


def train_pointer(tok_np, txt_np, tgt_np, seed=20261216, epochs=80, batch=256, lr=1e-3, wd=1e-4):
    torch.manual_seed(seed)
    rng = np.random.RandomState(seed)
    model = Pointer().cuda()
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    tok = torch.tensor(tok_np, dtype=torch.float32, device="cuda")
    txt = torch.tensor(txt_np, dtype=torch.float32, device="cuda")
    tgt = torch.tensor(tgt_np, dtype=torch.float32, device="cuda")
    n = tok.shape[0]
    # target cell index (row-major)
    tx = tgt[:, 0].clamp(0.0, 0.9999)
    ty = tgt[:, 1].clamp(0.0, 0.9999)
    cell = (ty * N).long() * N + (tx * N).long()
    model.train()
    for ep in range(epochs):
        order = rng.permutation(n)
        for i in range(0, n, batch):
            idx = torch.tensor(order[i:i + batch], device="cuda")
            coord, logits = model(tok[idx], txt[idx])
            loss = F.cross_entropy(logits, cell[idx]) + F.smooth_l1_loss(coord, tgt[idx], beta=0.02)
            opt.zero_grad()
            loss.backward()
            opt.step()
    model.eval()
    return model


def pred_pointer(model, tok_np, txt_np, batch=256):
    tok = torch.tensor(tok_np, dtype=torch.float32, device="cuda")
    txt = torch.tensor(txt_np, dtype=torch.float32, device="cuda")
    outs = []
    with torch.no_grad():
        for i in range(0, len(tok), batch):
            c, _ = model(tok[i:i + batch], txt[i:i + batch])
            outs.append(c.cpu().numpy())
    return np.concatenate(outs, axis=0)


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
        k = max(int(mask[i].sum()), 1)
        out[s] = wte[ids[i][:k]].mean(axis=0).astype(np.float32)
    print(f"[text] GPT2 wte {len(items)} instructions dim={wte.shape[1]}", flush=True)
    return out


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
                      "rect": [L, T0, R, B], "a1_px": [float(v) for v in pa["px"]],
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

    # teacher A1 offset distribution and deterministic GT jitter crops (same recipe as M207)
    offsets = []
    for r in audit:
        L, T0, R, B = r["rect"]
        offsets.append((r["a1_px"][0] - (L + R) / 2.0, r["a1_px"][1] - (T0 + B) / 2.0))
    rng = np.random.RandomState(20261216)
    for r in gt:
        dx, dy = offsets[rng.randint(0, len(offsets))]
        dx, dy = dx * 0.8, dy * 0.8
        W, H = r["W"], r["H"]
        cx, cy = r["gt_px"][0] + dx, r["gt_px"][1] + dy
        half = 256
        x0 = max(0, min(W - 1, int(cx) - half)); y0 = max(0, min(H - 1, int(cy) - half))
        x1 = min(W, x0 + 512); y1 = min(H, y0 + 512)
        x0 = max(0, x1 - 512); y0 = max(0, y1 - 512)
        rx, ry = (r["gt_px"][0] - x0) / (x1 - x0), (r["gt_px"][1] - y0) / (y1 - y0)
        r["crop_center"] = [cx, cy]
        r["rel"] = [rx, ry]
        r["rel_valid"] = bool(0.0 <= rx <= 1.0 and 0.0 <= ry <= 1.0)
    print(f"[data] jitter valid {sum(r['rel_valid'] for r in gt)}/{len(gt)}", flush=True)

    # load Florence vision encoder (full model used only for _encode_image)
    from transformers import AutoModelForCausalLM
    import sys as _sys
    from finetune_florence_tk import MODEL as F_MODEL  # noqa: E402
    flor = AutoModelForCausalLM.from_pretrained(F_MODEL, trust_remote_code=True,
                                                torch_dtype=torch.float16).to("cuda").eval()
    proc = AutoProcessor.from_pretrained(F_MODEL, trust_remote_code=True)
    rngR = np.random.RandomState(20261216)
    Rproj = rngR.normal(0.0, 1.0 / math.sqrt(768.0), size=(768, PT_DIM)).astype(np.float32)
    Rproj_t = torch.from_numpy(Rproj).cuda()
    print("[flor] loaded; params vision_tower=%.1fM full=%.1fM" %
          (sum(p.numel() for p in flor.vision_tower.parameters()) / 1e6,
           sum(p.numel() for p in flor.parameters()) / 1e6), flush=True)

    def encode_imgs(ims, batch=16):
        outs = []
        for i in range(0, len(ims), batch):
            x = proc(images=ims[i:i + batch], return_tensors="pt")["pixel_values"].half().to("cuda")
            with torch.no_grad():
                f = flor._encode_image(x)  # (B,577,768): [spatial_avg, 576 spatial]
                f = f[:, 1:, :].float() @ Rproj_t
            outs.append(f.half().cpu().numpy())
        return np.concatenate(outs, axis=0)

    # Build full+crop features for audit+m1d (cache)
    n_full = len(audit) + len(gt)
    if FULL_CACHE.exists() and CROP_CACHE.exists():
        full_feats = np.load(FULL_CACHE, mmap_mode="r")
        crop_feats = np.load(CROP_CACHE, mmap_mode="r")
        if full_feats.shape[:2] != (n_full, T) or crop_feats.shape[:2] != (n_full, T):
            full_feats = crop_feats = None
    else:
        full_feats = crop_feats = None
    if full_feats is None:
        t0 = time.time()
        full_all, crop_all = [], []
        all_rows = [(r["image"], None) for r in audit] + [(r["image"], tuple(r["crop_center"])) for r in gt]
        batch = 16
        for i in range(0, len(all_rows), batch):
            chunk = all_rows[i:i + batch]
            ims, crops = [], []
            for path, cc in chunk:
                im = Image.open(path).convert("RGB")
                ims.append(im)
                if cc is None:
                    crops.append(im)
                else:
                    c, _ = crop512(im, cc[0], cc[1], 512)
                    crops.append(c)
            full_all.append(encode_imgs(ims))
            crop_all.append(encode_imgs(crops))
            if (i // batch) % 10 == 0:
                print(f"[feat] {min(i + batch, len(all_rows))}/{len(all_rows)} {time.time() - t0:.0f}s", flush=True)
        full_feats = np.concatenate(full_all, axis=0)
        crop_feats = np.concatenate(crop_all, axis=0)
        np.save(FULL_CACHE, full_feats)
        np.save(CROP_CACHE, crop_feats)
        print(f"[feat] saved {full_feats.shape}/{crop_feats.shape} in {time.time() - t0:.1f}s", flush=True)
    else:
        print(f"[feat] cache loaded {full_feats.shape}/{crop_feats.shape}", flush=True)

    # audit teacher crop boxes / a3_rel
    for r in audit:
        im = Image.open(r["image"]).convert("RGB")
        c, box = crop512(im, r["a1_px"][0], r["a1_px"][1], 512)
        r["a1_box"] = box
        x0, y0, w, h = box
        r["a3_rel"] = [(r["a3_px"][0] - x0) / w, (r["a3_px"][1] - y0) / h]

    uniq = {r["instr"] for r in audit} | {r["instr"] for r in gt}
    txt = instr_embed(uniq)
    audit_txt = np.stack([txt[r["instr"]] for r in audit])
    gt_txt = np.stack([txt[r["instr"]] for r in gt])

    groups = sorted({r["task"] for r in audit})
    per_row, fold_rows = [], []
    for g in groups:
        tr_a = [i for i, r in enumerate(audit) if r["task"] != g]
        te_a = [i for i, r in enumerate(audit) if r["task"] == g]
        test_screens = {str(audit[i]["image"]).lower() for i in te_a}
        tr_g = [i for i, r in enumerate(gt) if r["prefix"] != g and str(r["image"]).lower() not in test_screens]
        tr_g_ref = [i for i in tr_g if gt[i]["rel_valid"]]
        # coarse data (tok: [N, 576, 128])
        co_tok = np.stack([np.asarray(full_feats[i], dtype=np.float16) for i in tr_a], axis=0)
        co_txt = audit_txt[tr_a]
        co_y = np.array([[audit[i]["a1_px"][0] / audit[i]["W"], audit[i]["a1_px"][1] / audit[i]["H"]] for i in tr_a], dtype=np.float32)
        if tr_g:
            co_tok = np.concatenate([co_tok, np.stack([np.asarray(full_feats[len(audit) + i], dtype=np.float16) for i in tr_g], axis=0)], axis=0)
            co_txt = np.concatenate([co_txt, gt_txt[tr_g]], axis=0)
            co_y = np.concatenate([co_y, np.array([[gt[i]["gt_px"][0] / gt[i]["W"], gt[i]["gt_px"][1] / gt[i]["H"]] for i in tr_g], dtype=np.float32)], axis=0)
        coarse = train_pointer(co_tok.astype(np.float32), co_txt, co_y)
        # refiner data
        rf_tok = np.stack([np.asarray(crop_feats[i], dtype=np.float16) for i in tr_a], axis=0)
        rf_txt = audit_txt[tr_a]
        rf_y = np.array([audit[i]["a3_rel"] for i in tr_a], dtype=np.float32)
        if tr_g_ref:
            rf_tok = np.concatenate([rf_tok, np.stack([np.asarray(crop_feats[len(audit) + i], dtype=np.float16) for i in tr_g_ref], axis=0)], axis=0)
            rf_txt = np.concatenate([rf_txt, gt_txt[tr_g_ref]], axis=0)
            rf_y = np.concatenate([rf_y, np.array([gt[i]["rel"] for i in tr_g_ref], dtype=np.float32)], axis=0)
        refine = train_pointer(rf_tok.astype(np.float32), rf_txt, rf_y)
        # test coarse
        te_tok = np.stack([np.asarray(full_feats[i], dtype=np.float16) for i in te_a], axis=0).astype(np.float32)
        cp = pred_pointer(coarse, te_tok, audit_txt[te_a])
        # test cascade crops
        stu_crops, stu_boxes = [], []
        for j, i in enumerate(te_a):
            r = audit[i]
            im = Image.open(r["image"]).convert("RGB")
            c, box = crop512(im, cp[j, 0] * r["W"], cp[j, 1] * r["H"], 512)
            stu_crops.append(c)
            stu_boxes.append(box)
        stu_feat = encode_imgs(stu_crops)
        sp = pred_pointer(refine, stu_feat.astype(np.float32), audit_txt[te_a])
        # oracle refiner on teacher crops
        or_tok = np.stack([np.asarray(crop_feats[i], dtype=np.float16) for i in te_a], axis=0).astype(np.float32)
        op = pred_pointer(refine, or_tok, audit_txt[te_a])

        def hit(px, r):
            L, T0, R, B = r["rect"]
            return bool(L <= px[0] <= R and T0 <= px[1] <= B)

        fr = []
        for j, i in enumerate(te_a):
            r = audit[i]
            W, H = r["W"], r["H"]
            coarse_px = [float(cp[j, 0] * W), float(cp[j, 1] * H)]
            x0, y0, w, h = stu_boxes[j]
            casc_px = [float(x0 + sp[j, 0] * w), float(y0 + sp[j, 1] * h)]
            x0t, y0t, wt, ht = r["a1_box"]
            oracle_px = [float(x0t + op[j, 0] * wt), float(y0t + op[j, 1] * ht)]
            rec = {"id": r["id"], "fold": g, "task": r["task"],
                   "coarse_hit": hit(coarse_px, r), "oracle_ref_hit": hit(oracle_px, r),
                   "cascade_hit": hit(casc_px, r),
                   "teacher_a1_hit": hit(r["a1_px"], r), "teacher_a3_hit": hit(r["a3_px"], r),
                   "coarse_px": [round(v, 1) for v in coarse_px],
                   "cascade_px": [round(v, 1) for v in casc_px],
                   "oracle_px": [round(v, 1) for v in oracle_px]}
            per_row.append(rec); fr.append(rec)
        def rate(key, rs=fr):
            return round(sum(1 for x in rs if x[key]) / max(len(rs), 1), 3)
        rr = {"fold_group": g, "n_test": len(te_a), "n_train_audit": len(tr_a), "n_train_gt": len(tr_g),
              "gt_refiner_valid": len(tr_g_ref), "coarse_hit": rate("coarse_hit"),
              "oracle_ref_hit": rate("oracle_ref_hit"), "cascade_hit": rate("cascade_hit"),
              "teacher_a1_hit": rate("teacher_a1_hit"), "teacher_a3_hit": rate("teacher_a3_hit")}
        fold_rows.append(rr)
        print("[fold]", rr, flush=True)

    n = len(per_row)
    def overall(k):
        return sum(1 for x in per_row if x[k]) / max(n, 1)
    # parameter count of deployed pieces
    vision_params = sum(p.numel() for p in flor.vision_tower.parameters()) + sum(
        p.numel() for p in [flor.image_projection, flor.image_proj_norm.weight, flor.image_proj_norm.bias])
    pointer_params = 2 * sum(p.numel() for p in Pointer().parameters())
    wte_params = 50257 * 768
    res = {"meta": {"rows": n, "task_groups": groups, "teacher": "A1/A3u cached",
                    "gt_rows": len(gt), "vision": "Florence-2-base _encode_image 24x24x768 -> fixed random proj 128",
                    "text": "GPT2 wte mean 768", "pointer_d": 192, "pointer_params_per_head": pointer_params // 2,
                    "vision_params_M": round(vision_params / 1e6, 1), "wte_params_M": round(wte_params / 1e6, 1),
                    "learned_heads_M": round(pointer_params / 1e6, 2),
                    "seconds": round(time.time() - t_all, 1)},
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
    out = ROOT / "results/computer_use/m208_pointer_distillation.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", res["overall"], "strong", res["pass_strong"], "partial", res["partial"], "fail", res["fail"], flush=True)
    print(f"[out] {out}", flush=True)


if __name__ == "__main__":
    main()
