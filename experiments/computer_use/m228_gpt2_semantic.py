"""M228: frozen GPT2 semantic-encoder route on live 191-candidate snapshot.

Prereg: results/paper/M228_PREREG.md (blocking-instrument; 0 training, 0 collection, no clicks).
Evaluates GPT2 last-layer mean-pool cosine top-1 on:
  - M225 dev hard10
  - fresh hard10 (primary)
  - M220 exact10
plus secondary GPT2 wte-mean cosine and hybrid with lexical2 (fixed 0.5/0.5 z-score).
"""
import json
import math
import re
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from transformers import AutoTokenizer, GPT2Model  # noqa: E402

import candidate_bench as cb  # noqa: E402
import m220_paraphrase_policy as M20  # noqa: E402

OUT = ROOT / "results/computer_use/m228_gpt2_semantic_encoder.json"
GPT2_SNAP = sorted((ROOT / "artifacts/hf_cache/models--gpt2/snapshots").glob("*"))[0]

TASKS = [
    ("Data Source Manager",
     "Open the window for adding data connections",
     "Open the dialog for connecting external data providers"),
    ("Layout Manager…",
     "Manage saved map compositions",
     "Show a list of print compositions I saved earlier"),
    ("Style Manager…",
     "Edit how layers are drawn",
     "Open the symbol library editor"),
    ("New Print Layout…",
     "Create a blank page for making a map poster",
     "Start designing a new printable map sheet"),
    ("New Spatial Bookmark…",
     "Save this place on the map for later",
     "Store this map position for quick return"),
    ("New GeoPackage Layer…",
     "Add a layer from a single-file SQLite database",
     "Load a spatial dataset stored in a SQLite file"),
    ("New Shapefile Layer…",
     "Add a layer from an ESRI vector file",
     "Load a classic ESRI vector file"),
    ("New Spatialite Layer…",
     "Add a layer from a compact embedded spatial database",
     "Load a spatial dataset from a small embedded database"),
    ("New Temporary Scratch Layer…",
     "Add a throwaway drawing surface",
     "Create an in-memory layer for quick sketching"),
    ("New Mesh Layer…",
     "Add a 3D grid dataset",
     "Load an unstructured 3D surface dataset"),
]
# fix SpatiaLite label exact
TASKS[7] = ("New SpatiaLite Layer…", TASKS[7][1], TASKS[7][2])


def embed_texts(model, tok, texts, device, batch=32, mode="last"):
    outs = []
    for i in range(0, len(texts), batch):
        enc = tok(texts[i:i + batch], return_tensors="pt", padding=True,
                  truncation=True, max_length=64).to(device)
        with torch.no_grad():
            with torch.no_grad():
                if mode == "last":
                    out = model(**enc).last_hidden_state
                else:
                    out = model.wte(enc["input_ids"])
            mask = enc["attention_mask"].unsqueeze(-1).float()
            emb = (out * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1.0)
            emb = torch.nn.functional.normalize(emb, dim=-1)
        outs.append(emb.float().cpu().numpy())
    return np.concatenate(outs, axis=0)


def zscore(x):
    x = np.asarray(x, dtype=np.float32)
    return (x - x.mean()) / (x.std() + 1e-6)


def main():
    t0 = time.time()
    cands = M20.live_pool()
    cand_texts = [(M20.clean_text(a.get("text") or "")) for a in cands]
    cand_clean = [t.lower() for t in cand_texts]
    print(f"[pool] live candidates={len(cands)} unique_texts={len(set(cand_clean))}", flush=True)

    # lexical2 baseline on same snapshot
    fake = {"rows": [{"affordances": cands, "screen": [2560, 1440]}]}
    idf_live = cb.idf_map(fake, "affordances")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(str(GPT2_SNAP), local_files_only=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = GPT2Model.from_pretrained(str(GPT2_SNAP), local_files_only=True).to(device).eval()
    print(f"[gpt2] loaded {GPT2_SNAP.name} device={device} params={sum(p.numel() for p in model.parameters())}",
          flush=True)

    cand_last = embed_texts(model, tok, cand_texts, device, mode="last")
    cand_wte = embed_texts(model, tok, cand_texts, device, mode="wte")
    print(f"[emb] candidates last={cand_last.shape} wte={cand_wte.shape}", flush=True)

    arms = [
        ("dev_m225", [(lab, m225) for lab, m225, _ in TASKS]),
        ("fresh_hard", [(lab, fresh) for lab, _, fresh in TASKS]),
        ("exact", [(lab, f"Click the '{lab}' button") for lab, _, _ in TASKS]),
    ]
    trials = []
    for arm, items in arms:
        instrs = [ins for _, ins in items]
        ins_last = embed_texts(model, tok, instrs, device, mode="last")
        ins_wte = embed_texts(model, tok, instrs, device, mode="wte")
        for j, (label, instr) in enumerate(items):
            target = M20.clean_text(label).lower()
            cos = (cand_last @ ins_last[j]).astype(np.float32)
            cos_w = (cand_wte @ ins_wte[j]).astype(np.float32)
            lex = np.asarray(cb.rank_lexical2(instr, cands, idf_live), dtype=np.float32)
            hyb = 0.5 * zscore(cos) + 0.5 * zscore(lex)
            def pick(scores):
                k = int(np.argmax(scores))
                return k, cand_texts[k], (cand_clean[k] == target)
            bi, bt, bc = pick(cos)
            wi, wt, wc = pick(cos_w)
            li, lt, lc = pick(lex)
            hi, ht, hc = pick(hyb)
            row = {"arm": arm, "target": label, "instruction": instr,
                   "gpt2_last": {"idx": bi, "text": bt, "correct": bool(bc), "score": round(float(cos[bi]), 4)},
                   "gpt2_wte": {"idx": wi, "text": wt, "correct": bool(wc), "score": round(float(cos_w[wi]), 4)},
                   "lexical2": {"idx": li, "text": lt, "correct": bool(lc)},
                   "hybrid_0.5": {"idx": hi, "text": ht, "correct": bool(hc)}}
            trials.append(row)
            print(f"[{arm}:{label}] gpt2={bt!r}({bc}) wte={wt!r}({wc}) lex={lt!r}({lc}) hyb={ht!r}({hc})",
                  flush=True)

    def agg(arm, key):
        rs = [t for t in trials if t["arm"] == arm]
        n = len(rs)
        return {"n": n, "correct": sum(1 for t in rs if t[key]["correct"]),
                "top1": round(sum(1 for t in rs if t[key]["correct"]) / max(n, 1), 4)}

    summary = {}
    for arm, _ in arms:
        summary[arm] = {k: agg(arm, k) for k in ["gpt2_last", "gpt2_wte", "lexical2", "hybrid_0.5"]}
    fresh_c = summary["fresh_hard"]["gpt2_last"]["correct"]
    verdict = "strong" if fresh_c >= 7 else ("partial" if fresh_c >= 5 else "fail")
    res = {
        "status": "ok",
        "meta": {
            "live_candidates": len(cands), "unique_texts": len(set(cand_clean)),
            "gpt2_snapshot": str(GPT2_SNAP), "params": int(sum(p.numel() for p in model.parameters())),
            "device": device, "embedding": "last hidden layer mean-pool over attention mask, L2 normalized",
            "hybrid": "0.5*zscore(gpt2_last_cos) + 0.5*zscore(lexical2) per row",
            "seconds": round(time.time() - t0, 2),
            "note": "blocking-instrument for text-encoder route; 0 training/0 collection/0 clicks; fixed protocol; "
                    "fresh hard10 is primary",
        },
        "summary": summary,
        "verdict_fresh_gpt2": verdict,
        "fresh_partial_ge_5": bool(fresh_c >= 5),
        "fresh_strong_ge_7": bool(fresh_c >= 7),
        "fresh_fail_lt_5": bool(fresh_c < 5),
        "candidate_texts": cand_texts,
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[verdict]", verdict, f"fresh_gpt2={fresh_c}/10", f"seconds={res['meta']['seconds']}", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
