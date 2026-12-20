"""M369: Sprint 2 Inkscape object-position real trajectory data collection (30 tasks).

Prereg: results/paper/M369_PREREG.md
Self-guards collection budget: if budget.date == today and collect_sessions_today >= collect_cap,
writes deferred_budget_cap JSON and exits without launching GUI. Otherwise:
for each of 30 tasks: fresh temp SVG rect x=start_x, launch Inkscape (QGIS minimized during session,
restored after), locate largest red component click to select, oracle arrow-key steps <=8 toward target_x,
saving pre-step window screenshot (resized 196x124 RGB) + manifest with x_before/x_after/action.
0 training; 1 collection session.
"""
import json
import math
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import find_window_for_pids, descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import (  # noqa: E402
    parse_rect, find_qgis_window, largest_red_component)

OUT = ROOT / "results/computer_use/m369_inkscape_object_position_collection.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow"
STATE = ROOT / "results/paper/AUTONOMY_STATE.json"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
QGIS_PID = 7508
STEP = 2.0
TOL = 2.0
N_TASKS = 30
MAX_STEPS = 8
IMG_W, IMG_H = 196, 124
SEED = 0
K_CHOICES = [3, 4, 5, 6, 8, 10, 12, 15, 18, 21, 24, 25, 28, 30, 32, 35]
SVG_TMPL = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300">
  <rect id="probe_rect" x="{x}" y="40" width="180" height="120" fill="#d33a3a" stroke="#222" stroke-width="4"/>
  <circle id="probe_circle" cx="280" cy="180" r="70" fill="#3366cc" stroke="#111" stroke-width="4"/>
</svg>
"""


def budget_allows():
    s = json.loads(STATE.read_text(encoding="utf-8"))
    b = s.get("budget", {})
    today = time.strftime("%Y-%m-%d")
    if b.get("date") != today:
        return True, f"new budget day: {b.get('date')} -> {today}"
    used = int(b.get("collect_sessions_today", 0))
    cap = b.get("collect_cap")
    if cap is None:
        return True, f"collection unlimited (used {used}; cap null)"
    cap = int(cap)
    if used >= cap:
        return False, f"collection cap full today ({used}/{cap})"
    return True, f"collection allowed ({used}/{cap})"


def build_tasks():
    rng = random.Random(SEED)
    tasks = []
    seen = set()
    attempts = 0
    while len(tasks) < N_TASKS and attempts < 2000:
        attempts += 1
        start = rng.randint(12, 198)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + 2 * k
        if not (6 <= target <= 214):
            continue
        key = (start, target)
        if key in seen:
            continue
        seen.add(key)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks


def main():
    t_all = time.time()
    ok, msg = budget_allows()
    print(f"[budget] {msg}", flush=True)
    if not ok:
        res = {"status": "deferred_budget_cap", "message": msg,
               "meta": {"note": "M369 Inkscape data collection deferred: daily collection cap reached; no GUI action taken",
                        "seconds": round(time.time() - t_all, 2)}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[out] {OUT}", flush=True)
        return
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    tasks = build_tasks()
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    task_rows = []
    leftover_all = set()
    resets_ok = 0
    try:
        for spec in tasks:
            tid = spec["task"]
            start_x, target_x = float(spec["start_x"]), float(spec["target_x"])
            svg = SCRATCH / f"m369_task{tid:02d}.svg"
            svg.write_text(SVG_TMPL.format(x=int(round(start_x))), encoding="utf-8")
            r0 = parse_rect(svg)
            reset_ok = bool(r0.get("ok") and r0.get("x") == start_x)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_x": start_x, "target_x": target_x,
                   "reset_ok": reset_ok, "steps": [], "final_x": None, "final_err": None,
                   "reached": False, "valid": False, "error": None, "pngs": []}
            proc = subprocess.Popen([str(EXE), str(svg)])
            own_pid = proc.pid
            win = None
            x_cur = start_x
            try:
                time.sleep(1.3)
                pids = {own_pid} | descendants(own_pid)
                win = find_window_for_pids(pids, timeout=8.0)
                time.sleep(0.6)
                pids = {own_pid} | descendants(own_pid)
                live = find_window_for_pids(pids, timeout=2.0)
                if live is not None:
                    win = live
                if not win:
                    row["error"] = "no_window"
                    task_rows.append(row)
                    continue
                rr = safe_rect(win["hwnd"])
                if rr:
                    win["rect"] = rr
                try:
                    win32gui.ShowWindow(win["hwnd"], win32con.SW_RESTORE)
                    win32gui.SetWindowPos(win["hwnd"], win32con.HWND_TOP, 0, 0, 0, 0,
                                          win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW)
                except Exception:
                    pass
                wx, wy, ww, wh = win["rect"]
                for _ in range(4):
                    if win32gui.GetForegroundWindow() == win["hwnd"]:
                        break
                    try:
                        win32gui.SetForegroundWindow(win["hwnd"])
                    except Exception:
                        pass
                    pyautogui.click(wx + ww // 2, max(6, min(wy + 14, 20)))
                    time.sleep(0.3)
                time.sleep(0.4)
                red = {}
                for attempt in range(3):
                    info, _ = largest_red_component(win["rect"])
                    if info is not None:
                        red = info
                        break
                    time.sleep(0.9)
                if not red or "center_global" not in red:
                    row["error"] = "red_component_not_found"
                    task_rows.append(row)
                    continue
                cx, cy = red["center_global"]
                pyautogui.click(cx, cy)
                time.sleep(0.35)
                pyautogui.moveTo(wx + 30, wy + wh - 60)
                time.sleep(0.25)
                vx, vy, vw, vh = visible_rect(win["rect"])
                # oracle steps
                for st in range(1, MAX_STEPS + 1):
                    if abs(target_x - x_cur) <= TOL:
                        break
                    rem = target_x - x_cur
                    d = int(min(15, max(1, round(abs(rem) / STEP))))
                    direction = "right" if rem > 0 else "left"
                    png = DATA_DIR / f"task{tid:02d}_step{st:02d}.png"
                    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
                    shot.save(png)
                    key = "right" if direction == "right" else "left"
                    for _ in range(d):
                        pyautogui.press(key)
                        time.sleep(0.08)
                    time.sleep(0.3)
                    pyautogui.hotkey("ctrl", "s")
                    time.sleep(0.9)
                    rp = parse_rect(svg)
                    x_after = rp.get("x") if rp.get("ok") else None
                    exp_dx = (1 if direction == "right" else -1) * STEP * d
                    dx_actual = round(x_after - x_cur, 4) if x_after is not None else None
                    step_row = {"step": st, "action_dir": direction, "action_d": d,
                                "expected_dx": exp_dx, "x_before": x_cur, "x_after": x_after,
                                "dx_actual": dx_actual,
                                "dx_exact": bool(dx_actual is not None and abs(dx_actual - exp_dx) <= 0.01),
                                "png": str(png.relative_to(ROOT)).replace("\\", "/")}
                    row["steps"].append(step_row)
                    row["pngs"].append(step_row["png"])
                    if x_after is None:
                        row["error"] = "parse_failed_after_step"
                        break
                    x_cur = x_after
                    if abs(target_x - x_cur) <= TOL:
                        break
                row["final_x"] = x_cur
                row["final_err"] = round(abs(target_x - x_cur), 4)
                row["reached"] = bool(abs(target_x - x_cur) <= TOL)
                dx_ok = all(s["dx_exact"] for s in row["steps"]) and len(row["steps"]) > 0
                row["valid"] = bool(reset_ok and row["reached"] and dx_ok and row["error"] is None)
            except Exception as e:
                row["error"] = repr(e)
            finally:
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
                row["remaining_pids"] = [pid for pid in kill_pids if psutil.pid_exists(pid)]
                leftover_all.update(row["remaining_pids"])
            task_rows.append(row)
            print(f"[task {tid:02d}/30] start={start_x} target={target_x} steps={len(row['steps'])} "
                  f"final={row['final_x']} err={row['final_err']} reached={row['reached']} valid={row['valid']} "
                  f"err={row['error']} rem={row['remaining_pids']}", flush=True)
    finally:
        qg_restored = False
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
    n_valid = sum(1 for r in task_rows if r["valid"])
    total_steps = sum(len(r["steps"]) for r in task_rows)
    all_dx_exact = all(s["dx_exact"] for r in task_rows for s in r["steps"])
    no_leftover = len(leftover_all) == 0
    if n_valid >= 27 and all_dx_exact and resets_ok == N_TASKS and no_leftover:
        verdict = "collected-ok"
    elif n_valid >= 22 and resets_ok == N_TASKS and no_leftover:
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {"n": len(task_rows), "valid_trajs": n_valid, "total_steps": total_steps,
               "all_dx_exact": bool(all_dx_exact), "resets_ok": resets_ok,
               "remaining_pids": sorted(leftover_all), "verdict": verdict}
    manifest = {"seed": SEED, "step_per_key": STEP, "tol": TOL, "img_wh": [IMG_W, IMG_H],
                "qgis_minimized": qg_min, "qgis_restored": qg_restored,
                "tasks": task_rows, "summary": summary}
    (DATA_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok",
           "meta": {"note": "M369 Sprint 2 Inkscape object-position trajectory collection (30 tasks, real GUI); "
                            "1 collection session, 0 training; screenshots saved 196x124 RGB under "
                            "artifacts/computer_use/m5v/sprint2_inkscape_arrow/",
                   "seconds": round(time.time() - t_all, 1), "exe": str(EXE),
                   "data_dir": str(DATA_DIR.relative_to(ROOT)).replace("\\", "/")},
           "summary": summary, "tasks": task_rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
