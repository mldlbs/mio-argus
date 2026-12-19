"""M347: retry M346 Sprint1 QGIS pixel-only scale-control batch with modal guard + scroll preflight.

Prereg: results/paper/M347_PREREG.md
Fresh QGIS pid7508; close modal dialogs; set canonical base extent; preflight click+scroll(+3)
verify scale changes; then 30 tasks (0.75..0.95 x6) oracle + screenshots. 0 training, 1 collection.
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
import win32gui  # noqa: E402
import win32process  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402

OUT = ROOT / "results/computer_use/m347_sprint1_qgis_pixel_scale_batch_retry.json"
DATA_DIR = ROOT / "artifacts" / "computer_use" / "m5v" / "sprint1"
CANON_EXTENT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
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


def list_windows(pid):
    out = []

    def cb(hwnd, extra):
        try:
            if win32gui.IsWindowVisible(hwnd):
                _, wpid = win32process.GetWindowThreadProcessId(hwnd)
                if wpid == pid:
                    out.append((hwnd, win32gui.GetWindowText(hwnd) or "", win32gui.GetClassName(hwnd) or ""))
        except Exception:
            pass
        return True

    try:
        win32gui.EnumWindows(cb, None)
    except Exception:
        pass
    return out


def foreground_info():
    try:
        h = win32gui.GetForegroundWindow()
        _, pid = win32process.GetWindowThreadProcessId(h)
        return h, pid, win32gui.GetWindowText(h) or ""
    except Exception:
        return None, None, ""


def modal_guard(call, pid, main_hwnd):
    events = []
    try:
        r = call({"op": "close_dialogs"}, timeout=5)
        events.append({"close_dialogs": r})
    except Exception as e:
        events.append({"close_dialogs_err": str(e)})
    for _ in range(2):
        wins = list_windows(pid)
        bad = [w for w in wins if w[0] != main_hwnd and
               any(k in (w[1] or "") for k in ("Save", "保存", "Project", "关闭", "Close", "Error", "错误"))]
        if not bad:
            break
        for h, title, cls in bad:
            try:
                win32gui.SetForegroundWindow(h)
            except Exception:
                pass
            time.sleep(0.3)
            pyautogui.press("esc")
            time.sleep(0.5)
            events.append({"esc_window": [h, title, cls]})
    try:
        win32gui.SetForegroundWindow(main_hwnd)
    except Exception:
        pass
    time.sleep(0.4)
    fgh, fgpid, fgtitle = foreground_info()
    events.append({"foreground": [fgpid, fgtitle[:80]]})
    return events, fgpid, fgtitle


def main():
    t_all = time.time()
    from client import call
    print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
    qg = M20.find_qgis_window()
    if qg is None:
        raise SystemExit("no QGIS window")
    qg_pid = qg.element_info.process_id
    main_hwnd = qg.handle
    guard_events, fgpid, fgtitle = modal_guard(call, qg_pid, main_hwnd)
    print("[guard]", guard_events, flush=True)
    # canonical base extent
    call({"op": "set_extent", "box": CANON_EXTENT}, timeout=5)
    time.sleep(0.5)
    base = canvas_info(call)
    if not base.get("ok") or not base.get("rect"):
        raise SystemExit("no canvas")
    base_scale = base["scale"]
    base_extent = base["extent"]
    rect = base["rect"]
    cx = rect[0] + rect[2] // 2
    cy = rect[1] + rect[3] // 2
    print(f"[base] scale={base_scale} rect={rect} extent={base_extent}", flush=True)

    # preflight scroll check
    preflight = {"attempts": []}
    pre_ok = False
    for attempt in range(1, 3):
        try:
            win32gui.SetForegroundWindow(main_hwnd)
        except Exception:
            pass
        pyautogui.click(cx, cy)
        time.sleep(0.35)
        sb = canvas_info(call)
        pyautogui.moveTo(cx, cy, duration=0.03)
        time.sleep(0.08)
        pyautogui.scroll(3)
        time.sleep(0.5)
        sa = canvas_info(call)
        factor = sa["scale"] / sb["scale"]
        fgh, fgpid, fgtitle = foreground_info()
        preflight["attempts"].append({"attempt": attempt, "scale_before": sb["scale"],
                                      "scale_after": sa["scale"], "factor": round(factor, 5),
                                      "foreground": [fgpid, fgtitle[:80]]})
        print(f"[preflight {attempt}] factor={factor:.5f} fg={fgpid},{fgtitle!r}", flush=True)
        call({"op": "set_extent", "box": CANON_EXTENT}, timeout=5)
        time.sleep(0.35)
        if 0.95 <= factor <= 0.995:
            pre_ok = True
            break
        guard_events2, fgpid, fgtitle = modal_guard(call, qg_pid, main_hwnd)
        preflight.setdefault("guard_events", []).append(guard_events2)
        time.sleep(0.3)
    if not pre_ok:
        res = {"status": "aborted_preflight_failed",
               "meta": {"note": "M347 preflight scroll failed; no 30-task batch run; 0 training, 1 collection session attempted",
                        "seconds": round(time.time() - t_all, 1), "qgis_pid": qg_pid},
               "modal_guard_events": guard_events, "preflight": preflight,
               "summary": {"verdict": "fail", "strong_30_of_30": False, "partial_24_29": False,
                           "fail_lt_24_or_restore": True}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[abort] preflight failed", flush=True)
        print(f"[out] {OUT}", flush=True)
        return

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
            "note": "M347 retry M346 Sprint1 QGIS pixel-only scale-control task batch with modal guard + scroll "
                    "preflight + canonical base extent; 30 tasks; screenshots saved; 0 training, 1 collection",
            "seconds": round(time.time() - t_all, 1),
            "qgis_pid": qg_pid, "canon_extent": CANON_EXTENT,
            "base_scale": base_scale, "base_extent": base_extent, "canvas_rect": rect,
            "collection_session": 1, "training": 0,
            "modal_guard_events": guard_events, "preflight": preflight,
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
