"""M216: end-to-end fine-tune Florence-2-base on expanded real QGIS corpus (fresh55 held out).

Prereg: results/paper/M216_PREREG.md
- Train rows: audit 216 + m1d_train 1102 + demo-new 835 (no fresh55 images) = 2153 base,
  plus generic-template copies (button +897, combobox 47*8=376) = 3426 rows.
- Rows use finetune_florence_tk.build_example schema: screenshot/instruction/params(screen)/
  screen=[2560,1440]/meta={}; label fallback 120x24 box centred on params.
- Model: pretrained microsoft/Florence-2-base (all params), AdamW lr1e-5, fp16 autocast,
  GradScaler, accum=2, max 4 epochs, hard wall cap 80 minutes.
- Eval: fresh55 (55 images/55 rows, zero overlap) via F.evaluate (beams=3, gen_tokens=32),
  then compute hit@target_rect from predicted screen (cx,cy) vs demo target_rect.
"""
import json
import math
import random
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402
from torch.optim import AdamW  # noqa: E402

import finetune_florence_tk as F  # noqa: E402
import m213_true_fresh_eval as M13  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
PRED = ART / "audit_predictions"
WORK = ART / "m216_finetune_qgis"
OUT = ROOT / "results/computer_use/m216_finetune_qgis.json"
WALL_LIMIT_S = 80 * 60


def abs_path(p):
    p = Path(p)
    return p if p.is_absolute() else ROOT / p


def mkrow(rid, screenshot, instr, x, y, screen=(2560, 1440)):
    return {"id": rid, "screenshot": str(abs_path(screenshot)), "instruction": instr,
            "params": {"x": float(x), "y": float(y)},
            "screen": [int(screen[0]), int(screen[1])], "meta": {}}


def main():
    t_all = time.time()
    random.seed(20261216)
    np.random.seed(20261216)
    torch.manual_seed(20261216)

    fresh = M13.load_fresh()
    fresh_imgs = {M13.norm(r["path"]) for r in fresh}
    assert len(fresh) == 55

    # audit 216
    aud_man = json.load(open(ART / "audit_manifest.json", encoding="utf-8"))
    a1 = {r["id"]: r for r in json.load(open(PRED / "layered_A1.json", encoding="utf-8"))["rows"]}
    a3 = {r["id"]: r for r in json.load(open(PRED / "layered_A3u1024.json", encoding="utf-8"))["rows"]}
    base = []
    for r in aud_man["rows"]:
        pa, pb = a1.get(r["id"], {}), a3.get(r["id"], {})
        if pa.get("px") is None or pb.get("px") is None:
            continue
        L, T0, R, B = r["rect_full"]
        cx, cy = (L + R) / 2.0, (T0 + B) / 2.0
        base.append(mkrow(r["id"], r["image"], r["instruction"], cx, cy, r.get("screen", [2560, 1440])))
    n_audit = len(base)
    # m1d_train 1102
    m1d = json.load(open(ROOT / "results/computer_use/m1d_train.json", encoding="utf-8"))
    for r in m1d:
        p = r["params"]
        if not abs_path(r["screenshot"]).exists():
            continue
        base.append(mkrow(r["id"], r["screenshot"], r["instruction"], p["x"], p["y"], r.get("screen", [2560, 1440])))
    n_gt = len(base) - n_audit
    # demo new 835 (exclude fresh55 images)
    for p in sorted((ART / "qgis").glob("*/demo.json")):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        for r in d:
            if r.get("action") != "click" or not r.get("target_rect") or not r.get("screenshot"):
                continue
            sp = abs_path(r["screenshot"])
            if not sp.exists() or M13.norm(sp) in fresh_imgs:
                continue
            L, T0, R, B = r["target_rect"]
            base.append(mkrow(r["id"], sp, r["instruction"], (L + R) / 2.0, (T0 + B) / 2.0,
                              r.get("screen", [2560, 1440])))
    print(f"[data] base audit={n_audit} m1d={n_gt} demo={len(base) - n_audit - n_gt} total={len(base)}", flush=True)
    assert n_audit == 216 and n_gt == 1102 and len(base) == 2153

    btn = [r for r in base if "button" in r["instruction"].lower() and "combobox" not in r["instruction"].lower()]
    combo = [r for r in base if "combobox" in r["instruction"].lower()]
    train = list(base)
    for r in btn:
        q = dict(r)
        q["instruction"] = "Click the button"
        train.append(q)
    for _ in range(8):
        for r in combo:
            q = dict(r)
            q["instruction"] = "Click the combobox"
            train.append(q)
    print(f"[data] augmented train total={len(train)} (button_rows={len(btn)}, combo_rows={len(combo)} x8)", flush=True)
    assert len(train) == 3426
    # hard check: no fresh image leaked into train
    train_imgs = {M13.norm(r["screenshot"]) for r in train}
    print(f"[data] train unique imgs={len(train_imgs)} overlap_fresh={len(train_imgs & fresh_imgs)}", flush=True)
    assert len(train_imgs & fresh_imgs) == 0

    # model
    model, proc = F.load_model("float32", 0)
    model.to("cuda")
    opt = AdamW([p for p in model.parameters() if p.requires_grad], lr=1e-5)
    scaler = torch.amp.GradScaler("cuda")
    WORK.mkdir(parents=True, exist_ok=True)
    max_epochs = 4
    accum = 2
    epochs_done = 0
    steps_done = 0
    t0 = time.time()
    aborted = False
    for ep in range(1, max_epochs + 1):
        if time.time() - t0 > WALL_LIMIT_S:
            print(f"[stop] wall limit before epoch {ep}", flush=True)
            aborted = True
            break
        model.train()
        t1 = time.time()
        tot, n = 0.0, 0
        for i, row in enumerate(train):
            if time.time() - t0 > WALL_LIMIT_S + 300:
                print(f"[stop] hard wall limit inside epoch {ep} at row {i}", flush=True)
                aborted = True
                break
            inputs, labels = F.build_example(proc, row)
            input_ids = inputs["input_ids"].to("cuda")
            pixel_values = inputs["pixel_values"].to("cuda")
            labels = labels.to("cuda")
            with torch.autocast("cuda", dtype=torch.float16):
                out = model(input_ids=input_ids, pixel_values=pixel_values, labels=labels)
                loss = out.loss / accum
            scaler.scale(loss).backward()
            tot += float(out.loss)
            n += 1
            steps_done += 1
            if (i + 1) % accum == 0:
                scaler.step(opt)
                scaler.update()
                opt.zero_grad(set_to_none=True)
            if i % 200 == 0:
                print(f"[ep {ep}] {i}/{len(train)} loss={tot / max(n, 1):.4f} "
                      f"elapsed={(time.time() - t0) / 60:.1f}min", flush=True)
        # flush any pending accumulation
        if (n % accum) != 0:
            try:
                scaler.step(opt); scaler.update(); opt.zero_grad(set_to_none=True)
            except Exception:
                pass
        epochs_done = ep
        torch.save(model.state_dict(), WORK / f"ep{ep}.pth")
        print(f"[ep {ep}] done loss={tot / max(n, 1):.4f} rows={n} time={(time.time() - t1) / 60:.1f}min "
              f"total={(time.time() - t0) / 60:.1f}min aborted={aborted}", flush=True)
        if aborted:
            break
    torch.save(model.state_dict(), WORK / "final.pth")
    print(f"[train] epochs_done={epochs_done} steps={steps_done} minutes={(time.time() - t0) / 60:.1f}", flush=True)

    # evaluate fresh55
    fresh_rows = []
    rect_by_id = {}
    for r in fresh:
        im = Image.open(r["path"])
        W, H = im.size
        sw, sh = r["screen"][:2]
        L, T0, R, B = r["target_rect"]
        fx = [L * W / sw, T0 * H / sh, R * W / sw, B * H / sh]
        rect_by_id[r["id"]] = {"rect_img": fx, "rect_screen": r["target_rect"],
                               "instruction": r["instr"], "chain": r["chain"]}
        cx, cy = (L + R) / 2.0, (T0 + B) / 2.0
        fresh_rows.append({"id": r["id"], "screenshot": r["path"], "instruction": r["instr"],
                           "params": {"x": cx, "y": cy}, "screen": [sw, sh], "meta": {}})
    model.eval()
    hit26, med26 = F.evaluate(model, proc, fresh_rows, verbose=True, gen_tokens=32, beams=3)
    last = F.evaluate.last_rows
    per_row = []
    for row_l in last:
        rid, cx, cy, tx, ty = row_l
        info = rect_by_id[rid]
        L, T0, R, B = info["rect_screen"]
        ok = bool(cx is not None and L <= cx <= R and T0 <= cy <= B)
        err = None if cx is None else round(math.hypot(cx - (L + R) / 2.0, cy - (T0 + B) / 2.0), 1)
        per_row.append({"id": rid, "chain": info["chain"], "instruction": info["instruction"],
                        "target_rect_screen": [L, T0, R, B],
                        "pred_screen": None if cx is None else [cx, cy],
                        "hit_rect": ok, "err_to_center_px": err})
    n = len(per_row)
    def rate(key, rows=per_row):
        return round(sum(1 for r in rows if r[key]) / max(len(rows), 1), 4)
    by_instr = {}
    for ins in sorted({r["instruction"] for r in per_row}):
        rs = [r for r in per_row if r["instruction"] == ins]
        by_instr[ins] = {"n": len(rs), "hit_rect": rate("hit_rect", rs)}
    ov = {"n": n, "hit_rect": rate("hit_rect"), "hit26px_center": round(hit26, 4),
          "median_err_center_px": round(med26, 1),
          "parse_fail": sum(1 for r in per_row if r["pred_screen"] is None)}
    res = {"meta": {"train_rows": len(train), "base_rows": len(base), "n_audit": n_audit, "n_m1d": n_gt,
                    "n_demo": len(base) - n_audit - n_gt, "aug_button": len(btn), "aug_combo": len(combo) * 8,
                    "epochs_requested": max_epochs, "epochs_done": epochs_done, "steps_done": steps_done,
                    "aborted": aborted, "train_minutes": round((time.time() - t0) / 60, 1),
                    "total_minutes": round((time.time() - t_all) / 60, 1),
                    "ckpt": str(WORK / "final.pth"), "fresh_overlap": len(train_imgs & fresh_imgs)},
           "overall": ov, "by_instruction": by_instr, "per_row": per_row,
           "baseline_8b_same_set": 9 / 55,
           "strong_pass_ge_40_and_gt_8b": bool(ov["hit_rect"] >= 0.40 and ov["hit_rect"] > 9 / 55),
           "partial_20_40": bool(0.20 <= ov["hit_rect"] < 0.40),
           "fail_lt_20": bool(ov["hit_rect"] < 0.20)}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", ov, "by_instr", by_instr, flush=True)
    print("[verdict] strong", res["strong_pass_ge_40_and_gt_8b"], "partial", res["partial_20_40"],
          "fail", res["fail_lt_20"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
