"""M395: explicit standardized fullscreen+'5' viewport collection v5 (30 tasks seed11, 392x248 pre PNGs).

Prereg: results/paper/M395_PREREG.md
For each task: fresh SVG; minimize QGIS by title; launch Inkscape; find main window; ensure_fullscreen
(SW_MAXIMIZE/MoveWindow visible>=2500x1350); focus_window_no_restore (no SW_RESTORE); blank click inside actual
window; press '5'; ensure_fullscreen + focus; central red component must have area in [200000,350000] (viewport
calibration; retries); click red + selection verify Right1/Left1; re-verify fullscreen before oracle; oracle <=8
steps dose=clamp(round(|rem|/2),1,15) arrow keys + Ctrl+S parse rect@x; save pre-step 392x248 PNGs; cleanup own
pid; QGIS restore. 1 collection session (cap null), 0 training.
"""
import ctypes
import json
import random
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
from PIL import Image  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import parse_rect, find_qgis_window  # noqa: E402
from m374_inkscape_v3_collection import central_red_component  # noqa: E402
from m375_inkscape_v4_collection import find_main_window  # noqa: E402
from m376_train_inkscape_pixel_policy_v2 import signed_dose, STEP, TOL  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m395_fullscreen_v5_collection.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5"
STATE = ROOT / "results/paper/AUTONOMY_STATE.json"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
QGIS_PID = 7508
SEED = 11
N_TASKS = 30
MAX_STEPS = 8
IMG_W, IMG_H = 392, 248
MIN_VIS_W, MIN_VIS_H = 2500, 1350
CAL_LO, CAL_HI = 200000, 350000
K_COLLECT = [3, 4, 5, 6, 8, 10, 12, 15, 18, 21, 24, 25, 28, 30, 32, 35]
K_EVAL = [6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]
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


def base_manifest_pairs():
    pairs = set()
    for rel in ("artifacts/computer_use/m5v/sprint2_inkscape_arrow/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v2/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_closed_loop/manifest.json"):
        mp = ROOT / rel
        if mp.exists():
            try:
                man = json.loads(mp.read_text(encoding="utf-8"))
                for t in man.get("tasks", []):
                    if t.get("start_x") is not None and t.get("target_x") is not None:
                        pairs.add((float(t["start_x"]), float(t["target_x"])))
            except Exception:
                pass
    return pairs


def gen_eval_pairs(seed, n, exclude, k_choices):
    rng = random.Random(seed)
    tasks = []
    seen = set()
    attempts = 0
    while len(tasks) < n and attempts < 5000:
        attempts += 1
        start = rng.randint(16, 196)
        k = rng.choice(k_choices) * rng.choice([-1, 1])
        target = start + 2 * k
        if not (10 <= target <= 210):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in exclude:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks


def build_tasks():
    pairs = base_manifest_pairs()
    for seed in (4242, 4243, 4244, 4245, 4246, 4247, 4248, 4249, 4250, 4251):
        ev = gen_eval_pairs(seed, 10, pairs, K_EVAL)
        pairs |= {(t["start_x"], t["target_x"]) for t in ev}
    rng = random.Random(SEED)
    tasks = []
    seen = set()
    attempts = 0
    while len(tasks) < N_TASKS and attempts < 10000:
        attempts += 1
        start = rng.randint(12, 198)
        k = rng.choice(K_COLLECT) * rng.choice([-1, 1])
        target = start + 2 * k
        if not (6 <= target <= 214):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in pairs:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks, len(pairs)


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


def take_png(path, rect):
    vx, vy, vw, vh = visible_rect(rect)
    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    shot.save(path)
    return path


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


def main():
    t_all = time.time()
    ok, msg = budget_allows()
    print(f"[budget] {msg}", flush=True)
    if not ok:
        res = {"status": "deferred_budget_cap", "message": msg,
               "meta": {"note": "M395 collection deferred: cap reached; no GUI action", "seconds": 0}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        return
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    tasks, n_prior = build_tasks()
    print(f"[tasks] n={len(tasks)} prior_pairs={n_prior}", flush=True)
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
    resets_ok = 0
    qg_restored = False
    try:
        for spec in tasks:
            tid = spec["task"]
            start_x, target_x = float(spec["start_x"]), float(spec["target_x"])
            svg = SCRATCH / f"m395_task{tid:02d}.svg"
            svg.write_text(SVG_TMPL.format(x=int(round(start_x))), encoding="utf-8")
            r0 = parse_rect(svg)
            reset_ok = bool(r0.get("ok") and r0.get("x") == start_x)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_x": start_x, "target_x": target_x, "reset_ok": reset_ok,
                   "window_rect": None, "policy_window_rect": None,
                   "viewport_calibration": {"attempts": 0, "ok": False, "red_area": None},
                   "selection": {"attempts": 0, "selected": False},
                   "steps": [], "final_x": None, "final_err": None, "reached": False,
                   "valid": False, "error": None}
            proc = subprocess.Popen([str(EXE), str(svg)])
            own_pid = proc.pid
            win = None
            x_cur = start_x
            selected = False
            try:
                pids = {own_pid} | descendants(own_pid)
                win = find_main_window(pids, timeout=12.0)
                if not win:
                    row["error"] = "main_window_not_found"
                    rows.append(row)
                    continue
                row["window_rect"] = win.get("rect")
                cal_ok = False
                for cal_attempt in range(1, 4):
                    row["viewport_calibration"]["attempts"] = cal_attempt
                    rr_full = ensure_fullscreen(win["hwnd"])
                    if not rr_full:
                        row["error"] = "window_geometry_failed"
                        break
                    win["rect"] = rr_full
                    fg = focus_window_no_restore(win["hwnd"], 4)
                    row["fg_ok"] = fg.get("fg_ok")
                    time.sleep(0.25)
                    vx, vy, vw, vh = visible_rect(win["rect"])
                    pyautogui.click(vx + 120, vy + vh // 2)
                    time.sleep(0.25)
                    pyautogui.press("5")
                    time.sleep(0.65)
                    rr_full2 = ensure_fullscreen(win["hwnd"])
                    if not rr_full2:
                        row["error"] = "window_geometry_failed"
                        break
                    win["rect"] = rr_full2
                    row["policy_window_rect"] = rr_full2
                    focus_window_no_restore(win["hwnd"], 4)
                    time.sleep(0.2)
                    info = None
                    for _ in range(3):
                        cand, _ = central_red_component(win["rect"])
                        if cand is not None:
                            info = cand
                            break
                        time.sleep(0.5)
                    area = info.get("largest_area") if info else None
                    row["viewport_calibration"]["red_area"] = area
                    row["viewport_calibration"]["center"] = info.get("center_global") if info else None
                    if area is not None and CAL_LO <= area <= CAL_HI:
                        cal_ok = True
                        break
                    time.sleep(0.4)
                row["viewport_calibration"]["ok"] = bool(cal_ok)
                if not cal_ok:
                    row["error"] = row["error"] or "viewport_calibration_failed"
                    rows.append(row)
                    continue
                vx, vy, vw, vh = visible_rect(win["rect"])
                for attempt in range(1, 4):
                    row["selection"]["attempts"] = attempt
                    focus_window_no_restore(win["hwnd"], 4)
                    time.sleep(0.2)
                    info = None
                    for _ in range(4):
                        cand, _ = central_red_component(win["rect"])
                        if cand is not None and CAL_LO <= cand.get("largest_area", 0) <= CAL_HI:
                            info = cand
                            break
                        time.sleep(0.5)
                    if info is None:
                        time.sleep(0.5)
                        continue
                    if attempt == 2 and info.get("bbox_crop"):
                        bx, by, bw, bh = info["bbox_crop"]
                        cl = info["crop_local"]
                        vx, vy, vw, vh = visible_rect(win["rect"])
                        cx = vx + cl[0] + bx + bw // 2
                        cy = vy + cl[1] + by + bh // 2
                    else:
                        cx, cy = info["center_global"]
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
                    rows.append(row)
                    continue
                rr_pol = ensure_fullscreen(win["hwnd"])
                if not rr_pol:
                    row["error"] = "window_geometry_failed"
                    rows.append(row)
                    continue
                win["rect"] = rr_pol
                row["policy_window_rect"] = rr_pol
                focus_window_no_restore(win["hwnd"], 4)
                time.sleep(0.2)
                vx, vy, vw, vh = visible_rect(win["rect"])
                x_cur = start_x
                for st in range(1, MAX_STEPS + 1):
                    if abs(target_x - x_cur) <= TOL:
                        break
                    rem = target_x - x_cur
                    d = int(min(15, max(1, round(abs(rem) / STEP))))
                    direction = "right" if rem > 0 else "left"
                    png = DATA_DIR / f"task{tid:02d}_step{st:02d}.png"
                    take_png(png, win["rect"])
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
                row["valid"] = bool(reset_ok and selected and row["reached"] and dx_ok and row["error"] is None)
            except Exception as e:
                row["error"] = repr(e)
            finally:
                rem = kill_own(own_pid)
                row["remaining_pids"] = rem
                leftover_all.update(rem)
            rows.append(row)
            print(f"[task {tid:02d}/30] cal={row['viewport_calibration']['ok']} "
                  f"red={row['viewport_calibration']['red_area']} sel_att={row['selection']['attempts']} "
                  f"sel={row['selection']['selected']} steps={len(row['steps'])} final={row['final_x']} "
                  f"err={row['final_err']} valid={row['valid']} error={row['error']}", flush=True)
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
    # gate
    png_files = sorted(DATA_DIR.glob("*.png"))
    bad_png = []
    for p in png_files:
        try:
            im = Image.open(p)
            a = np.asarray(im.convert("RGB"), dtype=np.float32)
            if im.size != (IMG_W, IMG_H) or float(a.mean(axis=2).std()) <= 1.0:
                bad_png.append(p.name)
        except Exception:
            bad_png.append(p.name)
    n_valid = sum(1 for r in rows if r["valid"])
    cal_ok_n = sum(1 for r in rows if r["viewport_calibration"]["ok"])
    all_steps = [s for r in rows for s in r["steps"]]
    all_dx_exact = all(s["dx_exact"] for s in all_steps)
    label_mismatch = 0
    for r in rows:
        for s in r["steps"]:
            rec = (1 if s["action_dir"] == "right" else -1) * int(s["action_d"])
            if abs(rec * STEP - s["expected_dx"]) > 1e-9:
                label_mismatch += 1
    pairs = [(t["start_x"], t["target_x"]) for t in tasks]
    unique_pairs = len(pairs) == len(set(pairs))
    no_leftover = len(leftover_all) == 0
    total_steps = len(all_steps)
    if (n_valid >= 27 and cal_ok_n == N_TASKS and all_dx_exact and resets_ok == N_TASKS and no_leftover
            and not bad_png and label_mismatch == 0 and unique_pairs):
        verdict = "collected-ok"
    elif ((22 <= n_valid <= 26 or 27 <= cal_ok_n <= 29) and resets_ok == N_TASKS and no_leftover and not bad_png):
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {"n": len(rows), "valid_trajs": n_valid, "total_steps": total_steps,
               "viewport_calibration_ok": cal_ok_n, "all_dx_exact": bool(all_dx_exact),
               "label_mismatches": label_mismatch, "resets_ok": resets_ok,
               "remaining_pids": sorted(leftover_all), "bad_png_count": len(bad_png),
               "unique_task_pairs": bool(unique_pairs), "qgis_minimized": qg_min,
               "qgis_restored": qg_restored, "verdict": verdict}
    manifest = {"seed": SEED, "step_per_key": STEP, "tol": TOL, "img_wh": [IMG_W, IMG_H],
                "viewport_protocol": "explicit fullscreen (visible>=2500x1350) + click blank inside window + '5' "
                                     "Zoom Page + red area calibration [200000,350000]",
                "tasks": rows, "summary": summary}
    (DATA_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok",
           "meta": {"note": "M395 explicit fullscreen+'5' viewport calibrated Inkscape v5 collection (30 tasks seed11; "
                            "392x248 PNGs); 1 collection session (cap null), 0 training",
                    "seconds": round(time.time() - t_all, 1), "exe": str(EXE),
                    "data_dir": str(DATA_DIR.relative_to(ROOT)).replace("\\", "/")},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
