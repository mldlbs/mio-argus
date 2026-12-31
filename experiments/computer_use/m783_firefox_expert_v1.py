"""M783: Firefox recipe v1 offline training + offline evaluation (8th app staged pilot stage 2).

Prereg: results/paper/M781_PREREG.md section 3 + results/paper/M783_PREREG_AMENDMENT.md
- Single canonical data source: M782 result results/computer_use/m782_firefox_capture.json
  (verdict must be 782-capture-ok; 40 screens only; attempt1/2 partial screens ignored).
- Independent V_ff=12 vocab from results/computer_use/m782_firefox_vocab.json:
  7 menu labels File/Edit/View/History/Bookmarks/Tools/Help + 5 visible chrome controls
  Open a new tab/Search and manage tabs/Reload/Sidebars/Extensions.
- Deterministic stratified split (amendment): Alt screens sorted by seq -> even indices 12 eval /
  odd indices 11 train; non-alt sorted by seq -> first eval 1 / rest 16 train; total eval 13
  (12 Alt + 1 non-alt), train 27 (11 Alt + 16 non-alt); disjoint paths asserted.
- Cleaned GT: menu labels on Alt screens with exact menu rects (eval 84 instances, train 77 rows);
  chrome controls unique-rect rows on all screens (eval 65, train 135).
- Model GuiGroundV5(12) = 188,588 params <= 1e8; recipe v1 reuse NPP recipe v2:
  70 epochs, batch32, Adam lr1e-3, seed0, pos20, max1400, rare-label oversample >=15/label/epoch,
  mild aug, BCEWithLogits, edge replicate padding <=64px.
- 0 collection, 0 live, desktop untouched; old checkpoints/vocab80/M758 route untouched.

Usage:
  python -u experiments/computer_use/m783_firefox_expert_v1.py --dry-check
  python -u experiments/computer_use/m783_firefox_expert_v1.py --audit-note "crop_fit PASS, label_health PASS (...)"
Checkpoint: artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m783_firefox_v1.pt
Output: results/computer_use/m783_firefox_crop_v1.json
"""
import argparse
import datetime
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m754_sumatra_print_ood_offline_diagnosis as M754  # noqa: E402

OUT = ROOT / "results/computer_use/m783_firefox_crop_v1.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m783_firefox_v1.pt"
M782_DATA = ROOT / "results/computer_use/m782_firefox_capture.json"
M782_VOCAB = ROOT / "results/computer_use/m782_firefox_vocab.json"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
EPOCHS = 70
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
MIN_PER_LABEL_PER_EP = 15
MAX_PAD = 64
EXPECTED_PARAMS = 188588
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

SPLIT_EXPECT = {
    "train_screens": 27, "train_rows": 212, "eval_screens": 13, "eval_pairs": 149,
    "menu_pairs": 84, "chrome_pairs": 65,
    "train_menu_per_label": 11, "train_chrome_per_label": 27,
    "eval_menu_per_label": 12, "eval_chrome_per_label": 13,
    "epoch_crops": 240, "oversample_extra": 28,
    "alt_train": 11, "alt_eval": 12, "nonalt_train": 16, "nonalt_eval": 1,
}


def norm_label(t):
    return M687.norm_label(t)


def load_m782():
    assert M782_DATA.exists(), M782_DATA
    d = json.loads(M782_DATA.read_text(encoding="utf-8"))
    assert d.get("verdict") == "782-capture-ok", d.get("verdict")
    assert len(d.get("screens", [])) == 40, len(d.get("screens", []))
    v = json.loads(M782_VOCAB.read_text(encoding="utf-8"))
    assert v.get("vocab_size") == 12 and v.get("vocab") == V_TASK, (v.get("vocab_size"), v.get("vocab"))
    return d


def extract_clean_rows(sc):
    """Cleaned GT rows: menu labels only on Alt screens exact rect; chrome controls unique rect."""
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


def build_split():
    d = load_m782()
    screens = d["screens"]
    # verify canonical screenshot path prefix and existence
    for sc in screens:
        p = ROOT / sc["screenshot"]
        assert p.exists(), p
        assert sc["screenshot"].startswith("artifacts/computer_use/m5v/noncanvas_ground/m782_firefox_screens/"), sc["screenshot"]
        im = Image.open(p)
        assert im.size == (W0, H0), (p, im.size)

    alt = sorted([s for s in screens if s.get("alt_visible")], key=lambda r: r["seq"])
    other = sorted([s for s in screens if not s.get("alt_visible")], key=lambda r: r["seq"])
    assert len(alt) == 23 and len(other) == 17, (len(alt), len(other))
    alt_eval = [alt[i] for i in range(0, len(alt), 2)]   # 0,2,...,22 -> 12
    alt_train = [alt[i] for i in range(1, len(alt), 2)]  # 1,3,...,21 -> 11
    nonalt_eval = other[:1]
    nonalt_train = other[1:]
    eval_screens = alt_eval + nonalt_eval
    train_screens = alt_train + nonalt_train
    assert len(eval_screens) == 13 and len(train_screens) == 27, (len(train_screens), len(eval_screens))
    assert len(alt_train) == 11 and len(alt_eval) == 12, (len(alt_train), len(alt_eval))
    assert len(nonalt_train) == 16 and len(nonalt_eval) == 1, (len(nonalt_train), len(nonalt_eval))

    def rec_of(sc, part):
        rows = extract_clean_rows(sc)
        return {
            "source": "m782", "seq": sc["seq"], "state": sc["state"], "set": part,
            "alt_visible": bool(sc.get("alt_visible")),
            "path": sc["screenshot"], "sha256": sc.get("sha256"), "rows": rows,
        }

    train_recs = [rec_of(sc, "train") for sc in train_screens]
    eval_recs = []
    for sc in eval_screens:
        rec = rec_of(sc, "eval")
        eval_recs.append({
            "id": f"m782_s{rec['seq']:02d}_{rec['state']}", "source": rec["source"],
            "seq": rec["seq"], "state": rec["state"], "alt_visible": rec["alt_visible"],
            "path": rec["path"], "sha256": rec["sha256"], "rows": rec["rows"],
        })
    train_rows = []
    for si, rec in enumerate(train_recs):
        for row in rec["rows"]:
            train_rows.append({
                "screen": si, "source": rec["source"], "seq": rec["seq"], "state": rec["state"],
                "label": row["label"], "rect": row["rect"], "family": row["family"],
                "word_idx": V_MAP[row["label"]],
            })
    eval_pairs = []
    for rec in eval_recs:
        for row in rec["rows"]:
            eval_pairs.append({
                "id": rec["id"], "source": rec["source"], "seq": rec["seq"], "state": rec["state"],
                "label": row["label"], "family": row["family"], "path": rec["path"],
                "rects": [row["rect"]], "word_idx": V_MAP[row["label"]],
            })

    exp = SPLIT_EXPECT
    assert len(train_recs) == exp["train_screens"], len(train_recs)
    assert len(train_rows) == exp["train_rows"], len(train_rows)
    assert len(eval_recs) == exp["eval_screens"], len(eval_recs)
    assert len(eval_pairs) == exp["eval_pairs"], len(eval_pairs)
    train_counts = Counter(r["label"] for r in train_rows)
    eval_counts = Counter(p["label"] for p in eval_pairs)
    for lab in MENU_LABELS:
        assert train_counts[lab] == exp["train_menu_per_label"], (lab, train_counts[lab])
        assert eval_counts[lab] == exp["eval_menu_per_label"], (lab, eval_counts[lab])
    for lab in CONTROL_LABELS:
        assert train_counts[lab] == exp["train_chrome_per_label"], (lab, train_counts[lab])
        assert eval_counts[lab] == exp["eval_chrome_per_label"], (lab, eval_counts[lab])
    menu_pairs = [p for p in eval_pairs if p["family"] == "menu"]
    chrome_pairs = [p for p in eval_pairs if p["family"] == "chrome"]
    assert len(menu_pairs) == exp["menu_pairs"], len(menu_pairs)
    assert len(chrome_pairs) == exp["chrome_pairs"], len(chrome_pairs)

    train_paths = {str((ROOT / rec["path"]).resolve()) for rec in train_recs}
    eval_paths = {str((ROOT / rec["path"]).resolve()) for rec in eval_recs}
    assert not (train_paths & eval_paths), ("eval path leaked into train", sorted(train_paths & eval_paths)[:3])
    train_shas = {rec["sha256"] for rec in train_recs if rec.get("sha256")}
    eval_shas = {rec["sha256"] for rec in eval_recs if rec.get("sha256")}
    assert not (train_shas & eval_shas), ("eval sha leaked into train", sorted(train_shas & eval_shas)[:3])

    stats = {
        "split": "m782_stratified_amendment",
        "train_screens": len(train_recs), "train_rows": len(train_rows),
        "train_alt_screens": sum(1 for r in train_recs if r["alt_visible"]),
        "train_nonalt_screens": sum(1 for r in train_recs if not r["alt_visible"]),
        "train_sources": {"m782": len(train_recs)},
        "train_by_state": dict(Counter(r["state"] for r in train_recs)),
        "train_label_counts": {lab: train_counts[lab] for lab in V_TASK},
        "train_unique_labels": len(set(r["label"] for r in train_rows)),
        "eval_screens": len(eval_recs),
        "eval_alt_screens": sum(1 for r in eval_recs if r["alt_visible"]),
        "eval_nonalt_screens": sum(1 for r in eval_recs if not r["alt_visible"]),
        "eval_sources": {"m782": len(eval_recs)},
        "eval_by_state": dict(Counter(r["state"] for r in eval_recs)),
        "eval_pairs": len(eval_pairs), "menu_pairs": len(menu_pairs), "chrome_pairs": len(chrome_pairs),
        "eval_label_counts": {lab: eval_counts[lab] for lab in V_TASK},
        "no_path_overlap": True, "no_sha_overlap": True,
        "eval_screen_ids": [r["id"] for r in eval_recs],
        "train_screen_seqs": [r["seq"] for r in train_recs],
        "eval_screen_seqs": [r["seq"] for r in eval_recs],
    }
    return {
        "split": "m782_stratified_amendment", "train_screens": train_recs, "train_rows": train_rows,
        "eval_recs": eval_recs, "eval_pairs": eval_pairs, "stats": stats,
    }


def build_epoch_indices(train_rows, rng):
    by_label = defaultdict(list)
    for i, r in enumerate(train_rows):
        by_label[r["label"]].append(i)
    idxs = list(range(len(train_rows)))
    extra = 0
    for lab in sorted(by_label):
        cur = len(by_label[lab])
        need = MIN_PER_LABEL_PER_EP - cur
        if need > 0:
            picks = rng.choice(by_label[lab], size=need, replace=True).tolist()
            idxs.extend(int(x) for x in picks)
            extra += need
    if len(idxs) > MAX_TRAIN_ANN_PER_EP:
        idxs = idxs[:MAX_TRAIN_ANN_PER_EP]
    rng.shuffle(idxs)
    return idxs, extra


def sample_crop_fixed_pad(rng, rect, rw=CW, rh=CH, max_pad=MAX_PAD):
    x, y, w, h = rect
    if w > rw - 4 or h > rh - 4 or w < 2 or h < 2:
        return None
    lo_x = max((x + w) - (rw - 2), -max_pad)
    hi_x = min(x - 2, W0 - rw + max_pad)
    lo_y = max((y + h) - (rh - 2), -max_pad)
    hi_y = min(y - 2, H0 - rh + max_pad)
    if lo_x > hi_x or lo_y > hi_y:
        return None
    x0 = int(rng.randint(lo_x, hi_x + 1))
    y0 = int(rng.randint(lo_y, hi_y + 1))
    bx, by, bw, bh = x - x0, y - y0, w, h
    if bx < 0 or by < 0 or bx + bw > rw or by + bh > rh:
        return None
    return x0, y0, [float(bx), float(by), float(bw), float(bh)]


def sample_crop_aug_pad(rng, rect, max_pad=MAX_PAD):
    u = float(rng.uniform(0.9, 1.1))
    rw = max(64, int(round(CW * u)))
    rh = max(36, int(round(CH * u)))
    r = sample_crop_fixed_pad(rng, rect, rw, rh, max_pad=max_pad)
    if r is None:
        return None
    x0, y0, box = r
    sx, sy = CW / float(rw), CH / float(rh)
    box2 = [box[0] * sx, box[1] * sy, box[2] * sx, box[3] * sy]
    return x0, y0, rw, rh, box2


def is_edge_crop(x0, y0, rw, rh):
    return bool(x0 < 0 or y0 < 0 or x0 + rw > W0 or y0 + rh > H0)


def crop_padded(bank_img, x0, y0, rw, rh):
    sx0, sy0 = max(0, x0), max(0, y0)
    sx1, sy1 = min(W0, x0 + rw), min(H0, y0 + rh)
    im = bank_img[:, sy0:sy1, sx0:sx1]
    pl, pr = max(0, -x0), max(0, x0 + rw - W0)
    pt, pb = max(0, -y0), max(0, y0 + rh - H0)
    if pl or pr or pt or pb:
        im = F.pad(im.unsqueeze(0).float(), (pl, pr, pt, pb), mode="replicate")
        im = im.squeeze(0).clamp(0, 255).round().to(torch.uint8)
    return im


def simulate_crops(train_rows, seed=SEED):
    rng = np.random.RandomState(seed)
    idxs, extra = build_epoch_indices(train_rows, rng)
    crop_rng = np.random.RandomState(seed + 1)
    edge = 0
    skipped = 0
    boxes_ok = True
    for j in idxs:
        r = sample_crop_aug_pad(crop_rng, train_rows[int(j)]["rect"])
        if r is None:
            skipped += 1
            continue
        x0, y0, rw, rh, box = r
        if is_edge_crop(x0, y0, rw, rh):
            edge += 1
        if not (box[0] >= 0 and box[1] >= 0 and box[0] + box[2] <= CW and box[1] + box[3] <= CH):
            boxes_ok = False
    cnt = Counter(train_rows[int(j)]["label"] for j in idxs)
    return {
        "epoch_crops": len(idxs), "oversample_extra": extra,
        "label_counts": {lab: cnt[lab] for lab in V_TASK},
        "min_label_count": min(cnt.values()),
        "all_labels_ge_15": all(cnt[lab] >= MIN_PER_LABEL_PER_EP for lab in V_TASK),
        "edge_pad_count": edge, "skipped": skipped, "boxes_ok": boxes_ok,
    }


def edge_padding_test():
    d = load_m782()
    sc = next(s for s in d["screens"] if s["state"] == "cat_00_alt" or s.get("alt_visible"))
    im = Image.open(ROOT / sc["screenshot"]).convert("RGB")
    assert im.size == (W0, H0)
    bank_img = torch.from_numpy(np.asarray(im).copy()).permute(2, 0, 1).contiguous()
    rng = np.random.RandomState(SEED)
    tested = edge_tested = 0
    for _ in range(30):
        r = sample_crop_aug_pad(rng, MENU_RECTS["File"])
        assert r is not None
        x0, y0, rw, rh, box = r
        tested += 1
        if is_edge_crop(x0, y0, rw, rh):
            edge_tested += 1
        c = crop_padded(bank_img, x0, y0, rw, rh)
        assert c.shape == (3, rh, rw) and c.dtype == torch.uint8, (c.shape, c.dtype)
        if c.shape[-2:] != (CH, CW):
            c = F.interpolate(c.unsqueeze(0).float(), size=(CH, CW), mode="bilinear",
                              align_corners=False).squeeze(0).clamp(0, 255).to(torch.uint8)
        assert c.shape == (3, CH, CW)
        assert box[0] >= 0 and box[1] >= 0 and box[0] + box[2] <= CW and box[1] + box[3] <= CH
    return {
        "file_rect": MENU_RECTS["File"], "file_rect_tests": tested,
        "file_rect_edge_pad_tests": edge_tested,
        "padded_crop_shape_ok": True, "box_in_crop_ok": True, "max_pad": MAX_PAD,
    }


def budget_info():
    s = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    b = s.get("budget", {})
    return {
        "state_version": s.get("version"), "today": time.strftime("%Y-%m-%d"),
        "weekday": datetime.date.today().weekday() < 5,
        "budget_date": b.get("date"), "train_runs_today": b.get("train_runs_today"),
        "train_minutes_today": b.get("train_minutes_today"),
        "collect_sessions_today": b.get("collect_sessions_today"),
        "live_sessions_today": b.get("live_sessions_today"),
    }


def check_budget_guard(expected_minutes=6.0):
    bi = budget_info()
    today = bi["today"]
    runs = int(bi["train_runs_today"] or 0)
    minutes = float(bi["train_minutes_today"] or 0)
    if bi["budget_date"] == today:
        if bi["weekday"]:
            if minutes + expected_minutes > 600:
                raise SystemExit(f"[budget] REFUSE weekday training: minutes {minutes}+{expected_minutes} > 600")
        else:
            if runs >= 3:
                raise SystemExit(f"[budget] REFUSE non-weekday training: train_runs_today={runs} >= 3")
    return bi


def dry_check():
    t0 = time.time()
    model = M687.GuiGroundV5(len(V_TASK))
    n_params = sum(p.numel() for p in model.parameters())
    assert len(V_TASK) == 12 and n_params == EXPECTED_PARAMS, (len(V_TASK), n_params)
    built = build_split()
    sim = simulate_crops(built["train_rows"], SEED)
    exp = SPLIT_EXPECT
    assert sim["epoch_crops"] == exp["epoch_crops"], sim["epoch_crops"]
    assert sim["oversample_extra"] == exp["oversample_extra"], sim["oversample_extra"]
    assert sim["all_labels_ge_15"] and sim["skipped"] == 0 and sim["boxes_ok"], sim
    edge_test = edge_padding_test()
    tail = json.loads(M782_DATA.read_text(encoding="utf-8")).get("verdict")
    out = {
        "mode": "dry-check", "training_performed": False, "checkpoint_written": False,
        "output_json_written": False, "collection_performed": False, "live_performed": False,
        "desktop_untouched": True, "m782_verdict": tail,
        "vocab": V_TASK, "vocab_size": len(V_TASK),
        "arch": "GuiGroundV5", "params": n_params, "expected_params": EXPECTED_PARAMS,
        "params_le_1e8": bool(n_params <= 10 ** 8),
        "split": built["stats"], "epoch_oversample": sim,
        "edge_padding_test": edge_test, "budget": budget_info(),
        "seconds": round(time.time() - t0, 2),
        "note": "M783 dry-check only (0 train/0 collect/0 live); no checkpoint/JSON written",
    }
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)


def compact(mm):
    return {
        "masked_top1": mm["masked_top1"], "gt_best": mm["gt_best"],
        "gt_rank_masked": mm["gt_rank_masked"],
        "gt_margin_to_masked_top1": mm["gt_margin_to_masked_top1"],
        "topk_hit_gt": mm["topk_hit_gt"],
    }


def evaluate(model, built, dev):
    model.eval()
    eval_pairs = built["eval_pairs"]
    pairs_by_screen = defaultdict(list)
    for p in eval_pairs:
        pairs_by_screen[p["id"]].append(p)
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
        heat = M754._heat_of_one(model, img_t, p["word_idx"], dev, bs=64)
        mm = M754._metrics(heat, client_mask, gt_mask)
        row = {
            "id": p["id"], "source": p["source"], "seq": p["seq"], "state": p["state"],
            "label": p["label"], "family": p["family"], "rects": p["rects"],
            "metrics": compact(mm),
        }
        per_pair.append(row)
        if (pi + 1) % 30 == 0 or pi == 0:
            print(f"[eval] {pi+1}/{len(eval_pairs)} {p['id']} {p['label']} "
                  f"pred={mm['masked_top1']['xy']} in_gt={mm['masked_top1']['in_gt']}", flush=True)
    eval_sec = round(time.time() - t_ev, 1)

    def confusion_for(row):
        pred_xy = row["metrics"]["masked_top1"]["xy"]
        others = []
        for op in pairs_by_screen[row["id"]]:
            if op["label"] == row["label"]:
                continue
            for rx, ry, rw, rh in op["rects"]:
                if rx <= pred_xy[0] <= rx + rw and ry <= pred_xy[1] <= ry + rh:
                    if op["label"] not in others:
                        others.append(op["label"])
        return others if others else ["background_or_non_task_gt"]

    def agg(rows):
        n = len(rows)
        hits = sum(1 for r in rows if r["metrics"]["masked_top1"]["in_gt"])
        by_label = {}
        for lab in sorted({r["label"] for r in rows}):
            sub = [r for r in rows if r["label"] == lab]
            h = sum(1 for r in sub if r["metrics"]["masked_top1"]["in_gt"])
            ranks = [r["metrics"]["gt_rank_masked"] for r in sub]
            margins = [r["metrics"]["gt_margin_to_masked_top1"] for r in sub]
            by_label[lab] = {
                "n": len(sub), "hits": h, "hit_rate": round(h / max(1, len(sub)), 4),
                "gt_rank_median": float(np.median(ranks)) if ranks else None,
                "gt_margin_median": round(float(np.median(margins)), 4) if margins else None,
            }
        failures = []
        conf_counts = Counter()
        for r in rows:
            if r["metrics"]["masked_top1"]["in_gt"]:
                continue
            other = confusion_for(r)
            conf_counts["|".join(other)] += 1
            failures.append({
                "id": r["id"], "source": r["source"], "seq": r["seq"], "state": r["state"],
                "label": r["label"], "pred_xy": r["metrics"]["masked_top1"]["xy"],
                "rects": r["rects"], "rank": r["metrics"]["gt_rank_masked"],
                "margin": r["metrics"]["gt_margin_to_masked_top1"],
                "pred_in_other_gt": other,
            })
        return {
            "n": n, "hits": hits, "hit_rate": round(hits / max(1, n), 4),
            "by_label": by_label, "failures": failures,
            "confusion_counts": dict(conf_counts.most_common()),
        }

    menu_agg = agg([r for r in per_pair if r["family"] == "menu"])
    chrome_agg = agg([r for r in per_pair if r["family"] == "chrome"])
    return per_pair, menu_agg, chrome_agg, eval_sec


def run_training(audit_note=""):
    t_all = time.time()
    if not audit_note or "crop_fit PASS" not in audit_note or "label_health PASS" not in audit_note:
        raise SystemExit("[audit] REFUSE training: --audit-note must record night audit exit0 crop_fit PASS, label_health PASS")
    bi_before = check_budget_guard(expected_minutes=6.0)
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    built = build_split()
    stats = built["stats"]
    print(f"[split] {built['split']} train_screens={stats['train_screens']} train_rows={stats['train_rows']} "
          f"eval_screens={stats['eval_screens']} eval_pairs={stats['eval_pairs']} "
          f"menu={stats['menu_pairs']} chrome={stats['chrome_pairs']}", flush=True)
    assert len(V_TASK) == 12
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M687.GuiGroundV5(len(V_TASK)).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    assert n_params == EXPECTED_PARAMS, n_params
    print(f"[model] GuiGroundV5(V={len(V_TASK)}) params={n_params} dev={dev}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=LR)

    train_screens = built["train_screens"]
    train_rows = built["train_rows"]
    bank = torch.empty((len(train_screens), 3, H0, W0), dtype=torch.uint8)
    for si, rec in enumerate(train_screens):
        im = Image.open(ROOT / rec["path"]).convert("RGB")
        assert im.size == (W0, H0), (rec["path"], im.size)
        bank[si] = torch.from_numpy(np.asarray(im).copy()).permute(2, 0, 1)

    gen = torch.Generator(device=dev)
    gen.manual_seed(SEED)
    train_rng = np.random.RandomState(SEED)
    hist = []
    edge_pad_count = 0
    total_crops = 0
    skipped_crops = 0
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        idxs, extra_n = build_epoch_indices(train_rows, train_rng)
        crops = []
        ep_edge = 0
        for j in idxs:
            smp = train_rows[int(j)]
            r = sample_crop_aug_pad(train_rng, smp["rect"])
            if r is None:
                skipped_crops += 1
                continue
            x0, y0, rw, rh, box = r
            if is_edge_crop(x0, y0, rw, rh):
                ep_edge += 1
            crops.append({
                "screen": smp["screen"], "word_idx": smp["word_idx"],
                "x0": x0, "y0": y0, "rw": rw, "rh": rh, "box": box,
            })
        train_rng.shuffle(crops)
        edge_pad_count += ep_edge
        total_crops += len(crops)
        tot, nb = 0.0, 0
        for i in range(0, len(crops), BATCH):
            chunk = crops[i:i + BATCH]
            xs = []
            for c in chunk:
                im = crop_padded(bank[c["screen"]], c["x0"], c["y0"], c["rw"], c["rh"])
                if im.shape[-2:] != (CH, CW):
                    im = F.interpolate(im.unsqueeze(0).float(), size=(CH, CW), mode="bilinear",
                                       align_corners=False).squeeze(0).clamp(0, 255).to(torch.uint8)
                xs.append(im)
            xb = M687.norm(torch.stack(xs)).to(dev)
            xb = M687.aug_batch(xb, gen)
            bb = torch.tensor([c["box"] for c in chunk], dtype=torch.float32, device=dev)
            wb = torch.tensor([c["word_idx"] for c in chunk], dtype=torch.long, device=dev)
            tgt = M687.boxes_to_target(bb)
            logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), wb]
            loss = F.binary_cross_entropy_with_logits(sel, tgt, pos_weight=torch.tensor([POS_W], device=dev))
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(chunk)
            nb += len(chunk)
        avg = round(tot / max(1, nb), 5)
        hist.append({"epoch": ep + 1, "bce": avg, "crops": len(crops), "edge_pads": ep_edge})
        if ep == 0 or (ep + 1) % 5 == 0 or ep == EPOCHS - 1:
            print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} crops={len(crops)} extra={extra_n} "
                  f"edge={ep_edge} elapsed={round(time.time()-t_train,1)}s", flush=True)
    train_sec = round(time.time() - t_train, 1)
    print(f"[train] done {train_sec}s edge_pad_count={edge_pad_count} total_crops={total_crops} "
          f"skipped={skipped_crops}", flush=True)

    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "state_dict": model.state_dict(), "arch": "GuiGroundV5", "n_params": n_params,
        "vocab": V_TASK, "vocab_map": V_MAP, "crop": [CW, CH], "cell": CELL,
        "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m783_firefox_crop_v1",
        "split": built["split"], "train_sources": stats["train_sources"],
        "eval_sources": stats["eval_sources"], "mask_rect": FF_MASK_RECT,
        "min_per_label_per_epoch": MIN_PER_LABEL_PER_EP, "max_pad": MAX_PAD,
        "edge_pad_count": edge_pad_count,
    }, CKPT)

    per_pair, menu_agg, chrome_agg, eval_sec = evaluate(model, built, dev)
    training_ok = bool(train_sec <= 5400 and n_params == EXPECTED_PARAMS)
    menu_ok = bool(menu_agg["n"] == 84 and menu_agg["hits"] >= 68 and menu_agg["hit_rate"] >= 0.80)
    verdict = "783-ok" if (training_ok and menu_ok) else "partial"
    print(f"[menu] {menu_agg['hits']}/{menu_agg['n']}={menu_agg['hit_rate']} by_label={menu_agg['by_label']}", flush=True)
    print(f"[chrome] {chrome_agg['hits']}/{chrome_agg['n']}={chrome_agg['hit_rate']} by_label={chrome_agg['by_label']}", flush=True)
    print(f"[verdict] {verdict} train={train_sec}s params={n_params} menu_ok={menu_ok}", flush=True)

    res = {
        "status": "ok", "verdict": verdict,
        "meta": {
            "note": (
                "M783 Firefox recipe v1 offline training + offline eval (8th app staged pilot stage 2; "
                "0 collection, 0 live, desktop untouched): M782 782-capture-ok canonical 40 masked screens only; "
                "independent V_ff=12 vocab (7 menu labels + 5 visible chrome controls); deterministic stratified "
                "split per M783_PREREG_AMENDMENT: Alt even 12 eval/odd 11 train + non-alt first eval 1/rest 16 "
                "train = eval 13/train 27 disjoint; menu 7 labels eval 84 instances (12x7), train 77 rows (11 each); "
                "chrome eval 65 (13 each), train 135 (27 each); GuiGroundV5(12)=188,588 params; recipe v1 reuse NPP "
                "recipe v2 70 epochs batch32 Adam lr1e-3 seed0 pos20 max1400 rare oversample>=15/label/epoch mild aug "
                "BCEWithLogits edge pad<=64; Firefox mask [0,0,2560,1400]; menu overall top1 criterion >=80% >=68/84; "
                "chrome diagnostic only; degraded scope no about:addons."
            ),
            "seconds": round(time.time() - t_all, 1),
            "train_seconds": train_sec, "eval_seconds": eval_sec,
            "state_version_before": bi_before.get("state_version"), "budget_before": bi_before,
            "audit_fast_gate": audit_note,
            "no_collection": True, "no_live": True, "desktop_untouched": True,
            "training_runs": 1, "collection_sessions": 0,
            "params": n_params, "vocab_size": len(V_TASK), "vocab": V_TASK,
            "vocab_source": "results/computer_use/m782_firefox_vocab.json V_ff=12 (independent; old vocab80 untouched)",
            "epochs": EPOCHS, "batch": BATCH, "lr": LR, "seed": SEED, "pos_weight": POS_W,
            "max_train_ann_per_epoch": MAX_TRAIN_ANN_PER_EP,
            "min_per_label_per_epoch": MIN_PER_LABEL_PER_EP, "max_pad": MAX_PAD,
            "edge_pad_count": edge_pad_count,
            "edge_pad_fraction": round(edge_pad_count / max(1, total_crops), 4),
            "total_crops": total_crops, "skipped_crops": skipped_crops,
            "split": built["split"], "split_amendment": "results/paper/M783_PREREG_AMENDMENT.md",
            "n_train_screens": stats["train_screens"], "n_train_rows": stats["train_rows"],
            "train_alt_screens": stats["train_alt_screens"],
            "train_nonalt_screens": stats["train_nonalt_screens"],
            "train_sources": stats["train_sources"], "train_by_state": stats["train_by_state"],
            "train_label_counts": stats["train_label_counts"],
            "n_train_unique_labels": stats["train_unique_labels"],
            "eval_screens": stats["eval_screens"], "eval_alt_screens": stats["eval_alt_screens"],
            "eval_nonalt_screens": stats["eval_nonalt_screens"],
            "eval_sources": stats["eval_sources"], "eval_by_state": stats["eval_by_state"],
            "eval_screen_seqs": stats["eval_screen_seqs"], "train_screen_seqs": stats["train_screen_seqs"],
            "eval_mask_rect": FF_MASK_RECT, "cell": CELL, "crop": [CW, CH],
            "menu_labels": MENU_LABELS, "control_labels": CONTROL_LABELS,
            "cleaned_gt": {"menu_rects": MENU_RECTS,
                           "control_selection": "unique-rect per screen across all screens (visible chrome controls)"},
            "eval_pairs": {"total": stats["eval_pairs"], "menu": stats["menu_pairs"], "chrome": stats["chrome_pairs"]},
            "eval_label_counts": stats["eval_label_counts"],
            "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/"),
            "loss_history": hist,
            "eval_protocol": (
                "M749/M736/M754 exact full-screen sliding raw_max stride128x96 cell4px 512x288; Firefox mask "
                "[0,0,2560,1400] (own window rect); menu labels only on Alt screens exact rects; chrome controls "
                "unique-rect rows; failures pred_in_other_gt confusion"
            ),
        },
        "results": {"menu": menu_agg, "chrome": chrome_agg},
        "per_pair": per_pair,
        "decision": {
            "criteria": {
                "training_le_5400s": bool(train_sec <= 5400),
                "params_eq_188588_le_1e8": bool(n_params == EXPECTED_PARAMS),
                "menu_overall_top1_ge_0.80_68_of_84": menu_ok,
                "train_eval_disjoint": True,
                "no_collection_no_live_desktop_untouched": True,
            },
            "training_ok": training_ok,
            "next_if_ok": (
                "M784 prereg Firefox guarded live (per M781_PREREG section 4): own temp profile per trial; "
                "Part1 pure screenshot-only 3-step reversible Alt menu sequence File->View->Tools; Part2 reversible "
                "preferences search tracking via screenshot-only predicted Edit + UIA set_edit_text + readback + "
                "clear/Esc + visual restore pd_restore<0.05; >=2/3 combined trials; cleanup/guard0/nonown0/errors[]"
            ),
            "next_if_partial": (
                "record 783-partial; no M784 live; fallback per §5 (no blind repeat; e.g. NPP 5-step separate prereg "
                "or recipe amendment); old results/boundaries unchanged"
            ),
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[m783] wrote {OUT} elapsed={res['meta']['seconds']}s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-check", action="store_true")
    ap.add_argument("--audit-note", default="")
    args = ap.parse_args()
    if args.dry_check:
        dry_check()
        return
    run_training(audit_note=args.audit_note)


if __name__ == "__main__":
    main()
