"""M350: live pixel-only closed-loop evaluation of pixel policy v1 (log head) on QGIS canvas.

Prereg: results/paper/M350_PREREG.md
10 tasks (unseen target factors 0.78/0.82/0.88/0.92/0.97 x2); policy observes only canvas
screenshot + target factor; bridge canvas.scale is evaluator-only; <=8 steps; +-3% terminal;
reset via set_extent; 0 training, 0 collection (no screenshots saved).
"""
import json
import math
import random
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m349_train_pixel_policy_v1 as M349  # noqa: E402

OUT = ROOT / "results/computer_use/m350_pixel_policy_v1_live_eval.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint1/policy_v1.pt"
CANON_EXTENT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
FACTORS = [0.78, 0.82, 0.88, 0.92, 0.97]
TRIALS_PER_FACTOR = 2
MAX_STEPS = 8
TOL = 0.03
BASE_SCALE_MODEL = M349.BASE_SCALE
ZOOM_PER_SCROLL = M349.ZOOM_PER_SCROLL
IMG_W, IMG_H = M349.IMG_W, M349.IMG_H


def canvas_info(call):
    c = call({"op": "canvas"}, timeout=5)
    return {"ok": bool(c.get("ok")), "rect": c.get("rect"), "scale": c.get("scale"),
            "extent": c.get("extent")}


def extent_diff(a, b):
    if not a or not b or len(a) != 4 or len(b) != 4:
        return 1e9
    return max(abs(a[i] - b[i]) for i in range(4))


def main():
    t_all = time.time()
    from client import call
    print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
    call({"op": "close_dialogs"}, timeout=5)
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    fd = ck["state_dict"]
    model = M349.PixelPolicyV1()
    model.load_state_dict(fd)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(dev).eval()

    qg = M20.find_qgis_window()
    if qg is not None:
        try:
            qg.set_focus()
        except Exception:
            pass
    call({"op": "set_extent", "box": CANON_EXTENT}, timeout=5)
    time.sleep(0.5)
    base = canvas_info(call)
    base_scale = base["scale"]
    rect = base["rect"]
    cx = rect[0] + rect[2] // 2
    cy = rect[1] + rect[3] // 2
    print(f"[base] scale={base_scale} rect={rect}", flush=True)
    # focus via canvas center click (same fix as M347)
    pyautogui.click(cx, cy)
    time.sleep(0.4)

    tasks = []
    for f in FACTORS:
        for k in range(TRIALS_PER_FACTOR):
            tasks.append({"factor": f, "trial": k + 1})
    random.Random(20261219).shuffle(tasks)

    rows = []
    aborted = False
    for ti, spec in enumerate(tasks):
        factor = spec["factor"]
        target_scale = base_scale * factor
        target_log = math.log(target_scale / base_scale)
        call({"op": "set_extent", "box": CANON_EXTENT}, timeout=5)
        time.sleep(0.35)
        cur0 = canvas_info(call)
        if abs(cur0["scale"] - base_scale) / base_scale > 1e-4 or extent_diff(cur0["extent"], CANON_EXTENT) > 1e-4:
            rows.append({"task": ti + 1, "factor": factor, "error": "baseline_reset_failed",
                         "task_success": False, "restored": False})
            aborted = True
            print(f"[t{ti+1}] baseline reset failed", flush=True)
            break
        steps = []
        success = False
        for si in range(1, MAX_STEPS + 1):
            shot = pyautogui.screenshot(region=(rect[0], rect[1], rect[2], rect[3])).convert("RGB").resize((IMG_W, IMG_H))
            arr = np.asarray(shot, dtype=np.float32) / 255.0
            x = torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0).to(dev)
            tf = torch.tensor([[factor]], dtype=torch.float32, device=dev)
            with torch.no_grad():
                pl, _ = model(x, tf)
            pred_log = float(pl.item())
            dose_raw = (pred_log - target_log) / math.log(ZOOM_PER_SCROLL)
            dose = int(min(15, max(1, round(dose_raw))))
            pyautogui.moveTo(cx, cy, duration=0.03)
            time.sleep(0.05)
            pyautogui.scroll(dose)
            time.sleep(0.45)
            cur = canvas_info(call)
            scale_after = cur["scale"]
            rel_err = abs(scale_after - target_scale) / target_scale
            steps.append({"step": si, "pred_log_scale": round(pred_log, 5),
                          "target_log_scale": round(target_log, 5), "dose_raw": round(dose_raw, 2),
                          "action_scroll_units": dose,
                          "scale_after": round(scale_after, 4),
                          "rel_err": round(rel_err, 5),
                          "ok": bool(rel_err <= TOL)})
            if rel_err <= TOL:
                success = True
                break
        call({"op": "set_extent", "box": CANON_EXTENT}, timeout=5)
        time.sleep(0.3)
        rest = canvas_info(call)
        rest_rel = abs(rest["scale"] - base_scale) / base_scale
        rest_ed = extent_diff(rest["extent"], CANON_EXTENT)
        restored = bool(rest_rel <= 1e-4 and rest_ed <= 1e-4)
        row = {"task": ti + 1, "factor": factor, "trial": spec["trial"],
               "target_scale": round(target_scale, 4), "steps": steps, "n_steps": len(steps),
               "final_rel_err": steps[-1]["rel_err"] if steps else None,
               "task_success": bool(success), "restored": restored,
               "restore_scale_rel_diff": round(rest_rel, 8),
               "restore_extent_max_diff": round(rest_ed, 8)}
        rows.append(row)
        print(f"[t{ti+1}/10 f={factor}] success={success} steps={len(steps)} "
              f"final_err={row['final_rel_err']} restored={restored}", flush=True)
        if not restored:
            print("[abort] baseline restore failed", flush=True)
            aborted = True
            break

    n = len(rows)
    succ = sum(1 for r in rows if r.get("task_success"))
    rest = sum(1 for r in rows if r.get("restored"))
    if aborted or rest != 10 or succ <= 5:
        verdict = "fail"
    elif succ >= 8 and rest == 10:
        verdict = "strong"
    elif 6 <= succ <= 7 and rest == 10:
        verdict = "partial"
    else:
        verdict = "fail"
    by_factor = {}
    for f in FACTORS:
        rs = [r for r in rows if r.get("factor") == f]
        by_factor[str(f)] = {"n": len(rs), "success": sum(1 for r in rs if r.get("task_success"))}
    res = {
        "status": "ok" if not aborted else "aborted_restore_failed",
        "meta": {"note": "M350 live pixel-only closed-loop evaluation of pixel policy v1 (log head) on QGIS "
                         "pid7508 canvas; unseen target factors 0.78/0.82/0.88/0.92/0.97 x2=10 tasks; policy "
                         "observes only canvas screenshot + target factor; bridge canvas.scale evaluator-only; "
                         "0 training, 0 collection (no screenshots saved)",
                 "seconds": round(time.time() - t_all, 1), "ckpt": str(CKPT),
                 "base_scale": base_scale, "rect": rect, "max_steps": MAX_STEPS,
                 "tolerance": TOL, "factors": FACTORS, "trials_per_factor": TRIALS_PER_FACTOR,
                 "device": str(dev)},
        "summary": {"n": n, "success": succ, "restored": rest, "by_factor": by_factor,
                    "mean_steps_per_success": round(sum(r["n_steps"] for r in rows if r.get("task_success")) /
                                                    max(1, succ), 2),
                    "verdict": verdict,
                    "strong_ge_8_of_10": bool(succ >= 8 and rest == 10),
                    "partial_6_7_of_10": bool(6 <= succ <= 7 and rest == 10),
                    "fail_le_5_or_restore": bool(succ <= 5 or rest != 10)},
        "tasks": rows,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
