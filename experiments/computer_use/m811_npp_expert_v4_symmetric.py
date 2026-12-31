"""M811: Notepad++ recipe v4 symmetric targeted offline training + fresh M764 offline eval.

Prereg: results/paper/M810_PREREG.md
- V_task=12 curated task labels; GuiGroundV5(12) = 188,588 params <= 1e8.
- Same data/GT as M765/M807: train M761 40 + M696 NPP 4 = 44 screens / 288
  rows; eval-only fresh M764 40 screens / 264 pairs (240 key menu + 24
  replace dialog: Tools 40, Replace All 4, Find Next 4, Close 4, Replace 4,
  Find what:/Replace with: 4 each).
- Fixed symmetric targeted changes vs M807 (fix View 36/40 Close dominance and
  Replace 0/4 ReplaceAll confusion while keeping Tools/FindNext/Close/ReplaceAll):
  all 6 replace-dialog labels + Tools oversampled >=40 rows/label/epoch
  (other 5 key menus >=15; fresh epoch 498 crops, extra 210); per-sample
  pos_weight 25 for Find Next/Close/Replace else 20; epochs 100 batch32 Adam
  lr1e-3 seed0 mild aug/edge pad<=64 BCE same; max_train_ann_per_ep 2000;
  single fresh eval after 100 epochs, no eval selection. New checkpoint path
  policy_gui_ground_m811_npp_v4.pt; NEVER overwrite M765 v2/M807 v3.
- 0 collection, 0 live, desktop untouched; old vocab80/old checkpoints/
  M758/M805/M807/M809 results untouched.

Usage:
  python -u experiments/computer_use/m811_npp_expert_v4_symmetric.py --dry-check
      # verify split/params/oversample/edge padding only; NO training, NO outputs
  python -u experiments/computer_use/m811_npp_expert_v4_symmetric.py --split auto \
      --audit-note "M811 prereg symmetric config"
Checkpoint: artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m811_npp_v4.pt
Output: results/computer_use/m811_npp_crop_v4.json
"""
import argparse
import hashlib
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

OUT = ROOT / "results/computer_use/m811_npp_crop_v4.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m811_npp_v4.pt"
M761_DATA = ROOT / "results/computer_use/m761_npp_dataset.json"
M764_DATA = ROOT / "results/computer_use/m764_npp_dataset.json"
M696_DATA = ROOT / "results/computer_use/m696_real_dataset.json"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
EPOCHS = 100
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 2000
MIN_PER_LABEL_PER_EP = 15
RARE_MIN_PER_LABEL_PER_EP = 40
RARE_OVERSAMPLE_LABELS = ["Tools", "Replace All", "Find Next", "Replace", "Close", "Find what:", "Replace with:"]
RARE_POS_LABELS = ["Find Next", "Close", "Replace"]
RARE_POS_W = 25.0
M810_PREREG = ROOT / "results/paper/M810_PREREG.md"
MAX_PAD = 64
EXPECTED_PARAMS = 188588
KEY_MENU_LABELS = ["File", "Edit", "Search", "View", "Settings", "Tools"]
REPLACE_LABELS = ["Replace All", "Find Next", "Replace", "Close", "Find what:", "Replace with:"]
V_TASK = KEY_MENU_LABELS + REPLACE_LABELS
V_MAP = {w: i for i, w in enumerate(V_TASK)}
KEY_RECTS = {
    "File": [0, 23, 33, 19],
    "Edit": [33, 23, 36, 19],
    "Search": [69, 23, 53, 19],
    "View": [122, 23, 41, 19],
    "Settings": [302, 23, 60, 19],
    "Tools": [362, 23, 46, 19],
}
REPLACE_PRIMARY_RECTS = {
    "Replace All": [1419, 660, 137, 23],
    "Find Next": [1419, 602, 137, 23],
    "Replace": [1419, 631, 137, 23],
    "Close": [1419, 729, 137, 23],
}
REPLACE_FIELD_UNION_RECTS = {
    "Find what:": [1086, 602, 226, 21],
    "Replace with:": [1086, 631, 255, 21],
}
NPP_MASK_RECT = [2, 0, 2558, 1390]

SPLIT_EXPECT = {
    "fresh": {
        "train_screens": 44, "train_rows": 288, "eval_screens": 40, "eval_pairs": 264,
        "key_pairs": 240, "rep_pairs": 24, "ra_pairs": 4,
        "train_key_per_label": 43, "train_replace_per_label": 5,
        "eval_key_per_label": 40, "eval_replace_per_label": 4,
        "epoch_crops": 348, "oversample_extra": 60,
        "train_sources": {"m761": 40, "m696": 4},
        "eval_sources": {"m764": 40},
    },
    "fallback": {
        "train_screens": 30, "train_rows": 198, "eval_screens": 14, "eval_pairs": 90,
        "key_pairs": 78, "rep_pairs": 12, "ra_pairs": 2,
        "train_key_per_label": 30, "train_replace_per_label": 3,
        "eval_key_per_label": 13, "eval_replace_per_label": 2,
        "epoch_crops": 270, "oversample_extra": 72,
        "train_sources": {"m761": 30},
        "eval_sources": {"m761": 10, "m696": 4},
    },
}


def norm_label(t):
    return M687.norm_label(t)


def extract_clean_rows(sc):
    """Cleaned GT rows shared by train and eval (same rules, exact rect asserts)."""
    anns = []
    for a in sc.get("annotations", []):
        rect = a.get("rect")
        if not rect or len(rect) != 4:
            continue
        anns.append((norm_label(a.get("text", "")), [int(v) for v in rect]))
    rows = []
    for lab in KEY_MENU_LABELS:
        exp = KEY_RECTS[lab]
        if any(l == lab and r == exp for l, r in anns):
            rows.append({"label": lab, "rect": list(exp), "family": "key_menu"})
    if sc.get("state") == "replace_dialog":
        for lab in REPLACE_LABELS:
            cand = [r for l, r in anns if l == lab]
            if lab in REPLACE_FIELD_UNION_RECTS:
                if not cand:
                    continue
                x0 = min(r[0] for r in cand)
                y0 = min(r[1] for r in cand)
                x1 = max(r[0] + r[2] for r in cand)
                y1 = max(r[1] + r[3] for r in cand)
                rect = [x0, y0, x1 - x0, y1 - y0]
                assert rect == REPLACE_FIELD_UNION_RECTS[lab], (lab, rect, cand)
            else:
                exp = REPLACE_PRIMARY_RECTS[lab]
                assert exp in cand, (lab, exp, cand)
                rect = list(exp)
            rows.append({"label": lab, "rect": rect, "family": "replace_dialog"})
    for row in rows:
        assert row["label"] in V_MAP, row
    return rows


def load_screens(dataset_path, app=None, doc_filter=None, source=""):
    d = json.loads(dataset_path.read_text(encoding="utf-8"))
    screens = []
    for sc in d["screens"]:
        if app is not None and sc.get("app") != app:
            continue
        if doc_filter is not None and str(sc.get("doc")) not in doc_filter:
            continue
        p = ROOT / sc["screenshot"]
        assert p.exists(), p
        im = Image.open(p)
        assert im.size == (W0, H0), (p, im.size)
        rows = extract_clean_rows(sc)
        rec = {
            "source": source, "doc": sc.get("doc"), "state": sc.get("state"),
            "path": sc["screenshot"], "sha256": sc.get("sha256"), "rows": rows,
        }
        screens.append(rec)
    return screens


def build_split(split_name):
    if split_name == "fresh":
        train_screens = (load_screens(M761_DATA, source="m761") +
                         load_screens(M696_DATA, app="notepadpp", source="m696"))
        eval_screens = load_screens(M764_DATA, source="m764")
    elif split_name == "fallback":
        train_screens = load_screens(M761_DATA, doc_filter=("1", "2", "3"), source="m761")
        eval_screens = (load_screens(M761_DATA, doc_filter=("4",), source="m761") +
                        load_screens(M696_DATA, app="notepadpp", source="m696"))
    else:
        raise ValueError(split_name)

    train_rows = []
    for si, rec in enumerate(train_screens):
        for row in rec["rows"]:
            train_rows.append({
                "screen": si, "source": rec["source"], "doc": rec["doc"], "state": rec["state"],
                "label": row["label"], "rect": row["rect"], "family": row["family"],
                "word_idx": V_MAP[row["label"]],
            })

    eval_recs = []
    eval_pairs = []
    seen_screen_ids = set()
    for rec in eval_screens:
        doc_tag = rec["doc"] if rec["doc"] is not None else "m696"
        sid = f"{rec['source']}_{doc_tag}_{rec['state']}"
        assert sid not in seen_screen_ids, sid
        seen_screen_ids.add(sid)
        eval_rec = {
            "id": sid, "source": rec["source"], "doc": rec["doc"], "state": rec["state"],
            "path": rec["path"], "rows": rec["rows"],
        }
        eval_recs.append(eval_rec)
        for row in rec["rows"]:
            eval_pairs.append({
                "id": sid, "source": rec["source"], "doc": rec["doc"], "state": rec["state"],
                "label": row["label"], "family": row["family"], "path": rec["path"],
                "rects": [row["rect"]], "word_idx": V_MAP[row["label"]],
            })

    exp = SPLIT_EXPECT[split_name]
    assert len(train_screens) == exp["train_screens"], (split_name, len(train_screens))
    assert len(train_rows) == exp["train_rows"], (split_name, len(train_rows))
    assert len(eval_recs) == exp["eval_screens"], (split_name, len(eval_recs))
    assert len(eval_pairs) == exp["eval_pairs"], (split_name, len(eval_pairs))

    train_counts = Counter(r["label"] for r in train_rows)
    eval_counts = Counter(p["label"] for p in eval_pairs)
    for lab in KEY_MENU_LABELS:
        assert train_counts[lab] == exp["train_key_per_label"], (split_name, lab, train_counts[lab])
        assert eval_counts[lab] == exp["eval_key_per_label"], (split_name, lab, eval_counts[lab])
    for lab in REPLACE_LABELS:
        assert train_counts[lab] == exp["train_replace_per_label"], (split_name, lab, train_counts[lab])
        assert eval_counts[lab] == exp["eval_replace_per_label"], (split_name, lab, eval_counts[lab])

    key_pairs = [p for p in eval_pairs if p["family"] == "key_menu"]
    rep_pairs = [p for p in eval_pairs if p["family"] == "replace_dialog"]
    ra_pairs = [p for p in eval_pairs if p["label"] == "Replace All"]
    assert len(key_pairs) == exp["key_pairs"], (split_name, len(key_pairs))
    assert len(rep_pairs) == exp["rep_pairs"], (split_name, len(rep_pairs))
    assert len(ra_pairs) == exp["ra_pairs"], (split_name, len(ra_pairs))

    # no eval screenshot path/sha leak into train
    train_paths = {str((ROOT / rec["path"]).resolve()) for rec in train_screens}
    eval_paths = {str((ROOT / rec["path"]).resolve()) for rec in eval_recs}
    assert not (train_paths & eval_paths), ("eval path leaked into train", sorted(train_paths & eval_paths)[:3])
    train_shas = {rec["sha256"] for rec in train_screens if rec.get("sha256")}
    eval_shas = {rec["sha256"] for rec in eval_recs if rec.get("sha256")}
    if train_shas and eval_shas:
        assert not (train_shas & eval_shas), ("eval sha leaked into train", sorted(train_shas & eval_shas)[:3])

    stats = {
        "split": split_name,
        "train_screens": len(train_screens), "train_rows": len(train_rows),
        "train_sources": dict(Counter(r["source"] for r in train_screens)),
        "train_by_state": dict(Counter(r["state"] for r in train_screens)),
        "train_label_counts": {lab: train_counts[lab] for lab in V_TASK},
        "train_unique_labels": len(set(r["label"] for r in train_rows)),
        "eval_screens": len(eval_recs),
        "eval_sources": dict(Counter(r["source"] for r in eval_recs)),
        "eval_by_state": dict(Counter(r["state"] for r in eval_recs)),
        "eval_pairs": len(eval_pairs), "key_pairs": len(key_pairs),
        "rep_pairs": len(rep_pairs), "ra_pairs": len(ra_pairs),
        "eval_label_counts": {lab: eval_counts[lab] for lab in V_TASK},
        "no_path_overlap": True, "no_sha_overlap": True,
    }
    return {
        "split": split_name, "train_screens": train_screens, "train_rows": train_rows,
        "eval_recs": eval_recs, "eval_pairs": eval_pairs, "stats": stats,
    }


def build_epoch_indices(train_rows, rng):
    """Use all train rows once; oversample rare labels: Tools/Find Next/Close >=40, others >=15."""
    by_label = defaultdict(list)
    for i, r in enumerate(train_rows):
        by_label[r["label"]].append(i)
    idxs = list(range(len(train_rows)))
    extra = 0
    for lab in sorted(by_label):
        cur = len(by_label[lab])
        target = RARE_MIN_PER_LABEL_PER_EP if lab in RARE_OVERSAMPLE_LABELS else MIN_PER_LABEL_PER_EP
        need = target - cur
        if need > 0:
            picks = rng.choice(by_label[lab], size=need, replace=True).tolist()
            idxs.extend(int(x) for x in picks)
            extra += need
    if len(idxs) > MAX_TRAIN_ANN_PER_EP:
        idxs = idxs[:MAX_TRAIN_ANN_PER_EP]
    rng.shuffle(idxs)
    return idxs, extra


def sample_crop_fixed_pad(rng, rect, rw=CW, rh=CH, max_pad=MAX_PAD):
    """Crop sampler allowing <=max_pad replicate padding outside image bounds."""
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
    """Crop (3,H0,W0) uint8 tensor with replicate padding outside image."""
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
        "rare_labels_ge_40": all(cnt[lab] >= RARE_MIN_PER_LABEL_PER_EP for lab in RARE_OVERSAMPLE_LABELS),
        "edge_pad_count": edge, "skipped": skipped, "boxes_ok": boxes_ok,
    }


def edge_padding_test():
    d = json.loads(M761_DATA.read_text(encoding="utf-8"))
    sc = next(s for s in d["screens"] if s["state"] == "main")
    im = Image.open(ROOT / sc["screenshot"]).convert("RGB")
    assert im.size == (W0, H0)
    bank_img = torch.from_numpy(np.asarray(im).copy()).permute(2, 0, 1).contiguous()
    rng = np.random.RandomState(SEED)
    tested = edge_tested = 0
    for _ in range(30):
        r = sample_crop_aug_pad(rng, KEY_RECTS["File"])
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
    r2 = sample_crop_aug_pad(rng, REPLACE_PRIMARY_RECTS["Replace All"])
    assert r2 is not None
    x0, y0, rw, rh, box = r2
    c2 = crop_padded(bank_img, x0, y0, rw, rh)
    assert c2.shape == (3, rh, rw) and c2.dtype == torch.uint8
    return {
        "file_rect": KEY_RECTS["File"], "file_rect_tests": tested,
        "file_rect_edge_pad_tests": edge_tested,
        "replace_all_rect": REPLACE_PRIMARY_RECTS["Replace All"],
        "padded_crop_shape_ok": True, "box_in_crop_ok": True,
        "max_pad": MAX_PAD,
    }


def budget_info():
    s = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    b = s.get("budget", {})
    return {
        "state_version": s.get("version"), "today": time.strftime("%Y-%m-%d"),
        "budget_date": b.get("date"), "train_runs_today": b.get("train_runs_today"),
        "train_minutes_today": b.get("train_minutes_today"),
        "collect_sessions_today": b.get("collect_sessions_today"),
    }


def check_budget_guard():
    bi = budget_info()
    today = bi["today"]
    runs = int(bi["train_runs_today"] or 0)
    minutes = float(bi["train_minutes_today"] or 0)
    # M810 state budget: weekday cap 600 min/day, single run <=90 min; run count not capped.
    if bi["budget_date"] == today and minutes >= 600:
        raise SystemExit(
            "[budget] REFUSE training: budget date == today %s train_minutes_today=%s >= 600 "
            "(daily cap reached; only --dry-check allowed)" % (today, minutes))
    return bi


def dry_check():
    t0 = time.time()
    assert M810_PREREG.exists(), "M810_PREREG missing"
    assert str(CKPT).endswith("policy_gui_ground_m811_npp_v4.pt") and "m765" not in CKPT.name and "m807" not in CKPT.name
    model = M687.GuiGroundV5(len(V_TASK))
    n_params = sum(p.numel() for p in model.parameters())
    assert len(V_TASK) == 12 and n_params == EXPECTED_PARAMS, (len(V_TASK), n_params)
    summaries = {}
    for split_name in ("fresh", "fallback"):
        built = build_split(split_name)
        sim = simulate_crops(built["train_rows"], SEED)
        assert sim["skipped"] == 0 and sim["boxes_ok"], (split_name, sim)
        assert sim["all_labels_ge_15"], (split_name, sim)
        if split_name == "fresh":
            assert sim["epoch_crops"] == 498, sim["epoch_crops"]
            assert sim["oversample_extra"] == 210, sim["oversample_extra"]
            assert sim["rare_labels_ge_40"], sim
        assert built["stats"]["train_screens"] == (44 if split_name == "fresh" else 30)
        assert built["stats"]["train_rows"] == (288 if split_name == "fresh" else 198)
        assert built["stats"]["eval_pairs"] == (264 if split_name == "fresh" else 90)
        summaries[split_name] = {
            "stats": built["stats"],
            "epoch_oversample": sim,
        }
    edge_test = edge_padding_test()
    m764_verdict = None
    if M764_DATA.exists():
        m764_verdict = json.loads(M764_DATA.read_text(encoding="utf-8")).get("verdict")
    out = {
        "mode": "dry-check",
        "training_performed": False, "checkpoint_written": False,
        "output_json_written": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True,
        "m810_prereg_exists": True,
        "vocab": V_TASK, "vocab_size": len(V_TASK),
        "arch": "GuiGroundV5", "params": n_params, "expected_params": EXPECTED_PARAMS,
        "params_le_1e8": bool(n_params <= 10 ** 8),
        "m764_verdict": m764_verdict,
        "auto_split": "fresh" if m764_verdict == "764-capture-ok" else "fallback",
        "config": {
            "epochs": EPOCHS, "batch": BATCH, "lr": LR, "seed": SEED,
            "pos_weight_default": POS_W, "rare_pos_labels": RARE_POS_LABELS, "rare_pos_weight": RARE_POS_W,
            "rare_oversample_labels": RARE_OVERSAMPLE_LABELS,
            "min_per_label_per_epoch": MIN_PER_LABEL_PER_EP,
            "rare_min_per_label_per_epoch": RARE_MIN_PER_LABEL_PER_EP,
            "max_train_ann_per_epoch": MAX_TRAIN_ANN_PER_EP, "max_pad": MAX_PAD,
        },
        "checkpoint_target": str(CKPT.relative_to(ROOT)).replace("\\", "/"),
        "output_target": str(OUT.relative_to(ROOT)).replace("\\", "/"),
        "budget": budget_info(),
        "splits": summaries,
        "edge_padding_test": edge_test,
        "seconds": round(time.time() - t0, 2),
        "note": "M811 dry-check only (0 train/0 collect/0 live/desktop untouched); no checkpoint/JSON written; new checkpoint path m811_npp_v4 verified never overwrite m765 v2/m807 v3",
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
    eval_recs = built["eval_recs"]
    eval_pairs = built["eval_pairs"]
    pairs_by_screen = defaultdict(list)
    for p in eval_pairs:
        pairs_by_screen[p["id"]].append(p)
    x0, y0, x1, y1 = NPP_MASK_RECT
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
            "id": p["id"], "source": p["source"], "state": p["state"], "label": p["label"],
            "family": p["family"], "rects": p["rects"], "metrics": compact(mm),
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
                "id": r["id"], "source": r["source"], "state": r["state"], "label": r["label"],
                "pred_xy": r["metrics"]["masked_top1"]["xy"], "rects": r["rects"],
                "rank": r["metrics"]["gt_rank_masked"],
                "margin": r["metrics"]["gt_margin_to_masked_top1"],
                "pred_in_other_gt": other,
            })
        return {
            "n": n, "hits": hits, "hit_rate": round(hits / max(1, n), 4),
            "by_label": by_label, "failures": failures,
            "confusion_counts": dict(conf_counts.most_common()),
        }

    key_agg = agg([r for r in per_pair if r["family"] == "key_menu"])
    rep_agg = agg([r for r in per_pair if r["family"] == "replace_dialog"])
    ra_agg = agg([r for r in per_pair if r["label"] == "Replace All"])
    return per_pair, key_agg, rep_agg, ra_agg, eval_sec


def run_training(split_arg="auto", audit_note=""):
    t_all = time.time()
    bi_before = check_budget_guard()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    if split_arg == "auto":
        m764_verdict = None
        if M764_DATA.exists():
            m764_verdict = json.loads(M764_DATA.read_text(encoding="utf-8")).get("verdict")
        split_name = "fresh" if m764_verdict == "764-capture-ok" else "fallback"
    else:
        split_name = split_arg
    built = build_split(split_name)
    stats = built["stats"]
    print(f"[split] {split_name} train_screens={stats['train_screens']} train_rows={stats['train_rows']} "
          f"eval_screens={stats['eval_screens']} eval_pairs={stats['eval_pairs']} "
          f"key={stats['key_pairs']} rep={stats['rep_pairs']} ra={stats['ra_pairs']}", flush=True)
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
                "pos_w": RARE_POS_W if smp["label"] in RARE_POS_LABELS else POS_W,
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
            pw = torch.tensor([c["pos_w"] for c in chunk], dtype=torch.float32, device=dev).view(-1, 1, 1)
            loss = F.binary_cross_entropy_with_logits(sel, tgt, pos_weight=pw)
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

    assert M810_PREREG.exists(), "M810_PREREG missing"
    assert CKPT.name == "policy_gui_ground_m811_npp_v4.pt", CKPT
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "state_dict": model.state_dict(), "arch": "GuiGroundV5", "n_params": n_params,
        "vocab": V_TASK, "vocab_map": V_MAP, "crop": [CW, CH], "cell": CELL,
        "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m811_npp_crop_v4",
        "split": split_name, "train_sources": stats["train_sources"],
        "eval_sources": stats["eval_sources"], "mask_rect": NPP_MASK_RECT,
        "min_per_label_per_epoch": MIN_PER_LABEL_PER_EP,
        "rare_min_per_label_per_epoch": RARE_MIN_PER_LABEL_PER_EP,
        "rare_oversample_labels": RARE_OVERSAMPLE_LABELS,
        "rare_pos_labels": RARE_POS_LABELS, "rare_pos_weight": RARE_POS_W,
        "max_train_ann_per_epoch": MAX_TRAIN_ANN_PER_EP, "max_pad": MAX_PAD,
        "edge_pad_count": edge_pad_count,
    }, CKPT)
    ckpt_bytes = CKPT.read_bytes()
    ckpt_sha256 = hashlib.sha256(ckpt_bytes).hexdigest()

    per_pair, key_agg, rep_agg, ra_agg, eval_sec = evaluate(model, built, dev)
    training_ok = bool(train_sec <= 5400 and n_params == EXPECTED_PARAMS)
    key_ok = bool(key_agg["n"] == 240 and key_agg["hits"] >= 228 and key_agg["hit_rate"] >= 0.95)
    tools_ok = bool(key_agg["by_label"].get("Tools", {}).get("hits", 0) >= 36)
    other_key_ok = bool(all(key_agg["by_label"].get(lab, {}).get("hits", 0) >= 38
                            for lab in ("File", "Edit", "Search", "View", "Settings")))
    ra_ok = bool(ra_agg["n"] == 4 and ra_agg["hits"] == 4)
    rep_hits = rep_agg["by_label"]
    find_next_ok = bool(rep_hits.get("Find Next", {}).get("hits", 0) >= 3)
    close_ok = bool(rep_hits.get("Close", {}).get("hits", 0) >= 3)
    fields_ok = bool(all(rep_hits.get(lab, {}).get("hits", 0) >= 3
                         for lab in ("Find what:", "Replace with:", "Replace")))
    rep_overall_ok = bool(rep_agg["n"] == 24 and rep_agg["hits"] >= 20)
    split_ok = bool(split_name == "fresh" and stats["train_screens"] == 44 and stats["train_rows"] == 288 and
                    stats["eval_screens"] == 40 and stats["eval_pairs"] == 264)
    verdict = "807-ok" if (training_ok and split_ok and key_ok and tools_ok and other_key_ok and ra_ok and
                           find_next_ok and close_ok and fields_ok and rep_overall_ok) else "partial"
    print(f"[key_menu] {key_agg['hits']}/{key_agg['n']}={key_agg['hit_rate']} by_label={key_agg['by_label']}", flush=True)
    print(f"[replace_all] {ra_agg['hits']}/{ra_agg['n']}={ra_agg['hit_rate']}", flush=True)
    print(f"[replace_dialog] {rep_agg['hits']}/{rep_agg['n']}={rep_agg['hit_rate']} by_label={rep_agg['by_label']}", flush=True)
    print(f"[verdict] {verdict} train={train_sec}s params={n_params} key_ok={key_ok} tools_ok={tools_ok} "
          f"other_key_ok={other_key_ok} ra_ok={ra_ok} find_next_ok={find_next_ok} close_ok={close_ok} "
          f"fields_ok={fields_ok} rep_overall_ok={rep_overall_ok} split_ok={split_ok}", flush=True)

    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": (
                "M811 symmetric targeted NPP v4 offline training + fresh M764 offline eval "
                "(0 collection, 0 live, desktop untouched): V_task=12 same labels/GT/data as M765/M807 "
                "(old vocab80/old checkpoints/M758/M805/M807/M809 untouched); fresh split train M761 40 + "
                "M696 NPP 4 = 44 screens/288 rows, eval-only M764 40 fresh screens/264 pairs "
                "(240 key + 24 replace: Tools 40, Replace All 4, Find Next 4, Close 4, Replace 4, fields 4 each); "
                "GuiGroundV5(12)=188,588 params; fixed symmetric targeted config epochs 100, "
                "batch32, Adam lr1e-3, seed0, mild aug/edge pad<=64, all 6 replace-dialog labels + Tools "
                "oversampled >=40 rows/label/epoch (other 5 key menus >=15; fresh epoch 498 crops extra 210), "
                "per-sample pos_weight 25 for Find Next/Close/Replace else 20, max_train_ann_per_ep 2000, single "
                "fresh eval after 100 epochs no eval selection; new checkpoint "
                "policy_gui_ground_m811_npp_v4.pt (never overwrite m765 v2/m807 v3); NPP eval mask "
                "[2,0,2558,1390] includes native menu bar."
            ),
            "seconds": round(time.time() - t_all, 1),
            "train_seconds": train_sec, "eval_seconds": eval_sec,
            "state_version_before": bi_before.get("state_version"),
            "budget_before": bi_before,
            "audit_fast_gate": audit_note or "UNSET: M811 prereg fixed targeted config",
            "no_collection": True, "no_live": True, "desktop_untouched": True,
            "training_runs": 1, "collection_sessions": 0,
            "params": n_params, "vocab_size": len(V_TASK), "vocab": V_TASK,
            "vocab_source": "curated V_task=12 (results/paper/M810_PREREG.md; data/GT same as M765)",
            "epochs": EPOCHS, "batch": BATCH, "lr": LR, "seed": SEED,
            "pos_weight": POS_W, "rare_pos_labels": RARE_POS_LABELS, "rare_pos_weight": RARE_POS_W,
            "max_train_ann_per_epoch": MAX_TRAIN_ANN_PER_EP,
            "min_per_label_per_epoch": MIN_PER_LABEL_PER_EP,
            "rare_min_per_label_per_epoch": RARE_MIN_PER_LABEL_PER_EP,
            "rare_oversample_labels": RARE_OVERSAMPLE_LABELS,
            "max_pad": MAX_PAD,
            "edge_pad_count": edge_pad_count,
            "edge_pad_fraction": round(edge_pad_count / max(1, total_crops), 4),
            "total_crops": total_crops, "skipped_crops": skipped_crops,
            "split": split_name,
            "n_train_screens": stats["train_screens"], "n_train_rows": stats["train_rows"],
            "train_sources": stats["train_sources"], "train_by_state": stats["train_by_state"],
            "train_label_counts": stats["train_label_counts"],
            "n_train_unique_labels": stats["train_unique_labels"],
            "eval_screens": stats["eval_screens"], "eval_sources": stats["eval_sources"],
            "eval_by_state": stats["eval_by_state"],
            "eval_mask_rect": NPP_MASK_RECT, "cell": CELL, "crop": [CW, CH],
            "key_menu_labels": KEY_MENU_LABELS, "replace_labels": REPLACE_LABELS,
            "cleaned_gt": {
                "key_menu_rects": KEY_RECTS,
                "replace_primary_rects": REPLACE_PRIMARY_RECTS,
                "replace_field_union_rects": REPLACE_FIELD_UNION_RECTS,
            },
            "eval_pairs": {
                "total": stats["eval_pairs"], "key_menu": stats["key_pairs"],
                "replace_dialog": stats["rep_pairs"], "replace_all": stats["ra_pairs"],
            },
            "eval_label_counts": stats["eval_label_counts"],
            "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/"),
            "checkpoint_bytes": len(ckpt_bytes), "checkpoint_sha256": ckpt_sha256,
            "prereg": "results/paper/M810_PREREG.md",
            "loss_history": hist,
            "eval_protocol": (
                "M749/M736/M754 exact full-screen sliding raw_max stride128x96 cell4px 512x288; "
                "NPP mask [2,0,2558,1390] includes menu bar; target label from V_task=12; "
                "cleaned single rect/union GT per label per screen; failure pred_in_other_gt confusion"
            ),
        },
        "results": {"key_menu": key_agg, "replace_all": ra_agg, "replace_dialog": rep_agg},
        "per_pair": per_pair,
        "decision": {
            "criteria": {
                "split_fresh_44_288_vs_40_264": split_ok,
                "key_menu_overall_top1_ge_0.95_228of240": key_ok,
                "tools_top1_ge_0.90_36of40": tools_ok,
                "other5_key_menus_each_ge_38of40": other_key_ok,
                "replace_all_4of4": ra_ok,
                "find_next_ge_3of4": find_next_ok,
                "close_ge_3of4": close_ok,
                "fields_and_replace_each_ge_3of4": fields_ok,
                "replace_dialog_overall_ge_20of24": rep_overall_ok,
                "training_le_5400s": bool(train_sec <= 5400),
                "params_eq_188588_le_1e8": bool(n_params == EXPECTED_PARAMS),
            },
            "training_ok": training_ok,
            "next_if_ok": (
                "M812 live prereg: 6-step reversible menu File/Edit/Search/View/Settings/Tools "
                "(GT Tools [362,23,46,19]) + SendInput Unicode ReplaceAll reversible disk loop + "
                "predicted Replace button single-replace intermediate disk OLD=1/NEW=1 then ReplaceAll "
                "-> NEW=2/OLD=0 + predicted Close button (GT [1419,729,137,23]) click verify dialog_closed; "
                "same own NPP/doc 0 train/0 collect 1 live; criteria >=2/3 chain success, menu 18/18 "
                "strict/restored/pred_in_client/menu_opened, Replace intermediate 3/3, ReplaceAll exact, "
                "Close 6/6 in_gt/clicked/dialog_closed, 12/12 sendinput_unicode, no clipboard/no UIA/"
                "cleanup/guard0/nonown0/errors[]"
            ),
            "next_if_partial": (
                "record 811-partial/negative asset; keep old M765 v2 canonical and M807/M809 assets; no "
                "live; do not repeat identical symmetric config blindly (route per §5); old results/"
                "boundaries unchanged; 10^10 offline boundary unchanged"
            ),
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[m811] wrote {OUT} elapsed={res['meta']['seconds']}s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-check", action="store_true",
                    help="verify split/params/oversample/edge padding only; no training/outputs")
    ap.add_argument("--split", choices=["auto", "fresh", "fallback"], default="auto")
    ap.add_argument("--audit-note", default="")
    args = ap.parse_args()
    if args.dry_check:
        dry_check()
        return
    run_training(split_arg=args.split, audit_note=args.audit_note)


if __name__ == "__main__":
    main()
