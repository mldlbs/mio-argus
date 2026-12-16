"""M202: vision-augmented candidate ranking on real QGIS candidates.

Prereg: results/paper/M202_PREREG.md
- Same manifest/candidates/labels/folds as M201 (results/computer_use/m201_candidate_ranker.json).
- Visual features: frozen google/vit-base-patch16-224 CLS (768-d) on candidate context crops
  (screen rect padded by 0.5*max(w,h), mapped to screenshot, resized 224, ImageNet normalize).
- Per fold: PCA of visual embeddings (k=32, fit on train candidates only), concatenated with the
  54 metadata features; same MLP/hyperparams as M201. Diagnostics: metadata-only and visual-only arms.
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
from PIL import Image  # noqa: E402

import candidate_bench as cb  # noqa: E402
import m201_candidate_ranker as M1  # noqa: E402

VIT_SNAP = sorted((ROOT / "artifacts/hf_cache/models--google--vit-base-patch16-224/snapshots").glob("*"))[0]
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def crop_tensor(row, img, W, H, rect, size=224):
    sw, sh = row.get("screen", [2560, 1440])[:2]
    ix, iy = W / sw, H / sh
    x, y, w, h = [float(v) for v in rect[:4]]
    pad = 0.5 * max(w, h)
    x0 = max(0.0, x - pad) * ix
    y0 = max(0.0, y - pad) * iy
    x1 = min(float(sw), x + w + pad) * ix
    y1 = min(float(sh), y + h + pad) * iy
    if x1 - x0 < 2:
        x1 = min(float(W), x0 + 2)
    if y1 - y0 < 2:
        y1 = min(float(H), y0 + 2)
    xa = max(0, min(W - 2, int(round(x0))))
    ya = max(0, min(H - 2, int(round(y0))))
    xb = max(xa + 1, min(W, int(round(x1))))
    yb = max(ya + 1, min(H, int(round(y1))))
    box = (xa, ya, xb, yb)
    im = img.crop(box).resize((size, size), Image.BICUBIC)
    a = np.asarray(im, dtype=np.float32) / 255.0
    a = (a - MEAN) / STD
    return np.transpose(a, (2, 0, 1))


def compute_visual(man, rows_with_cands, cache_path, batch=32):
    """Compute or load frozen ViT CLS embeddings aligned to rows_with_cands candidates."""
    if cache_path.exists():
        try:
            z = np.load(cache_path, allow_pickle=True)
            offs = [int(v) for v in z["offsets"]]
            if offs == [len(r["cands"]) for r in rows_with_cands]:
                emb = z["emb"].astype(np.float32)
                if len(emb) == sum(offs):
                    print(f"[visual] cache hit {cache_path.name} emb={emb.shape}", flush=True)
                    return emb, 0.0
        except Exception as e:  # noqa: BLE001
            print(f"[visual] cache unusable: {e}", flush=True)

    from transformers import ViTModel
    t0 = time.time()
    model = ViTModel.from_pretrained(str(VIT_SNAP), local_files_only=True,
                                     torch_dtype=torch.float16).to("cuda").eval()
    print(f"[visual] loaded ViT {VIT_SNAP.name} in {time.time() - t0:.1f}s", flush=True)
    all_emb = []
    t1 = time.time()
    for ri, r in enumerate(rows_with_cands):
        raw = man["rows"][r["row_index"]]
        path = Path(raw["image"])
        if not path.is_absolute():
            path = ROOT / path
        img = Image.open(path).convert("RGB")
        W, H = img.size
        tensors = [crop_tensor(raw, img, W, H, c["rect"]) for c in r["cands"]]
        row_embs = []
        with torch.no_grad():
            for j in range(0, len(tensors), batch):
                x = torch.from_numpy(np.stack(tensors[j:j + batch])).half().to("cuda")
                out = model(pixel_values=x).last_hidden_state[:, 0]
                row_embs.append(out.float().cpu().numpy())
        all_emb.append(np.concatenate(row_embs, axis=0))
        if (ri + 1) % 10 == 0:
            print(f"[visual] {ri + 1}/{len(rows_with_cands)} rows {time.time() - t1:.0f}s", flush=True)
    emb = np.concatenate(all_emb, axis=0)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache_path, emb=emb.astype(np.float16),
                        offsets=np.array([len(r["cands"]) for r in rows_with_cands], dtype=np.int64))
    dt = time.time() - t1
    print(f"[visual] computed {emb.shape} in {dt:.1f}s", flush=True)
    return emb, dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=str(ROOT / "artifacts/computer_use_inloop/cand_manifest.json"))
    ap.add_argument("--m201", default=str(ROOT / "results/computer_use/m201_candidate_ranker.json"))
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--epochs", type=int, default=80)
    ap.add_argument("--hidden", type=int, default=64)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--wd", type=float, default=1e-4)
    ap.add_argument("--pca", type=int, default=32)
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--out", default=str(ROOT / "results/computer_use/m202_visual_ranker.json"))
    ap.add_argument("--cache", default=str(ROOT / "artifacts/computer_use_inloop/m202_vit_candidates.npz"))
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    man = json.load(open(args.manifest, encoding="utf-8"))
    idf = cb.idf_map(man, "affordances")
    rows = []
    for ri, r in enumerate(man["rows"]):
        cands = cb.dedupe(r.get("affordances") or [], r.get("screen"))
        lab = cb.label_index(r, cands) if cands else None
        instr = r.get("instruction") or ""
        phrase = M1.phrase_of_instruction(instr)
        itoks = set(cb.toks(instr))
        role = cb.role_of(instr)
        W, H = (r.get("screen") or [2560, 1440])[:2]
        tot = sum(idf.get(t, 0.0) for t in itoks)
        X = np.asarray([M1.feats(a, r, instr, phrase, itoks, tot, idf, role, W, H) for a in cands],
                       dtype=np.float32)
        rows.append({"id": r["id"], "row_index": ri, "instruction": instr, "cands": cands,
                     "label": lab, "X": X, "fold": M1.hash_fold(r["id"], args.folds)})
    recallable = [r for r in rows if r["label"] is not None and r["X"].size > 0]
    print(f"[data] rows={len(rows)} recallable={len(recallable)} meta_dim={recallable[0]['X'].shape[1]}", flush=True)

    emb, vis_s = compute_visual(man, recallable, Path(args.cache))
    offs = [0]
    for r in recallable:
        offs.append(offs[-1] + len(r["cands"]))
    for i, r in enumerate(recallable):
        r["V"] = emb[offs[i]:offs[i + 1]]

    def train_arm(name, use_meta, use_vis):
        torch.manual_seed(args.seed)
        all_m = []
        fold_rows = []
        for k in range(args.folds):
            train = [r for r in recallable if r["fold"] != k]
            test = [r for r in recallable if r["fold"] == k]
            if not test:
                continue
            Vtr = np.concatenate([r["V"] for r in train], axis=0)
            vmu = Vtr.mean(axis=0)
            if use_vis:
                # PCA on train candidates only
                Xc = Vtr - vmu
                # use covariance eig for speed (15k x 768)
                cov = (Xc.T @ Xc) / max(len(Xc), 1)
                w, vec = np.linalg.eigh(cov)
                idx = np.argsort(w)[::-1][:args.pca]
                comps = vec[:, idx].astype(np.float32)

            def feat(r):
                parts = []
                if use_meta:
                    parts.append(r["X"])
                if use_vis:
                    pv = ((r["V"] - vmu) @ comps).astype(np.float32)
                    parts.append(pv)
                return np.concatenate(parts, axis=1)
            Ftr = np.concatenate([feat(r) for r in train], axis=0)
            fmu = Ftr.mean(axis=0)
            fsd = Ftr.std(axis=0) + 1e-6
            model = M1.Ranker(Ftr.shape[1], args.hidden)
            opt = torch.optim.Adam(model.parameters(), lr=args.lr, weight_decay=args.wd)
            model.train()
            for ep in range(args.epochs):
                opt.zero_grad()
                losses = []
                for r in train:
                    Xf = torch.tensor((feat(r) - fmu) / fsd, dtype=torch.float32)
                    logits = model(Xf)
                    losses.append(nn.functional.cross_entropy(logits.unsqueeze(0), torch.tensor([r["label"]])))
                torch.stack(losses).mean().backward()
                opt.step()
            model.eval()
            with torch.no_grad():
                for r in test:
                    Xf = torch.tensor((feat(r) - fmu) / fsd, dtype=torch.float32)
                    scores = model(Xf).numpy().tolist()
                    m = M1.rank_metrics(scores, r["label"])
                    m.update({"id": r["id"], "fold": k, "n_cands": len(r["cands"])})
                    all_m.append(m)
            ft = [m for m in all_m if m["fold"] == k]
            fold_rows.append({"fold": k, "n_test": len(test),
                              "top1": round(sum(m["top1"] for m in ft) / max(len(ft), 1), 3),
                              "top3": round(sum(m["top3"] for m in ft) / max(len(ft), 1), 3),
                              "mrr": round(sum(m["rr"] for m in ft) / max(len(ft), 1), 3)})
        n = len(all_m)
        agg = {"n": n, "top1": sum(m["top1"] for m in all_m) / max(n, 1),
               "top3": sum(m["top3"] for m in all_m) / max(n, 1),
               "mrr": sum(m["rr"] for m in all_m) / max(n, 1)}
        print(f"[arm:{name}] top1={agg['top1']:.3f} top3={agg['top3']:.3f} mrr={agg['mrr']:.3f}", flush=True)
        return {"name": name, "agg": agg, "folds": fold_rows, "per_row": all_m}

    meta_arm = train_arm("meta_only", True, False)
    vis_arm = train_arm("visual_only_pca32", False, True)
    combo = train_arm("meta+visual_pca32", True, True)
    m201 = json.load(open(args.m201, encoding="utf-8"))
    combo_top1 = combo["agg"]["top1"]
    result = {
        "meta": {"manifest": args.manifest, "rows": len(rows), "recallable": len(recallable),
                 "folds": args.folds, "epochs": args.epochs, "hidden": args.hidden,
                 "lr": args.lr, "wd": args.wd, "pca": args.pca, "seed": args.seed,
                 "vit": str(VIT_SNAP), "visual_dim": int(emb.shape[1]),
                 "visual_extract_s": round(vis_s, 1)},
        "m201_reference": m201.get("model_listwise_mlp"),
        "arms": {"meta_only": meta_arm, "visual_only_pca32": vis_arm, "meta+visual_pca32": combo},
        "pass_ge_60": bool(combo_top1 >= 0.60),
        "strong_ge_65": bool(combo_top1 >= 0.65),
        "fail_le_m201": bool(combo_top1 <= 0.544),
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[out] {args.out}", flush=True)
    print(f"[summary] m201={m201.get('model_listwise_mlp', {}).get('top1')} combo={combo_top1:.3f} "
          f"visual_only={vis_arm['agg']['top1']:.3f} meta_only={meta_arm['agg']['top1']:.3f} "
          f"pass>=60={result['pass_ge_60']} strong>=65={result['strong_ge_65']}", flush=True)


if __name__ == "__main__":
    main()
