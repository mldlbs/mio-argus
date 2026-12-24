"""M583: H' Phase-1 Task A collection for Inkscape v7 COLOR-DIVERSE pilot (20 tasks seed63; 5 palette colors) capturing 5 frame types:
pre.png, target_template.png, stepXX_post.png, noop_01.png, undo.png. Prereg: results/paper/M583_PREREG.md.
Explicit fullscreen+'5' calibrated viewport protocol (m395/m458). 1 collection session, 0 training.
"""
import hashlib
import json
import subprocess
import sys
import ctypes
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import parse_rect, find_qgis_window  # noqa: E402
from m374_inkscape_v3_collection import CROP_X0F, CROP_X1F, CROP_Y0F, CROP_Y1F  # noqa: E402
from m375_inkscape_v4_collection import find_main_window  # noqa: E402
from m544_phase1_collect_prep import APPS, gen_tasks  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m583_inkscape_colordiverse_collection.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/inkscape_v7_colordiverse_seed63"
PNG_DIR = DATA_DIR / "pngs"
SVG_DIR = ROOT / "artifacts/computer_use/m5v/inkscape_scratch/m583_colordiverse_svg"
TPL_SVG_DIR = SVG_DIR / "target"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
MAX_STEPS = 8
MAX_KEYS = 15
STEP = 2.0
TOL = 2.0
IMG_W, IMG_H = 392, 248
MIN_VIS_W, MIN_VIS_H = 2500, 1350
CAL_LO, CAL_HI = 200000, 350000
SEED = 63
N_TASKS = 20

PALETTE = ["#d33a3a", "#3366cc", "#2e8b57", "#e07b00", "#8e44ad"]  # red, blue, green, orange, purple


def color_for_task(tid):
    return PALETTE[(int(tid) - 1) % len(PALETTE)]


def central_saturated_component(win_rect):
    """Hue-agnostic saturated-foreground component in central crop (M550 logic: S>70 & V>70, ignore none)."""
    vx, vy, vw, vh = visible_rect(win_rect)
    if vw < 100 or vh < 100:
        return None, {"error": "offscreen", "visible_rect": [vx, vy, vw, vh]}
    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
    arr = np.asarray(shot)
    x0, x1 = int(vw * CROP_X0F), int(vw * CROP_X1F)
    y0, y1 = int(vh * CROP_Y0F), int(vh * CROP_Y1F)
    sub = arr[y0:y1, x0:x1]
    hsv = cv2.cvtColor(sub, cv2.COLOR_RGB2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    total_sub = int(mask.sum())
    info = {"window_rect": [vx, vy, vw, vh], "crop_local": [x0, y0, x1 - x0, y1 - y0],
            "saturated_pixels_crop": total_sub}
    if total_sub < 500:
        return None, info
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None, info
    areas = stats[1:, cv2.CC_STAT_AREA]
    k = int(areas.argmax()) + 1
    area = int(stats[k, cv2.CC_STAT_AREA])
    if area < 5000:
        info["largest_area"] = area
        return None, info
    cx = float(cents[k][0])
    cy = float(cents[k][1])
    bx, by, bw, bh = [int(stats[k, i]) for i in range(4)]
    info.update({"largest_area": area, "bbox_crop": [bx, by, bw, bh],
                 "center_in_crop": [int(round(cx)), int(round(cy))],
                 "center_global": [vx + x0 + int(round(cx)), vy + y0 + int(round(cy))]})
    return info, info


SVG_TMPL = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300">
  <rect id="probe_rect" x="{x}" y="40" width="180" height="120" fill="{fill}" stroke="#222" stroke-width="4"/>
  <circle id="probe_circle" cx="280" cy="180" r="70" fill="#808080" stroke="#111" stroke-width="4"/>
</svg>
"""


def write_svgs(tasks, out_dir, use_target=False):
    out_dir.mkdir(parents=True, exist_ok=True)
    n = 0
    for t in tasks:
        x = t["target_x"] if use_target else t["start_x"]
        svg = out_dir / f"task{t['task']:02d}.svg"
        svg.write_text(SVG_TMPL.format(x=int(round(x)), fill=color_for_task(t["task"])), encoding="utf-8")
        n += 1
    return n


def focus_window_no_restore(hwnd, max_attempts=4):
    info = {"fg_before": int(win32gui.GetForegroundWindow()), "attempts": 0}
    try:
        win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0,
                              win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW)
    except Exception:
        pass
    r = safe_rect(hwnd) or [0, 0, 1200, 800]
    wx, wy, ww, wh = r
    for attempt in range(1, max_attempts + 1):
        info["attempts"] = attempt
        if win32gui.GetForegroundWindow() == hwnd:
            break
        try:
            win32gui.SetForegroundWindow(hwnd)
        except Exception:
            pass
        try:
            ctypes.windll.user32.SwitchToThisWindow(hwnd, True)
        except Exception:
            pass
        time.sleep(0.25)
        if win32gui.GetForegroundWindow() == hwnd:
            break
        try:
            pyautogui.click(wx + ww // 2, max(6, min(wy + 14, 20)))
        except Exception:
            pass
        time.sleep(0.3)
    fg = int(win32gui.GetForegroundWindow())
    info["fg_after"] = fg
    info["fg_ok"] = bool(fg == hwnd)
    return info


def ensure_fullscreen(hwnd):
    try:
        win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
    except Exception:
        pass
    time.sleep(0.35)
    rr = safe_rect(hwnd)
    vr = visible_rect(rr) if rr else None
    if not (rr and vr and vr[2] >= MIN_VIS_W and vr[3] >= MIN_VIS_H):
        try:
            win32gui.MoveWindow(hwnd, -8, -8, 2576, 1408, True)
        except Exception:
            pass
        time.sleep(0.35)
        rr = safe_rect(hwnd)
        vr = visible_rect(rr) if rr else None
    if rr and vr and vr[2] >= MIN_VIS_W and vr[3] >= MIN_VIS_H:
        return rr
    return None


def kill_own(own_pid):
    kill_pids = {own_pid} | descendants(own_pid)
    for pid in sorted(kill_pids, reverse=True):
        try:
            psutil.Process(pid).terminate()
        except Exception:
            pass
    time.sleep(0.5)
    for pid in sorted(kill_pids, reverse=True):
        try:
            if psutil.pid_exists(pid):
                psutil.Process(pid).kill()
        except Exception:
            pass
    time.sleep(0.35)
    return [pid for pid in kill_pids if psutil.pid_exists(pid)]


def setup_window(own_pid):
    pids = {own_pid} | descendants(own_pid)
    win = find_main_window(pids, timeout=12.0)
    if not win:
        return None, None, "main_window_not_found"
    cal_ok = False
    info = None
    err = None
    for _attempt in range(1, 4):
        rr = ensure_fullscreen(win["hwnd"])
        if not rr:
            err = "window_geometry_failed"
            break
        win["rect"] = rr
        focus_window_no_restore(win["hwnd"], 4)
        time.sleep(0.25)
        vx, vy, vw, vh = visible_rect(win["rect"])
        pyautogui.click(vx + 120, vy + vh // 2)
        time.sleep(0.25)
        pyautogui.press("5")
        time.sleep(0.65)
        rr2 = ensure_fullscreen(win["hwnd"])
        if not rr2:
            err = "window_geometry_failed"
            break
        win["rect"] = rr2
        focus_window_no_restore(win["hwnd"], 4)
        time.sleep(0.2)
        info = None
        for _ in range(3):
            cand, _ = central_saturated_component(win["rect"])
            if cand is not None:
                info = cand
                break
            time.sleep(0.5)
        area = info.get("largest_area") if info else None
        if area is not None and CAL_LO <= area <= CAL_HI:
            cal_ok = True
            break
        time.sleep(0.4)
    if not cal_ok:
        return win, info, err or "viewport_calibration_failed"
    return win, info, None


def cap_png(path, win):
    vx, vy, vw, vh = visible_rect(win["rect"])
    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    shot.save(path)
    return path


def capture_target_template(task):
    tid = task["task"]
    svg = TPL_SVG_DIR / f"task{tid:02d}.svg"
    path = PNG_DIR / f"task{tid:02d}_target_template.png"
    proc = subprocess.Popen([str(EXE), str(svg)])
    own_pid = proc.pid
    try:
        win, info, err = setup_window(own_pid)
        if err:
            return {"ok": False, "error": err, "path": None}
        cap_png(path, win)
        return {"ok": True, "error": None, "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                "red_area": info.get("largest_area") if info else None}
    finally:
        rem = kill_own(own_pid)
        time.sleep(0.2)


def collect_task(task):
    tid = task["task"]
    start_x, target_x = float(task["start_x"]), float(task["target_x"])
    svg = SVG_DIR / f"task{tid:02d}.svg"
    row = {"task": tid, "start_x": start_x, "target_x": target_x,
           "reset_ok": False, "viewport_calibration": {"attempts": 0, "ok": False, "red_area": None},
           "selection": {"attempts": 0, "selected": False},
           "steps": [], "pre_png": None, "target_template_png": None,
           "noop_png": None, "undo_png": None, "last_post_png": None,
           "final_x": None, "undo_x": None, "success": False, "error": None, "remaining_pids": []}
    r0 = parse_rect(svg)
    row["reset_ok"] = bool(r0.get("ok") and r0.get("x") == start_x)
    proc = subprocess.Popen([str(EXE), str(svg)])
    own_pid = proc.pid
    try:
        win, info, err = setup_window(own_pid)
        if info:
            row["viewport_calibration"]["red_area"] = info.get("largest_area")
            row["viewport_calibration"]["ok"] = bool(err is None)
        if err:
            row["error"] = err
            return row
        # selection verify: click red center, right (+2.0), ctrl+s, left back, ctrl+s
        selected = False
        vx, vy, vw, vh = visible_rect(win["rect"])
        for attempt in range(1, 4):
            row["selection"]["attempts"] = attempt
            focus_window_no_restore(win["hwnd"], 4)
            time.sleep(0.2)
            info2 = None
            for _ in range(4):
                cand, _ = central_saturated_component(win["rect"])
                if cand is not None and CAL_LO <= cand.get("largest_area", 0) <= CAL_HI:
                    info2 = cand
                    break
                time.sleep(0.5)
            if info2 is None:
                time.sleep(0.5)
                continue
            cx, cy = info2["center_global"]
            pyautogui.click(cx, cy)
            time.sleep(0.3)
            pyautogui.moveTo(vx + 30, vy + vh - 60)
            time.sleep(0.2)
            pyautogui.press("right")
            time.sleep(0.25)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(0.9)
            rp = parse_rect(svg)
            x_test = rp.get("x") if rp.get("ok") else None
            if x_test is not None and abs((x_test - start_x) - STEP) <= 0.01:
                pyautogui.press("left")
                time.sleep(0.25)
                pyautogui.hotkey("ctrl", "s")
                time.sleep(0.9)
                rb = parse_rect(svg)
                x_back = rb.get("x") if rb.get("ok") else None
                if x_back is not None and abs(x_back - start_x) <= 0.01:
                    selected = True
            if selected:
                break
        row["selection"]["selected"] = selected
        if not selected:
            row["error"] = "selection_failed"
            return row
        # pre frame
        pre = PNG_DIR / f"task{tid:02d}_pre.png"
        cap_png(pre, win)
        row["pre_png"] = str(pre.relative_to(ROOT)).replace("\\", "/")
        x_cur = start_x
        last_dir = "right"
        last_post = None
        for st in range(1, MAX_STEPS + 1):
            if abs(target_x - x_cur) <= TOL:
                break
            dose = int(round((target_x - x_cur) / STEP))
            dose = int(max(-MAX_KEYS, min(MAX_KEYS, dose)))
            if dose == 0:
                dose = 1 if target_x > x_cur else -1
            direction = "right" if dose > 0 else "left"
            for _ in range(abs(dose)):
                pyautogui.press(direction)
                time.sleep(0.08)
            time.sleep(0.3)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(0.9)
            rp = parse_rect(svg)
            x_after = rp.get("x") if rp.get("ok") else None
            post = PNG_DIR / f"task{tid:02d}_step{st:02d}_post.png"
            cap_png(post, win)
            step_row = {"step": st, "post_png": str(post.relative_to(ROOT)).replace("\\", "/"),
                        "x_before": x_cur, "x_after": x_after, "dose": dose, "direction": direction,
                        "dx": round(x_after - x_cur, 4) if x_after is not None else None}
            row["steps"].append(step_row)
            last_dir = direction
            last_post = post
            if x_after is None:
                row["error"] = "parse_failed_after_step"
                break
            x_cur = x_after
            if abs(target_x - x_cur) <= TOL:
                break
        row["final_x"] = x_cur
        # no-op control
        time.sleep(0.8)
        noop = PNG_DIR / f"task{tid:02d}_noop_01.png"
        cap_png(noop, win)
        row["noop_png"] = str(noop.relative_to(ROOT)).replace("\\", "/")
        # undo: opposite of last direction by 1 key
        opp = "left" if last_dir == "right" else "right"
        pyautogui.press(opp)
        time.sleep(0.25)
        pyautogui.hotkey("ctrl", "s")
        time.sleep(0.9)
        rp = parse_rect(svg)
        x_undo = rp.get("x") if rp.get("ok") else None
        row["undo_x"] = x_undo
        undo = PNG_DIR / f"task{tid:02d}_undo.png"
        cap_png(undo, win)
        row["undo_png"] = str(undo.relative_to(ROOT)).replace("\\", "/")
        row["undo_dx"] = round(x_undo - x_cur, 4) if x_undo is not None else None
        row["last_post_png"] = str(last_post.relative_to(ROOT)).replace("\\", "/") if last_post else None
        row["success"] = bool(row["final_x"] is not None and abs(target_x - row["final_x"]) <= TOL
                              and 1 <= len(row["steps"]) <= MAX_STEPS)
        if row["error"] is None and not row["success"]:
            row["error"] = "final_not_reached"
    except Exception as e:
        row["error"] = repr(e)
    finally:
        rem = kill_own(own_pid)
        row["remaining_pids"] = rem
    return row


def generic_center(path):
    img = cv2.imread(str(path))
    if img is None:
        return None
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None
    k = int(np.argmax(stats[1:, cv2.CC_STAT_AREA])) + 1
    if int(stats[k, cv2.CC_STAT_AREA]) < 20:
        return None
    return float(cents[k][0] / img.shape[1])


def gdiff(a, b):
    ia = cv2.imread(str(a))
    ib = cv2.imread(str(b))
    if ia is None or ib is None or ia.shape != ib.shape:
        return None
    return round(float(np.abs(ia.astype(np.float32) - ib.astype(np.float32)).mean()), 3)


def main():
    t_all = time.time()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    app = [a for a in APPS if a["name"] == "inkscape_v7"][0]
    tasks = gen_tasks(app, SEED, N_TASKS)
    n_svg = write_svgs(tasks, SVG_DIR, use_target=False)
    n_tpl = write_svgs(tasks, TPL_SVG_DIR, use_target=True)
    print(f"[gen] tasks={len(tasks)} svg={n_svg} tpl_svg={n_tpl}", flush=True)
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    rows = []
    leftover_all = set()
    qg_restored = False
    try:
        for task in tasks:
            r = collect_task(task)
            tpl = capture_target_template(task)
            r["target_template"] = tpl
            r["target_template_png"] = tpl.get("path")
            rows.append(r)
            leftover_all.update(r.get("remaining_pids", []))
            print(f"[task {r['task']:02d}/{N_TASKS}] reset={r['reset_ok']} sel={r['selection']['selected']} "
                  f"steps={len(r['steps'])} final={r['final_x']} target={r['target_x']} undo_x={r['undo_x']} "
                  f"success={r['success']} tpl_ok={tpl['ok']} error={r['error']}", flush=True)
    finally:
        if qg_min and qg_hwnd:
            try:
                win32gui.ShowWindow(qg_hwnd, win32con.SW_RESTORE)
                try:
                    win32gui.SetForegroundWindow(qg_hwnd)
                except Exception:
                    pass
                qg_restored = True
            except Exception:
                pass
    qg_canvas = None
    try:
        sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
        from client import call
        call({"op": "win", "maximize": True}, timeout=5)
        call({"op": "set_extent", "box": CANON_EXT}, timeout=5)
        time.sleep(0.6)
        qg_canvas = call({"op": "canvas"}, timeout=5)
    except Exception as e:
        qg_canvas = {"error": repr(e)}
    ext_ok = bool(isinstance(qg_canvas, dict) and isinstance(qg_canvas.get("extent"), list)
                  and all(abs(float(a) - float(b)) < 1e-4 for a, b in zip(qg_canvas["extent"], CANON_EXT)))
    qg_ok = bool(isinstance(qg_canvas, dict) and qg_canvas.get("ok")
                 and abs(float(qg_canvas.get("scale", 0)) - CANON_SCALE) < 0.01 and ext_ok
                 and (not qg_min or qg_restored))
    pngs = sorted(PNG_DIR.glob("task*.png"))
    hashes = {}
    bad_png = []
    for p in pngs:
        try:
            im = cv2.imread(str(p))
            if im is None or im.shape[1] != IMG_W or im.shape[0] != IMG_H or float(im.std()) < 1.0:
                bad_png.append(p.name)
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            hashes.setdefault(h, []).append(p.name)
        except Exception:
            bad_png.append(p.name)
    accidental_dup = []
    intentional_dup = 0
    for names in hashes.values():
        if len(names) <= 1:
            continue
        ok_identity = (len(names) == 2 and any("_noop_" in n for n in names)
                       and any("_post.png" in n for n in names))
        if ok_identity:
            intentional_dup += 1
        else:
            accidental_dup.append(names)
    success_tol = []
    fin, tpls = [], []
    noop_diffs, changed_diffs, undo_diffs = [], [], []
    for r in rows:
        if not r.get("success"):
            continue
        pre = ROOT / r["pre_png"] if r["pre_png"] else None
        tplp = ROOT / r["target_template_png"] if r.get("target_template_png") else None
        lastp = ROOT / r["last_post_png"] if r.get("last_post_png") else None
        cfin = generic_center(lastp) if lastp and lastp.exists() else None
        ctpl = generic_center(tplp) if tplp and tplp.exists() else None
        if cfin is not None and ctpl is not None:
            fin.append(cfin)
            tpls.append(ctpl)
            success_tol.append({"task": r["task"], "c_final": round(cfin, 4), "c_target": round(ctpl, 4),
                                "abs_diff": round(abs(cfin - ctpl), 4),
                                "success_tol0002": bool(abs(cfin - ctpl) <= 0.002)})
            if r.get("noop_png") and lastp and lastp.exists():
                nd = gdiff(lastp, ROOT / r["noop_png"])
                if nd is not None:
                    noop_diffs.append(nd)
            if r.get("undo_png") and lastp and lastp.exists():
                ud = gdiff(lastp, ROOT / r["undo_png"])
                if ud is not None:
                    undo_diffs.append(ud)
        step_posts = [ROOT / s["post_png"] for s in r["steps"] if s.get("post_png")]
        for a, b in zip(step_posts, step_posts[1:]):
            d = gdiff(a, b)
            if d is not None:
                changed_diffs.append(d)
    # tol=0.002 success rate and all-pairs wrong-template FPR
    n_ok = sum(1 for x in success_tol if x["success_tol0002"])
    wrong = [abs(fin[i] - tpls[j]) for i in range(len(fin)) for j in range(len(tpls)) if i != j]
    wrong_fp = sum(1 for x in wrong if x <= 0.002)
    n_valid = sum(1 for r in rows if r["reset_ok"] and r["selection"]["selected"] and r["success"]
                  and r["error"] is None and r.get("target_template") and r["target_template"]["ok"])
    cleanup_ok = len(leftover_all) == 0 and qg_ok
    frame_types_ok = all(
        (r.get("pre_png") and r.get("target_template_png") and r.get("noop_png") and r.get("undo_png")
         and len(r.get("steps", [])) >= 1) for r in rows if r.get("success"))
    if n_valid == N_TASKS and not bad_png and not accidental_dup and cleanup_ok and frame_types_ok:
        verdict = "collected-ok"
    elif n_valid >= 15 and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {
        "n_tasks": len(rows), "n_valid": n_valid, "n_steps": sum(len(r["steps"]) for r in rows),
        "n_pngs": len(pngs), "n_unique_pngs": len(hashes),
        "duplicate_groups_total": len([v for v in hashes.values() if len(v) > 1]),
        "intentional_noop_post_dups": intentional_dup, "accidental_dup_groups": len(accidental_dup),
        "bad_png": len(bad_png), "frame_types_ok": frame_types_ok,
        "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored,
        "generic_calibration": {
            "n_success_checked": len(success_tol),
            "success_tol0002_rate": round(n_ok / max(1, len(success_tol)), 4),
            "abs_center_diff_median": round(float(np.median([x["abs_diff"] for x in success_tol])), 4) if success_tol else None,
            "abs_center_diff_max": round(max([x["abs_diff"] for x in success_tol]), 4) if success_tol else None,
            "noop_diff_median": round(float(np.median(noop_diffs)), 3) if noop_diffs else None,
            "noop_diff_max": round(max(noop_diffs), 3) if noop_diffs else None,
            "changed_diff_median": round(float(np.median(changed_diffs)), 3) if changed_diffs else None,
            "undo_diff_median": round(float(np.median(undo_diffs)), 3) if undo_diffs else None,
            "wrong_template_n": len(wrong),
            "wrong_template_false_positive": wrong_fp,
            "wrong_template_fpr": round(wrong_fp / len(wrong), 4) if wrong else None,
        },
        "verdict": verdict,
    }
    manifest = {
        "meta": {"note": "M583 H' Phase-1 Inkscape v7 Task A dataset: 20 tasks seed63; frames pre/target_template/stepXX_post/noop_01/undo; "
                         "x/target in manifest for audit only; policy input/feedback must use pixels only; 1 collect session, 0 train",
                 "seed": SEED, "n_tasks": N_TASKS, "img_wh": [IMG_W, IMG_H], "step_svg": STEP, "tol": TOL,
                 "max_steps": MAX_STEPS, "max_keys": MAX_KEYS, "seconds": round(time.time() - t_all, 1)},
        "summary": summary, "tasks": rows,
    }
    (DATA_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok", "meta": {"note": "M583 H' Phase-1 Inkscape v7 Task A collection", "seconds": round(time.time() - t_all, 1),
                                     "manifest": str((DATA_DIR / "manifest.json").relative_to(ROOT)).replace("\\", "/")},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[elapsed]", round(time.time() - t_all, 1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
