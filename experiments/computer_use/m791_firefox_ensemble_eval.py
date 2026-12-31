"""M791: Firefox dual frozen model equal-weight heatmap ensemble fixed-eval offline evaluation.

Prereg: results/paper/M790_PREREG.md section 2 (verdict 791-ok).
- Two frozen checkpoints only (no training/fine-tune; 0 collection/0 live/desktop-free):
    v1: artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m783_firefox_v1.pt
    v2: artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m786_firefox_v2.pt
  each GuiGroundV5(12) = 188,588 params; total 377,176 params <= 1e8; same V_ff=12 vocab.
- Fixed eval = M782 canonical eval 13 screens seqs [2,6,10,13,17,21,25,29,33,36,38,40,1]
  (12 Alt + 1 non-alt) / 149 pairs = menu 7x12=84 + chrome 13x5=65 (same as M783/M786).
- Per pair: heat_v1 = M754._heat_of_one(model_v1, img_t, wi, dev, bs=64); heat_v2 likewise;
  FIXED ensemble formula heat_ens = 0.5 * (heat_v1 + heat_v2) (float32 equal average;
  no weight tuning / no per-label selection / no oracle).
- M754._metrics on same client_mask/gt_mask; report single-model baselines (expected v1 49/84,
  v2 56/84) and ensemble results; criterion 791-ok: ensemble menu 7 labels overall top1
  >= 80.0% (>= 68/84); chrome 5 labels diagnostic only; 0 train/0 collect/0 live.

Usage:
  python -u experiments/computer_use/m791_firefox_ensemble_eval.py --dry-run
  python -u experiments/computer_use/m791_firefox_ensemble_eval.py
Output: results/computer_use/m791_firefox_ensemble_eval.json
"""
import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m754_sumatra_print_ood_offline_diagnosis as M754  # noqa: E402

OUT = ROOT / "results/computer_use/m791_firefox_ensemble_eval.json"
CKPT1 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m783_firefox_v1.pt"
CKPT2 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m786_firefox_v2.pt"
M782_DATA = ROOT / "results/computer_use/m782_firefox_capture.json"
M782_VOCAB = ROOT / "results/computer_use/m782_firefox_vocab.json"
M790_PREREG = ROOT / "results/paper/M790_PREREG.md"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
W0, H0 = 2560, 1440
CELL = 4
EXPECTED_PARAMS_EACH = 188588
EXPECTED_PARAMS_TOTAL = 377176
MENU_LABELS = ["File", "Edit", "View", "History", "Bookmarks", "Tools", "Help"]
CONTROL_LABELS = ["Open a new tab", "Search and manage tabs", "Reload", "Sidebars", "Extensions"]
V_TASK = MENU_LABELS + CONTROL_LABELS
V_MAP = {w: i for i, w in enumerate(V_TASK)}
MENU_RECTS = {
    "File": [0, 0, 32, 20],
    "Edit": [32, 0, 34, 20],
    "View": [66, 0, 39, 20],
    "History": [105, 0, 54, 20],
    "Bookmarks": [159, 0, 76, 20],
    "Tools": [235, 0, 41, 20],
    "Help": [276, 0, 39, 20],
}
FF_MASK_RECT = [0, 0, 2560, 1400]
EVAL_SEQS = [2, 6, 10, 13, 17, 21, 25, 29, 33, 36, 38, 40, 1]


def load_state():
    try:
        s = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return s.get("version"), s.get("budget", {})
    except Exception:
        return None, {}


def norm_label(t):
    return M687.norm_label(t)


def extract_clean_rows(sc):
    anns = []
    for a in sc.get("annotations", []):
        rect = a.get("rect")
        if not rect or len(rect) != 4:
            continue
        anns.append((norm_label(a.get("text", "")), [int(x) for x in rect]))
    rows = []
    if sc.get("alt_visible"):
        for lab in MENU_LABELS:
            exp = MENU_RECTS[lab]
            if any(l == lab and r == exp for l, r in anns):
                rows.append({"label": lab, "rect": list(exp), "family": "menu"})
    for lab in CONTROL_LABELS:
        cand = sorted({tuple(r) for l, r in anns if l == lab})
        if len(cand) == 1:
            rows.append({"label": lab, "rect": list(cand[0]), "family": "chrome"})
    for row in rows:
        assert row["label"] in V_MAP, row
    return rows


def load_eval_pairs():
    assert M782_DATA.exists(), M782_DATA
    d = json.loads(M782_DATA.read_text(encoding="utf-8"))
    assert d.get("verdict") == "782-capture-ok", d.get("verdict")
    screens = d["screens"]
    assert len(screens) == 40, len(screens)
    v = json.loads(M782_VOCAB.read_text(encoding="utf-8"))
    assert v.get("vocab_size") == 12 and v.get("vocab") == V_TASK, (v.get("vocab_size"), v.get("vocab"))
    by_seq = {int(sc["seq"]): sc for sc in screens}
    assert len(by_seq) == 40
    for seq in EVAL_SEQS:
        assert seq in by_seq, seq
    eval_recs = []
    eval_pairs = []
    for seq in EVAL_SEQS:
        sc = by_seq[seq]
        p = ROOT / sc["screenshot"]
        assert p.exists(), p
        assert sc["screenshot"].startswith("artifacts/computer_use/m5v/noncanvas_ground/m782_firefox_screens/"), sc["screenshot"]
        im = Image.open(p)
        assert im.size == (W0, H0), (p, im.size)
        rows = extract_clean_rows(sc)
        sid = f"m782_s{seq:02d}_{sc['state']}"
        rec = {
            "id": sid, "source": "m782", "seq": seq, "state": sc["state"],
            "alt_visible": bool(sc.get("alt_visible")), "path": sc["screenshot"],
            "sha256": sc.get("sha256"), "rows": rows,
        }
        eval_recs.append(rec)
        for row in rows:
            eval_pairs.append({
                "id": sid, "source": "m782", "seq": seq, "state": sc["state"],
                "label": row["label"], "family": row["family"], "path": sc["screenshot"],
                "rects": [row["rect"]], "word_idx": V_MAP[row["label"]],
            })
    assert len(eval_recs) == 13, len(eval_recs)
    assert sum(1 for r in eval_recs if r["alt_visible"]) == 12
    assert sum(1 for r in eval_recs if not r["alt_visible"]) == 1
    assert len(eval_pairs) == 149, len(eval_pairs)
    menu_pairs = [p for p in eval_pairs if p["family"] == "menu"]
    chrome_pairs = [p for p in eval_pairs if p["family"] == "chrome"]
    assert len(menu_pairs) == 84, len(menu_pairs)
    assert len(chrome_pairs) == 65, len(chrome_pairs)
    mcnt = Counter(p["label"] for p in menu_pairs)
    ccnt = Counter(p["label"] for p in chrome_pairs)
    for lab in MENU_LABELS:
        assert mcnt[lab] == 12, (lab, mcnt[lab])
    for lab in CONTROL_LABELS:
        assert ccnt[lab] == 13, (lab, ccnt[lab])
    return eval_recs, eval_pairs


def load_models():
    assert CKPT1.exists() and CKPT2.exists(), (CKPT1.exists(), CKPT2.exists())
    ck1 = torch.load(CKPT1, map_location="cpu", weights_only=False)
    ck2 = torch.load(CKPT2, map_location="cpu", weights_only=False)
    out = []
    for tag, ck, path in (("v1", ck1, CKPT1), ("v2", ck2, CKPT2)):
        assert ck.get("arch") == "GuiGroundV5", (tag, ck.get("arch"))
        assert ck.get("vocab") == V_TASK, (tag, ck.get("vocab"))
        assert ck.get("n_params") == EXPECTED_PARAMS_EACH, (tag, ck.get("n_params"))
        assert ck.get("mask_rect") == FF_MASK_RECT, (tag, ck.get("mask_rect"))
        assert ck.get("crop") == [512, 288] and ck.get("cell") == 4, (tag, ck.get("crop"), ck.get("cell"))
        model = M687.GuiGroundV5(len(V_TASK))
        n = sum(p.numel() for p in model.parameters())
        assert n == EXPECTED_PARAMS_EACH, (tag, n)
        model.load_state_dict(ck["state_dict"], strict=True)
        out.append({
            "tag": tag, "model": model, "ckpt": ck, "path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "bytes": path.stat().st_size, "n_params": n,
        })
    total = sum(x["n_params"] for x in out)
    assert total == EXPECTED_PARAMS_TOTAL and total <= 10 ** 8, total
    return out, total


def dry_run():
    t0 = time.time()
    assert M790_PREREG.exists(), "M790_PREREG missing"
    eval_recs, eval_pairs = load_eval_pairs()
    models, total = load_models()
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "m790_prereg_exists": True,
        "checkpoints": [{"tag": m["tag"], "path": m["path"], "bytes": m["bytes"],
                         "n_params": m["n_params"], "arch": m["ckpt"].get("arch"),
                         "split": m["ckpt"].get("split")} for m in models],
        "total_params": total, "total_params_le_1e8": bool(total <= 10 ** 8),
        "vocab": V_TASK, "vocab_size": len(V_TASK),
        "eval_screens": len(eval_recs), "eval_pairs": len(eval_pairs),
        "menu_pairs": 84, "chrome_pairs": 65,
        "eval_seqs": EVAL_SEQS,
        "ensemble_formula": "heat_ens = 0.5 * (heat_v1 + heat_v2)  # float32 equal average, no tuning/oracle",
        "mask_rect": FF_MASK_RECT, "cell": CELL,
        "budget": {"state_version": load_state()[0], "budget": load_state()[1]},
        "seconds": round(time.time() - t0, 2),
        "note": "M791 dry-run only: two frozen checkpoints/vocab/params/eval set/formula validated; no desktop/live/output",
    }
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)


def compact(mm):
    return {
        "masked_top1": mm["masked_top1"], "gt_best": mm["gt_best"],
        "gt_rank_masked": mm["gt_rank_masked"],
        "gt_margin_to_masked_top1": mm["gt_margin_to_masked_top1"],
        "topk_hit_gt": mm["topk_hit_gt"],
    }


def agg(rows, metrics_key="ens"):
    n = len(rows)
    hits = sum(1 for r in rows if r[metrics_key]["masked_top1"]["in_gt"])
    by_label = {}
    for lab in sorted({r["label"] for r in rows}):
        sub = [r for r in rows if r["label"] == lab]
        h = sum(1 for r in sub if r[metrics_key]["masked_top1"]["in_gt"])
        ranks = [r[metrics_key]["gt_rank_masked"] for r in sub]
        margins = [r[metrics_key]["gt_margin_to_masked_top1"] for r in sub]
        by_label[lab] = {
            "n": len(sub), "hits": h, "hit_rate": round(h / max(1, len(sub)), 4),
            "gt_rank_median": float(np.median(ranks)) if ranks else None,
            "gt_margin_median": round(float(np.median(margins)), 4) if margins else None,
        }
    failures = []
    conf_counts = Counter()
    for r in rows:
        if r[metrics_key]["masked_top1"]["in_gt"]:
            continue
        pred_xy = r[metrics_key]["masked_top1"]["xy"]
        others = []
        for op in rows:
            if op["id"] != r["id"] or op["label"] == r["label"]:
                continue
            for rx, ry, rw, rh in op["rects"]:
                if rx <= pred_xy[0] <= rx + rw and ry <= pred_xy[1] <= ry + rh:
                    if op["label"] not in others:
                        others.append(op["label"])
        other = others if others else ["background_or_non_task_gt"]
        conf_counts["|".join(other)] += 1
        failures.append({
            "id": r["id"], "seq": r["seq"], "state": r["state"], "label": r["label"],
            "pred_xy": pred_xy, "rects": r["rects"],
            "rank": r[metrics_key]["gt_rank_masked"],
            "margin": r[metrics_key]["gt_margin_to_masked_top1"],
            "pred_in_other_gt": other,
        })
    return {
        "n": n, "hits": hits, "hit_rate": round(hits / max(1, n), 4),
        "by_label": by_label, "failures": failures,
        "confusion_counts": dict(conf_counts.most_common()),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.dry_run:
        dry_run()
        return

    t_all = time.time()
    assert M790_PREREG.exists(), "M790_PREREG missing"
    state_v, budget = load_state()
    eval_recs, eval_pairs = load_eval_pairs()
    models, total_params = load_models()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    for m in models:
        m["model"].to(dev).eval()
    print(f"[model] ensemble v1+v2 params={total_params} dev={dev} eval_pairs={len(eval_pairs)}", flush=True)

    x0, y0, x1, y1 = FF_MASK_RECT
    gxs, gys = M754.GXS, M754.GYS
    client_mask = ((gxs[None, :] >= x0) & (gxs[None, :] <= x1) &
                   (gys[:, None] >= y0) & (gys[:, None] <= y1))
    img_cache = {}
    per_pair = []
    t_ev = time.time()
    for pi, p in enumerate(eval_pairs):
        rec_path = p["path"]
        if rec_path not in img_cache:
            img = Image.open(ROOT / rec_path).convert("RGB")
            assert img.size == (W0, H0), (rec_path, img.size)
            img_cache[rec_path] = torch.from_numpy(np.asarray(img).copy()).permute(2, 0, 1).contiguous()
        img_t = img_cache[rec_path]
        gt_mask = np.zeros((M754.GH, M754.GW), dtype=bool)
        for rx, ry, rw, rh in p["rects"]:
            gt_mask |= ((gxs[None, :] >= rx) & (gxs[None, :] <= rx + rw) &
                        (gys[:, None] >= ry) & (gys[:, None] <= ry + rh))
        heats = {}
        for m in models:
            heats[m["tag"]] = M754._heat_of_one(m["model"], img_t, p["word_idx"], dev, bs=64)
        heat_ens = ((heats["v1"] + heats["v2"]) * np.float32(0.5)).astype(np.float32)
        m1 = M754._metrics(heats["v1"], client_mask, gt_mask)
        m2 = M754._metrics(heats["v2"], client_mask, gt_mask)
        me = M754._metrics(heat_ens, client_mask, gt_mask)
        row = {
            "id": p["id"], "source": p["source"], "seq": p["seq"], "state": p["state"],
            "label": p["label"], "family": p["family"], "rects": p["rects"],
            "v1": compact(m1), "v2": compact(m2), "ens": compact(me),
        }
        per_pair.append(row)
        if (pi + 1) % 30 == 0 or pi == 0:
            print(f"[eval] {pi+1}/{len(eval_pairs)} {p['id']} {p['label']} "
                  f"v1={m1['masked_top1']['xy']}({m1['masked_top1']['in_gt']}) "
                  f"v2={m2['masked_top1']['xy']}({m2['masked_top1']['in_gt']}) "
                  f"ens={me['masked_top1']['xy']}({me['masked_top1']['in_gt']})", flush=True)
    eval_sec = round(time.time() - t_ev, 1)

    menu_rows = [r for r in per_pair if r["family"] == "menu"]
    chrome_rows = [r for r in per_pair if r["family"] == "chrome"]
    res_models = {}
    for key, tag in (("v1", "v1"), ("v2", "v2"), ("ens", "ens")):
        res_models[key] = {
            "menu": agg(menu_rows, key),
            "chrome": agg(chrome_rows, key),
        }
    menu_ens = res_models["ens"]["menu"]
    chrome_ens = res_models["ens"]["chrome"]
    menu_ok = bool(menu_ens["n"] == 84 and menu_ens["hits"] >= 68 and menu_ens["hit_rate"] >= 0.80)
    criteria = {
        "gate_m790_prereg_exists": True,
        "checkpoints_valid_each_188588_total_377176_le_1e8": bool(total_params == EXPECTED_PARAMS_TOTAL and total_params <= 10 ** 8),
        "vocab_vff12_same": True,
        "fixed_eval_same_m782_eval13_menu84_chrome65": True,
        "ensemble_formula_fixed_equal_average": True,
        "training_zero": True, "collection_zero": True, "live_zero": True, "desktop_untouched": True,
        "ensemble_menu_overall_top1_ge_0.80_68_of_84": menu_ok,
    }
    verdict = "791-ok" if all(criteria.values()) else "partial"
    print(f"[v1] menu {res_models['v1']['menu']['hits']}/{res_models['v1']['menu']['n']} "
          f"{res_models['v1']['menu']['hit_rate']} chrome {res_models['v1']['chrome']['hits']}/{res_models['v1']['chrome']['n']}", flush=True)
    print(f"[v2] menu {res_models['v2']['menu']['hits']}/{res_models['v2']['menu']['n']} "
          f"{res_models['v2']['menu']['hit_rate']} chrome {res_models['v2']['chrome']['hits']}/{res_models['v2']['chrome']['n']}", flush=True)
    print(f"[ens] menu {menu_ens['hits']}/{menu_ens['n']} {menu_ens['hit_rate']} by_label={menu_ens['by_label']} "
          f"chrome {chrome_ens['hits']}/{chrome_ens['n']} {chrome_ens['hit_rate']}", flush=True)
    print(f"[verdict] {verdict} menu_ok={menu_ok} total_params={total_params} elapsed={round(time.time()-t_all,1)}s", flush=True)

    out = {
        "status": "ok", "verdict": verdict,
        "meta": {
            "note": (
                "M791 Firefox dual frozen model equal-weight heatmap ensemble fixed-eval offline evaluation "
                "(0 training/0 collection/0 live/desktop untouched): v1 policy_gui_ground_m783_firefox_v1.pt + "
                "v2 policy_gui_ground_m786_firefox_v2.pt each GuiGroundV5(12)=188,588 params total 377,176<=10^8; "
                "same V_ff=12 vocab/mask [0,0,2560,1400]; fixed eval M782 eval13 seqs "
                "[2,6,10,13,17,21,25,29,33,36,38,40,1] (12 Alt+1 non-alt)/149 pairs menu84/chrome65 same as M783/"
                "M786; fixed formula heat_ens=0.5*(heat_v1+heat_v2) float32 equal average no tuning/no per-label "
                "selection/no oracle; M749/M736/M754 sliding raw_max 512x288 stride128x96 cell4px; M754._metrics "
                "same client_mask/gt_mask; criterion menu 7 labels >=80% >=68/84; chrome diagnostic only; degraded "
                "scope no about:addons."
            ),
            "seconds": round(time.time() - t_all, 1), "eval_seconds": eval_sec,
            "state_version_before": state_v, "budget_before": budget,
            "training_performed": False, "collection_performed": False, "live_performed": False,
            "desktop_untouched": True,
            "checkpoints": [{"tag": m["tag"], "path": m["path"], "bytes": m["bytes"],
                             "n_params": m["n_params"], "arch": m["ckpt"].get("arch"),
                             "split": m["ckpt"].get("split")} for m in models],
            "total_params": total_params, "expected_params_each": EXPECTED_PARAMS_EACH,
            "vocab": V_TASK, "vocab_size": len(V_TASK),
            "eval_seqs": EVAL_SEQS, "eval_screens": len(eval_recs), "eval_pairs": len(eval_pairs),
            "menu_pairs": 84, "chrome_pairs": 65,
            "ensemble_formula": "heat_ens = 0.5 * (heat_v1 + heat_v2)",
            "mask_rect": FF_MASK_RECT, "cell": CELL,
            "criteria": criteria,
            "summary": {
                "v1_menu_hits": res_models["v1"]["menu"]["hits"],
                "v2_menu_hits": res_models["v2"]["menu"]["hits"],
                "ens_menu_hits": menu_ens["hits"], "menu_n": 84,
                "ens_menu_hit_rate": menu_ens["hit_rate"],
                "ens_chrome_hits": chrome_ens["hits"], "chrome_n": 65,
                "v1_menu_rate": res_models["v1"]["menu"]["hit_rate"],
                "v2_menu_rate": res_models["v2"]["menu"]["hit_rate"],
            },
            "next": ("M792 conditional ensemble guarded live per M790_PREREG section 3 if 791-ok; else 791-partial close "
                     "current Firefox route no blind training fallback NPP combined-chain new prereg"),
        },
        "results": res_models,
        "per_pair": per_pair,
        "decision": {
            "criteria": criteria, "menu_ok": menu_ok,
            "next_if_ok": "M792 conditional ensemble guarded live (own Firefox temp profile per trial; Part1 File->View->Tools 3-step pure screenshot-only equal-weight two-model heatmap ensemble 377,176 params<=10^8; cleanup/guard0/nonown0/errors[])",
            "next_if_partial": "791-partial no M792 live; per §5 close current Firefox route (v1/v2/ensemble all <80%, no blind training); fallback candidate (c) NPP combined-chain extension separate prereg or other new prereg",
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[out] {OUT} elapsed={out['meta']['seconds']}s", flush=True)


if __name__ == "__main__":
    main()
