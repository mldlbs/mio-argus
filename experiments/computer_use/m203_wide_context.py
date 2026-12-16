"""M203: wide-context visual feature ablation for real QGIS candidate ranking.

Prereg: results/paper/M203_PREREG.md
- Same 68 recallable rows / same 5-fold hash as M201/M202.
- Tight visual embeddings loaded from m202 cache (pad 0.5x); wide visual embeddings computed with
  frozen ViT-base-224 CLS on crops padded by 2.0*max(w,h), cached in m203_vit_wide.npz.
- Per-fold PCA32 separately for tight/wide; compare meta+tight (M202), meta+wide, meta+tight+wide.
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
import m202_visual_ranker as M2  # noqa: E402

VIT_SNAP = M2.VIT_SNAP


def crop_tensor_pad(row, img, W, H, rect, pad_frac, size=224):
    sw, sh = row.get("screen", [2560, 1440])[:2]
    ix, iy = W / sw, H / sh
    x, y, w, h = [float(v) for v in rect[:4]]
    pad = pad_frac * max(w, h)
    xa = max(0, min(W - 2, int(round(max(0.0, x - pad) * ix))))
    ya = max(0, min(H - 2, int(round(max(0.0, y - pad) * iy))))
    xb = max(xa + 1, min(W, int(round(min(float(sw), x + w + pad) * ix))))
    yb = max(ya + 1, min(H, int(round(min(float(sh), y + h + pad) * iy))))
    im = img.crop((xa, ya, xb, yb)).resize((size, size), Image.BICUBIC)
    a = np.asarray(im, dtype=np.float32) / 255.0
    a = (a - M2.MEAN) / M2.STD
    return np.transpose(a, (2, 0, 1))


def compute_wide(man, rows_with_cands, cache_path, pad_frac=2.0, batch=32):
    if cache_path.exists():
        try:
            z = np.load(cache_path, allow_pickle=True)
            offs = [int(v) for v in z["offsets"]]
            if offs == [len(r["cands"]) for r in rows_with_cands]:
                emb = z["emb"].astype(np.float32)
                if len(emb) == sum(offs):
                    print(f"[wide] cache hit {cache_path.name} emb={emb.shape}", flush=True)
                    return emb, 0.0
        except Exception as e:  # noqa: BLE001
            print(f"[wide] cache unusable: {e}", flush=True)
    from transformers import ViTModel
    model = ViTModel.from_pretrained(str(VIT_SNAP), local_files_only=True,
                                     torch_dtype=torch.float16).to("cuda").eval()
    t0 = time.time()
    all_emb = []
    for ri, r in enumerate(rows_with_cands):
        raw = man["rows"][r["row_index"]]
        path = Path(raw["image"])
        if not path.is_absolute():
            path = ROOT / path
        img = Image.open(path).convert("RGB")
        W, H = img.size
        tensors = [crop_tensor_pad(raw, img, W, H, c["rect"], pad_frac) for c in r["cands"]]
        row_embs = []
        with torch.no_grad():
            for j in range(0, len(tensors), batch):
                x = torch.from_numpy(np.stack(tensors[j:j + batch])).half().to("cuda")
                out = model(pixel_values=x).last_hidden_state[:, 0]
                row_embs.append(out.float().cpu().numpy())
        all_emb.append(np.concatenate(row_embs, axis=0))
        if (ri + 1) % 20 == 0:
            print(f"[wide] {ri + 1}/{len(rows_with_cands)} rows {time.time() - t0:.0f}s", flush=True)
    emb = np.concatenate(all_emb, axis=0)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache_path, emb=emb.astype(np.float16),
                        offsets=np.array([len(r["cands"]) for r in rows_with_cands], dtype=np.int64))
    dt = time.time() - t0
    print(f"[wide] computed {emb.shape} in {dt:.1f}s", flush=True)
    return emb, dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=str(ROOT / "artifacts/computer_use_inloop/cand_manifest.json"))
    ap.add_argument("--m202", default=str(ROOT / "results/computer_use/m202_visual_ranker.json"))
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--epochs", type=int, default=80)
    ap.add_argument("--hidden", type=int, default=64)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--wd", type=float, default=1e-4)
    ap.add_argument("--pca", type=int, default=32)
    ap.add_argument("--pad-wide", type=float, default=2.0)
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--tight-cache", default=str(ROOT / "artifacts/computer_use_inloop/m202_vit_candidates.npz"))
    ap.add_argument("--wide-cache", default=str(ROOT / "artifacts/computer_use_inloop/m203_vit_wide.npz"))
    ap.add_argument("--out", default=str(ROOT / "results/computer_use/m203_wide_context_ranker.json"))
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

    z = np.load(args.tight_cache, allow_pickle=True)
    offs = [int(v) for v in z["offsets"]]
    assert offs == [len(r["cands"]) for r in recallable], "tight cache offsets mismatch"
    tight = z["emb"].astype(np.float32)
    wide, wide_s = compute_wide(man, recallable, Path(args.wide_cache), pad_frac=args.pad_wide)
    o = [0]
    for r in recallable:
        o.append(o[-1] + len(r["cands"]))
    for i, r in enumerate(recallable):
        r["T"] = tight[o[i]:o[i + 1]]
        r["W"] = wide[o[i]:o[i + 1]]
    print(f"[visual] tight={tight.shape} wide={wide.shape} wide_extract_s={wide_s:.1f}", flush=True)

    def train_arm(name, arms):
        torch.manual_seed(args.seed)
        all_m, fold_rows = [], []
        for k in range(args.folds):
            train = [r for r in recallable if r["fold"] != k]
            test = [r for r in recallable if r["fold"] == k]
            if not test:
                continue
            proj = {}
            for key in ("T", "W"):
                if key not in arms:
                    continue
                Vtr = np.concatenate([r[key] for r in train], axis=0)
                vmu = Vtr.mean(axis=0)
                Xc = Vtr - vmu
                cov = (Xc.T @ Xc) / max(len(Xc), 1)
                w, vec = np.linalg.eigh(cov)
                idx = np.argsort(w)[::-1][:args.pca]
                comps = vec[:, idx].astype(np.float32)
                proj[key] = (vmu, comps)

            def feat(r):
                parts = []
                if "M" in arms:
                    parts.append(r["X"])
                for key in ("T", "W"):
                    if key in arms:
                        vmu, comps = proj[key]
                        parts.append(((r[key] - vmu) @ comps).astype(np.float32))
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
                    losses.append(nn.functional.cross_entropy(model(Xf).unsqueeze(0), torch.tensor([r["label"]])))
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

    arms_res = {
        "meta+wide_pca32": train_arm("meta+wide_pca32", ("M", "W")),
        "meta+tight_pca32_repro": train_arm("meta+tight_pca32_repro", ("M", "T")),
        "meta+tight+wide_pca32": train_arm("meta+tight+wide_pca32", ("M", "T", "W")),
        "wide_only_pca32": train_arm("wide_only_pca32", ("W",)),
    }
    best = arms_res["meta+tight+wide_pca32"]["agg"]
    m202 = json.load(open(args.m202, encoding="utf-8"))
    res = {
        "meta": {"manifest": args.manifest, "rows": len(rows), "recallable": len(recallable),
                 "folds": args.folds, "epochs": args.epochs, "hidden": args.hidden,
                 "lr": args.lr, "wd": args.wd, "pca": args.pca, "pad_wide": args.pad_wide,
                 "seed": args.seed, "tight_cache": args.tight_cache, "wide_cache": args.wide_cache,
                 "wide_extract_s": round(wide_s, 1)},
        "m202_reference": {k: v["agg"] for k, v in m202["arms"].items()},
        "arms": arms_res,
        "pass_ge_75_or_top3_ge_90": bool(best["top1"] >= 0.75 or best["top3"] >= 0.90),
        "partial": bool(0.662 < best["top1"] < 0.75 and best["top3"] < 0.90),
        "fail_no_gain": bool(best["top1"] <= 0.662 and best["top3"] <= 0.838),
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[out] {args.out}", flush=True)
    print(f"[summary] m202_tight={m202['arms']['meta+visual_pca32']['agg']['top1']:.3f} "
          f"wide={arms_res['meta+wide_pca32']['agg']['top1']:.3f} "
          f"trio={best['top1']:.3f}/top3={best['top3']:.3f} "
          f"pass={res['pass_ge_75_or_top3_ge_90']} fail={res['fail_no_gain']}", flush=True)


if __name__ == "__main__":
    main()
