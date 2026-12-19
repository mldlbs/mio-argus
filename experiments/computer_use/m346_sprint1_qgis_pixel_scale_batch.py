"""M346: Sprint1 QGIS pixel-only scale-control task batch (30 tasks, oracle + screenshot/action data).

Prereg: results/paper/M346_PREREG.md
Fresh QGIS pid10408; targets 0.75/0.80/0.85/0.90/0.95 x6 =30 tasks; oracle wheel dose capped 15/step
up to 6 steps, tolerance +-3%; saves canvas-region screenshots + action/scale records under
artifacts/computer_use/m5v/sprint1/. 0 training; 1 collection session.
"""
import json
import math
import random
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import pyautogui  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402

OUT = ROOT / "results/computer_use/m346_sprint1_qgis_pixel_scale_batch.json"
DATA_DIR = ROOT / "artifacts" / "computer_use" / "m5v" / "sprint1"
FACTORS = [0.75, 0.80, 0.85, 0.90, 0.95]
PER_FACTOR = 6
MAX_STEPS = 6
DOSE_CAP = 15
TOL = 0.03
ZOOM_PER_SCROLL = 1.00833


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
    base = canvas_info(call)
    if not base.get("ok") or not base.get("rect"):
        raise SystemExit("no canvas")
    base_scale = base["scale"]
    base_extent = base["extent"]
    rect = base["rect"]
    cx = rect[0] + rect[2] // 2
    cy = rect[1] + rect[3] // 2
    qg = M20.find_qgis_window()
    if qg is None:
        raise SystemExit("no QGIS window")
    M20.focus_qg(qg)
    time.sleep(0.3)
    if DATA_DIR.exists():
        shutil.rmtree(DATA_DIR, ignore_errors=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    rng = random.Random(20261219)
    tasks_spec = []
    for f in FACTORS:
        for k in range(PER_FACTOR):
            tasks_spec.append({"factor": f, "target_scale": base_scale * f})
    rng.shuffle(tasks_spec)

    rows = []
    aborted = False
    for ti, spec in enumerate(tasks_spec):
        tid = f"t{ti+1:02d}"
        target = spec["target_scale"]
        # ensure baseline
        call({"op": "set_extent", "box": base_extent}, timeout=5)
        time.sleep(0.22)
        cur0 = canvas_info(call)
        if abs(cur0["scale"] - base_scale) / base_scale > 1e-4 or extent_diff(cur0["extent"], base_extent) > 1e-4:
            rows.append({"task": tid, "factor": spec["factor"], "error": "baseline_reset_failed", "task_success": False})
            aborted = True
            print(f"[{tid}] baseline reset failed", flush=True)
            break
        steps = []
        success = False
        for si in range(1, MAX_STEPS + 1):
            cur = canvas_info(call)
            cur_scale = cur["scale"]
            rel_err = abs(cur_scale - target) / target
            if rel_err <= TOL:
                success = True
                break
            img_path = DATA_DIR / f"{tid}_s{si}.png"
            pyautogui.screenshot(region=(rect[0], rect[1], rect[2], rect[3])).save(img_path)
            needed_zoom = cur_scale / target
            dose = int(round(math.log(max(needed_zoom, 1e-9)) / math.log(ZOOM_PER_SCROLL)))
            dose = max(1, min(DOSE_CAP, dose))
            pyautogui.moveTo(cx, cy, duration=0.03)
            time.sleep(0.05)
            pyautogui.scroll(dose)
            time.sleep(0.42)
            after = canvas_info(call)
            after_scale = after["scale"]
            after_err = abs(after_scale - target) / target
            steps.append({
                "step": si, "png": str(img_path.relative_to(ROOT)).replace("\\", "/"),
                "action_scroll_units": dose,
                "scale_before": round(cur_scale, 4), "scale_after": round(after_scale, 4),
                "target_scale": round(target, 4),
                "rel_err_before": round(rel_err, 5), "rel_err_after": round(after_err, 5),
                "screenshot_size": [rect[2], rect[3]],
            })
            if after_err <= TOL:
                success = True
                break
        # restore baseline
        call({"op": "set_extent", "box": base_extent}, timeout=5)
        time.sleep(0.3)
        rest = canvas_info(call)
        rest_rel = abs(rest["scale"] - base_scale) / base_scale
        rest_ed = extent_diff(rest["extent"], base_extent)
        restored = bool(rest_rel <= 1e-4 and rest_ed <= 1e-4)
        final_scale = steps[-1]["scale_after"] if steps else base_scale
        final_err = abs(final_scale - target) / target
        row = {"task": tid, "factor": spec["factor"], "target_scale": round(target, 4),
               "steps": steps, "n_steps": len(steps),
               "final_scale": round(final_scale, 4), "final_rel_err": round(final_err, 5),
               "task_success": bool(success), "restored": restored,
               "restore_scale_rel_diff": round(rest_rel, 8), "restore_extent_max_diff": round(rest_ed, 8)}
        rows.append(row)
        print(f"[{tid} f={spec['factor']}] success={success} steps={len(steps)} final_err={final_err:.4f} "
              f"restored={restored}", flush=True)
        if not restored:
            print("[abort] baseline restore failed", flush=True)
            aborted = True
            break

    n = len(rows)
    succ = sum(1 for r in rows if r.get("task_success"))
    rest = sum(1 for r in rows if r.get("restored"))
    total_steps = sum(r.get("n_steps", 0) for r in rows)
    pngs = len(list(DATA_DIR.glob("*.png")))
    if aborted or rest != 30 or succ < 24:
        verdict = "fail"
    elif succ == 30 and rest == 30:
        verdict = "strong"
    else:
        verdict = "partial"
    summary = {
        "n_tasks": n, "success": succ, "restored": rest,
        "total_steps": total_steps, "n_screenshots": pngs,
        "mean_steps_per_success": round(total_steps / max(1, succ), 2),
        "verdict": verdict,
        "strong_30_of_30": bool(succ == 30 and rest == 30 and n == 30),
        "partial_24_29": bool(24 <= succ <= 29 and rest == 30),
        "fail_lt_24_or_restore": bool(succ < 24 or rest != 30),
    }
    res = {
        "status": "ok" if not aborted else "aborted_restore_failed",
        "meta": {
            "note": "M346 Sprint1 QGIS pixel-only scale-control task batch: targets factor 0.75/0.80/0.85/0.90/"
                    "0.95 x6=30 tasks; oracle wheel dose capped 15/step <=6 steps; canvas-region screenshots saved; "
                    "terminal verifier bridge canvas.scale +-3%; baseline reset via set_extent; 0 training, "
                    "1 collection session",
            "seconds": round(time.time() - t_all, 1),
            "base_scale": base_scale, "base_extent": base_extent, "canvas_rect": rect,
            "collection_session": 1, "training": 0,
        },
        "summary": summary,
        "tasks": rows,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (DATA_DIR / "manifest.json").write_text(json.dumps({
        "tasks": rows, "summary": summary, "base_scale": base_scale, "base_extent": base_extent,
        "canvas_rect": rect, "factors": FACTORS, "max_steps": MAX_STEPS, "dose_cap": DOSE_CAP,
        "tolerance": TOL, "zoom_per_scroll": ZOOM_PER_SCROLL,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
