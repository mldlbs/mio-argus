"""M201: real-GUI candidate ranking pilot on QGIS UIA/QAction affordances.

Prereg: results/paper/M201_PREREG.md
Data:   artifacts/computer_use_inloop/cand_manifest.json (74 rows, 1 QGIS recording; rect_full is xyxy)
Protocol: dedupe/label_index from candidate_bench.py; 5-fold fixed hash CV; only recallable rows
          (target center inside some candidate rect) are evaluated. Compare listwise MLP ranker
          against the lexical2 baseline on the same folds.
"""
import argparse
import difflib
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
import candidate_bench as cb  # noqa: E402


def char3(s):
    s = " " + (s or "").lower().strip() + " "
    return {s[i:i + 3] for i in range(max(0, len(s) - 2))}


def phrase_of_instruction(ins):
    ins = ins or ""
    if "'" in ins:
        parts = ins.split("'")
        if len(parts) >= 3:
            return parts[1].lower().strip()
    return ins.lower().replace("click the", "").replace("button", "").strip()


CLASS_WORDS = ("button", "menuitem", "menu", "qaction", "lineedit", "edit", "combobox",
               "tree", "toolbar", "tab", "checkbox", "radio", "spin", "label", "widget", "item")


def feats(a, row, instr, phrase, itoks, instr_idf_total, idf, role, W, H):
    text = (a.get("text") or "")
    tl = text.lower().strip()
    path = (a.get("path") or "").lower()
    ctoks = set(cb.toks(text))
    ptoks = set(cb.toks(path))
    f = []
    # text match
    has_ph = bool(phrase)
    f += [float(has_ph and tl == phrase), float(has_ph and bool(phrase) and tl.startswith(phrase)),
          float(has_ph and bool(phrase) and tl.endswith(phrase)),
          float(has_ph and phrase in tl), float(has_ph and bool(tl) and tl in phrase)]
    ov = itoks & ctoks
    f += [sum(idf.get(t, 0.0) for t in ov) / (instr_idf_total + 1e-6),
          sum(idf.get(t, 0.0) for t in ov),
          len(ov) / max(len(itoks), 1), len(ov) / max(len(ctoks), 1),
          len(ov) / max(len(itoks | ctoks), 1)]
    c3 = char3(tl)
    p3 = char3(phrase)
    f += [len(c3 & p3) / max(len(c3 | p3), 1), difflib.SequenceMatcher(None, tl, phrase).ratio()]
    f += [len(tl), len(tl.split()), len(ctoks), len(ptoks),
          len(itoks & ptoks) / max(len(itoks), 1)]
    # role/class
    f += [float(cb.role_match(a, role)), float(cb.role_match(a, role) and bool(ov))]
    kind = (a.get("kind") or "").lower()
    f += [float(kind == "action"), float(kind == "widget"), float(kind == "uia")]
    ctext = ((a.get("cls") or "") + " " + kind + " " + (a.get("control_type") or "")).lower()
    for w in CLASS_WORDS:
        f.append(float(w in ctext))
    f += [float(bool(a.get("enabled", True))), float(bool(a.get("shortcut"))),
          float(bool(a.get("objectName"))), float(bool(path))]
    # normalized geometry (candidate rect is xywh screen coords)
    r = a.get("rect") or [0, 0, 0, 0]
    x, y, w, h = (float(v) for v in r[:4])
    area = max(w * h, 1.0)
    f += [x / W, y / H, w / W, h / H, area / (W * H), math.log1p(area) / math.log1p(W * H),
          math.log(max(w, 1.0) / max(h, 1.0)),
          min(x, y, W - x - w, H - y - h) / max(min(W, H), 1.0),
          float(x < 0.05 * W), float(y < 0.05 * H),
          float(x + w > 0.95 * W), float(y + h > 0.95 * H)]
    return f


class Ranker(nn.Module):
    def __init__(self, dim, hidden=64):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(dim, hidden), nn.ReLU(), nn.Dropout(0.1),
                                 nn.Linear(hidden, hidden), nn.ReLU(), nn.Linear(hidden, 1))

    def forward(self, x):
        return self.net(x).squeeze(-1)


def hash_fold(row_id, k=5):
    h = hashlib.sha256(row_id.encode("utf-8")).hexdigest()
    return int(h[:8], 16) % k


def rank_metrics(scores, label):
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    if label not in order:
        return {"top1": 0, "top3": 0, "rr": 0.0, "rank": None}
    rank = order.index(label) + 1
    return {"top1": int(rank == 1), "top3": int(rank <= 3), "rr": 1.0 / rank, "rank": rank}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=str(ROOT / "artifacts/computer_use_inloop/cand_manifest.json"))
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--epochs", type=int, default=80)
    ap.add_argument("--hidden", type=int, default=64)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--wd", type=float, default=1e-4)
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--out", default=str(ROOT / "results/computer_use/m201_candidate_ranker.json"))
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    rng = np.random.RandomState(args.seed)
    man = json.load(open(args.manifest, encoding="utf-8"))
    idf = cb.idf_map(man, "affordances")
    rows = []
    for r in man["rows"]:
        cands = cb.dedupe(r.get("affordances") or [], r.get("screen"))
        lab = cb.label_index(r, cands) if cands else None
        instr = r.get("instruction") or ""
        phrase = phrase_of_instruction(instr)
        itoks = set(cb.toks(instr))
        role = cb.role_of(instr)
        W, H = (r.get("screen") or [2560, 1440])[:2]
        instr_idf_total = sum(idf.get(t, 0.0) for t in itoks)
        X_list = [feats(a, r, instr, phrase, itoks, instr_idf_total, idf, role, W, H) for a in cands]
        rows.append({"id": r["id"], "instruction": instr, "cands": cands, "label": lab,
                     "X": np.asarray(X_list, dtype=np.float32), "fold": hash_fold(r["id"], args.folds)})
    recallable = [r for r in rows if r["label"] is not None and r["X"].size > 0]
    print(f"[data] rows={len(rows)} recallable={len(recallable)}/{len(rows)} dim={recallable[0]['X'].shape[1]}", flush=True)

    for split_name, subset in (("all_rows", rows), ("recallable", recallable)):
        pass  # fold metrics computed on recallable; all_rows reported by count only

    fold_ids = sorted({r["fold"] for r in rows})
    base_all = []
    model_all = []
    fold_report = []
    for k in range(args.folds):
        train = [r for r in recallable if r["fold"] != k]
        test = [r for r in recallable if r["fold"] == k]
        if not test:
            continue
        # baseline lexical2 on test
        for r in test:
            scores = cb.rank_lexical2(r["instruction"], r["cands"], idf)
            m = rank_metrics(scores, r["label"])
            m.update({"id": r["id"], "fold": k, "n_cands": len(r["cands"])})
            base_all.append(m)
        # standardize on train candidates
        if train:
            cat = np.concatenate([r["X"] for r in train], axis=0)
            mu = cat.mean(axis=0)
            sd = cat.std(axis=0) + 1e-6
        else:
            mu = np.zeros(recallable[0]["X"].shape[1], dtype=np.float32)
            sd = np.ones_like(mu)
        model = Ranker(recallable[0]["X"].shape[1], args.hidden)
        opt = torch.optim.Adam(model.parameters(), lr=args.lr, weight_decay=args.wd)
        # fixed initialization/order; train rows only
        model.train()
        for ep in range(args.epochs):
            opt.zero_grad()
            losses = []
            for r in train:
                X = torch.tensor((r["X"] - mu) / sd, dtype=torch.float32)
                logits = model(X)
                loss = nn.functional.cross_entropy(logits.unsqueeze(0), torch.tensor([r["label"]]))
                losses.append(loss)
            loss = torch.stack(losses).mean()
            loss.backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            for r in test:
                X = torch.tensor((r["X"] - mu) / sd, dtype=torch.float32)
                scores = model(X).numpy().tolist()
                m = rank_metrics(scores, r["label"])
                m.update({"id": r["id"], "fold": k, "n_cands": len(r["cands"])})
                model_all.append(m)
        ft = [m for m in model_all if m["fold"] == k]
        fb = [m for m in base_all if m["fold"] == k]
        fold_report.append({"fold": k, "n_test": len(test), "n_train": len(train),
                            "lexical_top1": round(sum(m["top1"] for m in fb) / max(len(fb), 1), 3),
                            "model_top1": round(sum(m["top1"] for m in ft) / max(len(ft), 1), 3),
                            "model_top3": round(sum(m["top3"] for m in ft) / max(len(ft), 1), 3),
                            "model_mrr": round(sum(m["rr"] for m in ft) / max(len(ft), 1), 3)})

    def agg(ms):
        n = len(ms)
        return {"n": n, "top1": sum(m["top1"] for m in ms) / max(n, 1),
                "top3": sum(m["top3"] for m in ms) / max(n, 1),
                "mrr": sum(m["rr"] for m in ms) / max(n, 1)}

    base_agg = agg(base_all)
    model_agg = agg(model_all)
    passed = model_agg["top1"] >= 0.30
    result = {
        "meta": {"manifest": args.manifest, "rows": len(rows), "recallable": len(recallable),
                 "dim": int(recallable[0]["X"].shape[1]), "folds": args.folds, "epochs": args.epochs,
                 "hidden": args.hidden, "lr": args.lr, "wd": args.wd, "seed": args.seed,
                 "recall_b1": round(len(recallable) / max(len(rows), 1), 4)},
        "baseline_lexical2": base_agg, "model_listwise_mlp": model_agg,
        "folds": fold_report, "pass_top1_ge_30": bool(passed),
        "per_row_model": model_all, "per_row_base": base_all,
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[base] n={base_agg['n']} top1={base_agg['top1']:.3f} top3={base_agg['top3']:.3f} mrr={base_agg['mrr']:.3f}", flush=True)
    print(f"[model] n={model_agg['n']} top1={model_agg['top1']:.3f} top3={model_agg['top3']:.3f} mrr={model_agg['mrr']:.3f} PASS={passed}", flush=True)
    print(f"[out] {args.out}", flush=True)


if __name__ == "__main__":
    main()
