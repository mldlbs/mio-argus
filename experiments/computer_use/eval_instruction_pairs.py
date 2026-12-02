"""P5：同屏多指令——模型会不会指到被点名的那个控件？

做法：对 216 清单每行，从 affordances 挑 3 个"有名字"的候选（排除与真实目标重叠的），
生成 `Click the '{text}'`，看预测点是否落进该控件矩形。

用法：
    python experiments/computer_use/eval_instruction_pairs.py \
        --ckpt artifacts/checkpoints/inloop_p3_patch768.pth --head patch --res 768
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "mio"), str(ROOT / "experiments" / "computer_use")]
from mio_argus import get_image_processor, get_tokenizer  # noqa: E402

MAN = ROOT / "artifacts/computer_use_inloop/audit_manifest.json"


def box(a):
    x, y, w, h = a["rect"]
    return x, y, x + w, y + h


def usable(a):
    t = (a.get("text") or "").strip()
    x1, y1, x2, y2 = box(a)
    w, h = x2 - x1, y2 - y1
    return (bool(t) and 10 <= w <= 600 and 8 <= h <= 200
            and 0 <= x1 and 0 <= y1 and x2 <= 2560 and y2 <= 1440)


def overlap(a, r, pad=2):
    ax1, ay1, ax2, ay2 = box(a)
    x1, y1, x2, y2 = r["rect_full"]
    return not (ax2 < x1 - pad or ax1 > x2 + pad or ay2 < y1 - pad or ay1 > y2 + pad)


ROLE = {
    "QMenu": "menuitem", "QAction": "menuitem", "QToolButton": "button",
    "QPushButton": "button", "QComboBox": "combobox", "QTreeWidget": "treeitem",
    "QTreeView": "treeitem", "QLineEdit": "edit", "QCheckBox": "checkbox",
    "QRadioButton": "radio", "QgsSpinBox": "spinbox", "QgsDoubleSpinBox": "spinbox",
}


def load_model(ckpt, head, device):
    if head == "patch":
        from grid_model import PatchModel
        m = PatchModel(num_actions=6, freeze_vit=True, freeze_gpt2=True).to(device)
    else:
        from mio_argus import ComputerUseModelV3
        m = ComputerUseModelV3(num_actions=6, freeze_vit=True, freeze_gpt2=True).to(device)
    st = torch.load(ckpt, map_location=device)
    m.load_state_dict(st.get("model", st), strict=False)
    return m.eval()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--head", default="patch", choices=["patch", "v3"])
    ap.add_argument("--res", type=int, default=768)
    ap.add_argument("--per-row", type=int, default=3)
    ap.add_argument("--only-classes", default="", help="逗号分隔的 cls 白名单，如 QPushButton")
    ap.add_argument("--with-role", action="store_true",
                    help="指令里加角色词（与训练模板一致）")
    ap.add_argument("--tasks", default="", help="逗号分隔的 task 白名单（留出集验证用）")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default="results/computer_use/instruction_pairs.json")
    args = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = load_model(args.ckpt, args.head, device)
    tok, proc = get_tokenizer(), get_image_processor()
    rows = json.load(open(MAN, encoding="utf-8"))["rows"]
    if args.tasks:
        keep = {t.strip() for t in args.tasks.split(",") if t.strip()}
        rows = [r for r in rows if r.get("task") in keep]
    if args.limit:
        rows = rows[:args.limit]

    recs, cache_img = [], {}
    for i, r in enumerate(rows):
        img_path = r["image"]
        if img_path not in cache_img:
            cache_img[img_path] = Image.open(img_path).convert("RGB").resize((args.res, args.res))
        img = cache_img[img_path]
        px = proc(images=img, return_tensors="pt", do_resize=False)["pixel_values"].to(device)

        cands = [a for a in (r.get("affordances") or []) if usable(a) and not overlap(a, r)]
        if args.only_classes:
            allowed = {c.strip() for c in args.only_classes.split(",") if c.strip()}
            cands = [a for a in cands if (a.get("cls") or "") in allowed]
        cands.sort(key=lambda a: (box(a)[1], box(a)[0]))
        for a in cands[:args.per_row]:
            role = ROLE.get(a.get("cls") or "", "control")
            txt = a["text"].strip()
            ins = f"Click the '{txt}' {role}" if args.with_role else f"Click the '{txt}'"
            enc = tok(ins, return_tensors="pt", truncation=True, max_length=64, padding="max_length")
            with torch.no_grad():
                out = model(px, enc["input_ids"].to(device), enc["attention_mask"].to(device))
            c = out["coord_pred"][0].float().cpu().numpy()
            gx, gy = float(c[0]) * 2560, float(c[1]) * 1440
            x1, y1, x2, y2 = box(a)
            hit = x1 <= gx <= x2 and y1 <= gy <= y2
            ox1, oy1, ox2, oy2 = r["rect_full"]
            in_orig = ox1 <= gx <= ox2 and oy1 <= gy <= oy2
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            recs.append({"row": r["id"], "text": a["text"], "cls": a.get("cls"),
                         "pred": [round(gx, 1), round(gy, 1)],
                         "cand_box": [x1, y1, x2, y2], "hit": bool(hit),
                         "in_original_target": bool(in_orig),
                         "dist_to_cand_center": round(((gx - cx) ** 2 + (gy - cy) ** 2) ** 0.5, 1)})
        if (i + 1) % 20 == 0:
            n = len(recs)
            print(f"  [{i+1}/{len(rows)}] n={n} follow={sum(x['hit'] for x in recs)/n:.3f}",
                  flush=True)

    n = len(recs)
    follow = sum(x["hit"] for x in recs) / max(n, 1)
    in_orig = sum(x["in_original_target"] for x in recs) / max(n, 1)
    med_dist = float(np.median([x["dist_to_cand_center"] for x in recs])) if recs else None

    # C2：同一屏内不同指令造成的预测差异（说明"是否对文本敏感"）
    by_row = {}
    for x in recs:
        by_row.setdefault(x["row"], []).append(x["pred"])
    spreads = []
    for pts in by_row.values():
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                spreads.append(((pts[i][0] - pts[j][0]) ** 2 +
                                (pts[i][1] - pts[j][1]) ** 2) ** 0.5)
    spread = float(np.median(spreads)) if spreads else None

    verdict = ("INSTRUCTION_FOLLOWING" if follow >= 0.40
               else "PARTIAL" if follow >= 0.15 else "INSTRUCTION_BLIND")
    out = {"ckpt": args.ckpt, "res": args.res, "n": n, "follow_rate": follow,
           "in_original_target_rate": in_orig, "median_dist_to_named_control": med_dist,
           "within_screen_pred_spread_px": spread,
           "verdict": verdict, "rows": recs}
    p = ROOT / args.out
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("n", "follow_rate", "in_original_target_rate",
                                          "median_dist_to_named_control",
                                          "within_screen_pred_spread_px", "verdict")},
                     ensure_ascii=False, indent=2))
    print(f"[out] {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
