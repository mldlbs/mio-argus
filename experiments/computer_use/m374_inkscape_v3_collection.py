"""M374: Inkscape v3 collection - central-crop red component detection + selection verification (392x248).

Prereg: results/paper/M374_PREREG.md
Fixes M373 failure: red component search restricted to central crop (8%-92% x, 8%-88% y) avoiding UI red
elements; selection verified by Right1+Ctrl+S (+2) then Left1+Ctrl+S (back to start) with up to 2 retries;
if not selected marks task invalid without 8 wasted steps. 30 tasks seed8 excluding M369/M371/M373 pairs.
Saves 392x248 RGB PNGs to artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3/ + manifest.
1 collection session (cap null), 0 training.
"""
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

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import find_window_for_pids, descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import parse_rect, find_qgis_window  # noqa: E402

OUT = ROOT / "results/computer_use/m374_inkscape_v3_collection.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3"
STATE = ROOT / "results/paper/AUTONOMY_STATE.json"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
QGIS_PID = 7508
STEP = 2.0
TOL = 2.0
N_TASKS = 30
MAX_STEPS = 8
IMG_W, IMG_H = 392, 248
SEED = 8
K_CHOICES = [3, 4, 5, 6, 8, 10, 12, 15, 18, 21, 24, 25, 28, 30, 32, 35]
CROP_X0F, CROP_X1F = 0.08, 0.92
CROP_Y0F, CROP_Y1F = 0.08, 0.88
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


def existing_pairs():
    pairs = set()
    for rel in ("artifacts/computer_use/m5v/sprint2_inkscape_arrow/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v2/manifest.json"):
        mp = ROOT / rel
        if mp.exists():
            try:
                man = json.loads(mp.read_text(encoding="utf-8"))
                for t in man.get("tasks", []):
                    if t.get("start_x") is not None and t.get("target_x") is not None:
                        pairs.add((float(t["start_x"]), float(t["target_x"])))
            except Exception:
                pass
    # M371 eval pairs seed 4242
    rng = random.Random(4242)
    seen = set()
    ev = []
    attempts = 0
    while len(ev) < 10 and attempts < 5000:
        attempts += 1
        start = rng.randint(16, 196)
        k = rng.choice([6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]) * rng.choice([-1, 1])
        target = start + 2 * k
        if not (10 <= target <= 210):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in pairs:
            continue
        seen.add(pair)
        ev.append(pair)
    pairs.update(ev)
    return pairs


def build_tasks():
    existing = existing_pairs()
    rng = random.Random(SEED)
    tasks = []
    seen = set()
    attempts = 0
    while len(tasks) < N_TASKS and attempts < 5000:
        attempts += 1
        start = rng.randint(12, 198)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + 2 * k
        if not (6 <= target <= 214):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in existing:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks


def central_red_component(win_rect):
    """Find largest red connected component within central crop of visible window; returns dict or None."""
    vx, vy, vw, vh = visible_rect(win_rect)
    if vw < 100 or vh < 100:
        return None, {"error": "offscreen", "visible_rect": [vx, vy, vw, vh]}
    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
    arr = np.asarray(shot)
    x0, x1 = int(vw * CROP_X0F), int(vw * CROP_X1F)
    y0, y1 = int(vh * CROP_Y0F), int(vh * CROP_Y1F)
    sub = arr[y0:y1, x0:x1]
    mask = (sub[:, :, 0] > 150) & (sub[:, :, 1] < 90) & (sub[:, :, 2] < 90)
    total_sub = int(mask.sum())
    info = {"window_rect": [vx, vy, vw, vh], "crop_local": [x0, y0, x1 - x0, y1 - y0],
            "red_pixels_crop": total_sub}
    if total_sub < 500:
        return None, info
    labels = None
    try:
        from scipy import ndimage
        labels, n = ndimage.label(mask, structure=np.ones((3, 3), dtype=int))
    except Exception:
        labels = None
    if labels is not None:
        sizes = np.bincount(labels.ravel())
        if len(sizes) > 1:
            sizes[0] = 0
            idx = int(sizes.argmax())
            comp = (labels == idx)
            area = int(sizes[idx])
        else:
            comp = mask
            area = total_sub
        ys, xs = np.where(comp)
    else:
        ds = 4
        m = mask[::ds, ::ds]
        H, W = m.shape
        visited = np.zeros_like(m, dtype=bool)
        best = []
        for yy in range(H):
            for xx in range(W):
                if m[yy, xx] and not visited[yy, xx]:
                    stack = [(yy, xx)]
                    visited[yy, xx] = True
                    pts = []
                    while stack:
                        cy, cx = stack.pop()
                        pts.append((cy, cx))
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                ny, nx = cy + dy, cx + dx
                                if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not visited[ny, nx]:
                                    visited[ny, nx] = True
                                    stack.append((ny, nx))
                    if len(pts) > len(best):
                        best = pts
        if not best:
            return None, info
        ys = np.array([p[0] for p in best]) * ds + ds // 2
        xs = np.array([p[1] for p in best]) * ds + ds // 2
        area = int(len(best) * ds * ds)
    if area < 5000 or len(xs) == 0:
        info["largest_area"] = int(area)
        return None, info
    bxs, bys = int(xs.min()), int(ys.min())
    cx = int(round(float(xs.mean())))
    cy = int(round(float(ys.mean())))
    info.update({"largest_area": int(area),
                 "bbox_crop": [bxs, bys, int(xs.max()) - bxs + 1, int(ys.max()) - bys + 1],
                 "center_in_crop": [cx, cy],
                 "center_global": [vx + x0 + cx, vy + y0 + cy]})
    return info, info


def main():
    t_all = time.time()
    ok, msg = budget_allows()
    print(f"[budget] {msg}", flush=True)
    if not ok:
        res = {"status": "deferred_budget_cap", "message": msg,
               "meta": {"note": "M374 collection deferred: daily collection cap reached; no GUI action taken",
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
    qg_restored = False
    try:
        for spec in tasks:
            tid = spec["task"]
            start_x, target_x = float(spec["start_x"]), float(spec["target_x"])
            svg = SCRATCH / f"m374_task{tid:02d}.svg"
            svg.write_text(SVG_TMPL.format(x=int(round(start_x))), encoding="utf-8")
            r0 = parse_rect(svg)
            reset_ok = bool(r0.get("ok") and r0.get("x") == start_x)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_x": start_x, "target_x": target_x,
                   "reset_ok": reset_ok, "window_rect": None, "red": {},
                   "selection": {"attempts": 0, "selected": False, "back_ok": False},
                   "steps": [], "final_x": None, "final_err": None,
                   "reached": False, "valid": False, "error": None}
            proc = subprocess.Popen([str(EXE), str(svg)])
            own_pid = proc.pid
            win = None
            x_cur = start_x
            try:
                time.sleep(1.3)
                pids = {own_pid} | descendants(own_pid)
                win = find_window_for_pids(pids, timeout=8.0)
                time.sleep(1.0)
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
                row["window_rect"] = win.get("rect")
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
                vx, vy, vw, vh = visible_rect(win["rect"])
                pyautogui.click(vx + 120, vy + vh // 2)
                time.sleep(0.25)
                pyautogui.press("5")
                time.sleep(0.55)
                # selection with verification and retries
                selected = False
                red_used = {}
                for attempt in range(1, 4):
                    row["selection"]["attempts"] = attempt
                    info = None
                    for _ in range(4):
                        info, _ = central_red_component(win["rect"])
                        if info is not None:
                            break
                        time.sleep(0.6)
                    if info is None:
                        row["red"] = {"failed": True, "attempt": attempt}
                        continue
                    red_used = {"largest_area": info.get("largest_area"), "bbox_crop": info.get("bbox_crop"),
                                "center_in_crop": info.get("center_in_crop"),
                                "center_global": info.get("center_global"),
                                "crop_local": info.get("crop_local"), "attempt": attempt}
                    cx, cy = info["center_global"]
                    pyautogui.click(cx, cy)
                    time.sleep(0.3)
                    pyautogui.moveTo(vx + 30, vy + vh - 60)
                    time.sleep(0.2)
                    # verify selection: Right 1 -> Ctrl+S -> parse x
                    pyautogui.press("right")
                    time.sleep(0.25)
                    pyautogui.hotkey("ctrl", "s")
                    time.sleep(0.9)
                    rp = parse_rect(svg)
                    x_test = rp.get("x") if rp.get("ok") else None
                    if x_test is not None and abs((x_test - start_x) - STEP) <= 0.01:
                        # revert Left 1 -> Ctrl+S -> verify back start
                        pyautogui.press("left")
                        time.sleep(0.25)
                        pyautogui.hotkey("ctrl", "s")
                        time.sleep(0.9)
                        rb = parse_rect(svg)
                        x_back = rb.get("x") if rb.get("ok") else None
                        if x_back is not None and abs(x_back - start_x) <= 0.01:
                            selected = True
                            row["selection"]["back_ok"] = True
                        else:
                            row["selection"]["x_back"] = x_back
                    else:
                        row["selection"]["x_test"] = x_test
                    if selected:
                        break
                row["red"] = red_used
                row["selection"]["selected"] = selected
                if not selected:
                    row["error"] = "selection_failed"
                    task_rows.append(row)
                    continue
                x_cur = start_x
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
            print(f"[task {tid:02d}/30] start={start_x} target={target_x} sel_att={row['selection']['attempts']} "
                  f"sel={row['selection']['selected']} steps={len(row['steps'])} final={row['final_x']} "
                  f"err={row['final_err']} valid={row['valid']} red_area={row['red'].get('largest_area')} "
                  f"err={row['error']} rem={row['remaining_pids']}", flush=True)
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
                "viewport_protocol": "click blank canvas then press '5' (Zoom Page) each task",
                "red_detection": "central crop x8%-92% y8%-88%, 8-connected largest, area>=5000",
                "selection_check": "Right1+CtrlS expect +2 then Left1+CtrlS back start; retries up to 3",
                "qgis_minimized": qg_min, "qgis_restored": qg_restored,
                "tasks": task_rows, "summary": summary}
    (DATA_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok",
           "meta": {"note": "M374 Inkscape v3 collection (30 tasks seed8; central crop red detection + selection "
                            "verification; 392x248 PNGs); 1 collection session, 0 training",
                    "seconds": round(time.time() - t_all, 1), "exe": str(EXE),
                    "data_dir": str(DATA_DIR.relative_to(ROOT)).replace("\\", "/")},
           "summary": summary, "tasks": task_rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
