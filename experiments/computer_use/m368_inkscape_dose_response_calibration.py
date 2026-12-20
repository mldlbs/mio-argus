"""M368: Sprint 2 Inkscape object-move dose-response calibration (d=1,3,6,10).

Prereg: results/paper/M368_PREREG.md
For each dose d: fresh temp SVG rect x=40 -> launch Inkscape (QGIS minimized during probe),
locate largest red connected component, click its center, Right x d, Ctrl+S, parse rect@x
(expect 40+2d); Left x d, Ctrl+S, parse x_back (expect 40). Kills only own pid/children.
0 training, 0 collection. Blocking-instrument for Sprint 2.
"""
import json
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import find_window_for_pids, descendants  # noqa: E402

OUT = ROOT / "results/computer_use/m368_inkscape_dose_response_calibration.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
QGIS_PID = 7508
DOSES = [1, 3, 6, 10]
START_X = 40.0
STEP = 2.0
SVG_TMPL = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300">
  <rect id="probe_rect" x="40" y="40" width="180" height="120" fill="#d33a3a" stroke="#222" stroke-width="4"/>
  <circle id="probe_circle" cx="280" cy="180" r="70" fill="#3366cc" stroke="#111" stroke-width="4"/>
</svg>
"""


def parse_rect(path):
    try:
        tree = ET.parse(path)
        root = tree.getroot()
        rect = None
        for el in root.iter():
            if el.tag.split("}")[-1] == "rect" and el.attrib.get("id") == "probe_rect":
                rect = el
                break
        if rect is None:
            return {"ok": True, "has_rect": False, "size": path.stat().st_size}
        def f(name):
            try:
                return float(rect.attrib.get(name))
            except Exception:
                return None
        return {"ok": True, "has_rect": True, "x": f("x"), "y": f("y"),
                "size": path.stat().st_size}
    except Exception as e:
        return {"ok": False, "error": repr(e)}


def find_qgis_window():
    found = []

    def cb(hwnd, extra):
        try:
            if not win32gui.IsWindowVisible(hwnd):
                return True
            _, wpid = win32process.GetWindowThreadProcessId(hwnd)
            title = win32gui.GetWindowText(hwnd) or ""
            if wpid != QGIS_PID and "QGIS" not in title:
                return True
            r = win32gui.GetWindowRect(hwnd)
            if r[2] - r[0] >= 600 and r[3] - r[1] >= 400:
                found.append(hwnd)
        except Exception:
            pass
        return True

    try:
        win32gui.EnumWindows(cb, None)
    except Exception:
        pass
    return found[0] if found else None


def largest_red_component(win_rect):
    vx, vy, vw, vh = visible_rect(win_rect)
    if vw < 50 or vh < 50:
        return None, {"error": "offscreen", "visible_rect": [vx, vy, vw, vh]}
    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
    arr = np.asarray(shot)
    mask = (arr[:, :, 0] > 150) & (arr[:, :, 1] < 90) & (arr[:, :, 2] < 90)
    total = int(mask.sum())
    info = {"visible_rect": [vx, vy, vw, vh], "red_pixels_total": total}
    if total < 500:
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
            area = total
        ys, xs = np.where(comp)
    else:
        # fallback: downsample 4x and BFS 8-connected
        ds = 4
        m = mask[::ds, ::ds]
        H, W = m.shape
        seen = np.zeros_like(m, dtype=bool)
        best = []
        for yy in range(H):
            for xx in range(W):
                if m[yy, xx] and not seen[yy, xx]:
                    stack = [(yy, xx)]
                    seen[yy, xx] = True
                    pts = []
                    while stack:
                        cy, cx = stack.pop()
                        pts.append((cy, cx))
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                ny, nx = cy + dy, cx + dx
                                if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not seen[ny, nx]:
                                    seen[ny, nx] = True
                                    stack.append((ny, nx))
                    if len(pts) > len(best):
                        best = pts
        if not best:
            return None, info
        by = np.array([p[0] for p in best]) * ds + ds // 2
        bx = np.array([p[1] for p in best]) * ds + ds // 2
        ys, xs = by, bx
        area = int(len(best) * ds * ds)
    if area < 5000 or len(xs) == 0:
        info["largest_area"] = int(area)
        return None, info
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    cx = int(round(float(xs.mean())))
    cy = int(round(float(ys.mean())))
    info.update({"largest_area": int(area), "bbox_local": [x0, y0, x1 - x0 + 1, y1 - y0 + 1],
                 "center_global": [vx + cx, vy + cy]})
    return info, info


def run_trial(d, qg_hwnd):
    svg = SCRATCH / f"m368_d{d}.svg"
    svg.write_text(SVG_TMPL, encoding="utf-8")
    r0 = parse_rect(svg)
    proc = subprocess.Popen([str(EXE), str(svg)])
    own_pid = proc.pid
    row = {"dose": d, "svg": str(svg.relative_to(ROOT)).replace("\\", "/"), "pid": own_pid,
           "baseline": r0, "expected_dx": round(STEP * d, 3)}
    win = None
    render = {"error": "no_window"}
    fg = {}
    red = {}
    try:
        time.sleep(1.5)
        pids = {own_pid} | descendants(own_pid)
        win = find_window_for_pids(pids, timeout=8.0)
        time.sleep(0.8)
        pids = {own_pid} | descendants(own_pid)
        live = find_window_for_pids(pids, timeout=2.0)
        if live is not None:
            win = live
        if not win:
            row["error"] = "no_window"
            return row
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
            time.sleep(0.35)
        fg = {"before_focus_hwnd": int(win32gui.GetForegroundWindow()), "window_hwnd": int(win["hwnd"])}
        time.sleep(0.4)
        render = render_stats(win["rect"])
        red = {}
        for attempt in range(3):
            info, _ = largest_red_component(win["rect"])
            if info is not None:
                red = info
                break
            red = {"attempt": attempt, "failed": True}
            time.sleep(1.0)
        row.update({"window": win, "render": render, "fg": fg, "red": red})
        if not red or "center_global" not in red:
            row["error"] = "red_component_not_found"
            return row
        cx, cy = red["center_global"]
        pyautogui.click(cx, cy)
        time.sleep(0.35)
        for _ in range(d):
            pyautogui.press("right")
            time.sleep(0.1)
        time.sleep(0.35)
        pyautogui.hotkey("ctrl", "s")
        time.sleep(0.9)
        rm = parse_rect(svg)
        for _ in range(d):
            pyautogui.press("left")
            time.sleep(0.1)
        time.sleep(0.35)
        pyautogui.hotkey("ctrl", "s")
        time.sleep(0.9)
        rb = parse_rect(svg)
        xm = rm.get("x") if rm.get("ok") else None
        xb = rb.get("x") if rb.get("ok") else None
        row.update({"after_move": rm, "after_back": rb,
                    "x_move": xm, "x_back": xb,
                    "dx": round(xm - START_X, 4) if xm is not None else None,
                    "err_move": round(abs((xm - START_X) - STEP * d), 4) if xm is not None else None,
                    "err_back": round(abs(xb - START_X), 4) if xb is not None else None})
        return row
    except Exception as e:
        row["error"] = repr(e)
        return row
    finally:
        kill_pids = {own_pid} | descendants(own_pid)
        for pid in sorted(kill_pids, reverse=True):
            try:
                psutil.Process(pid).terminate()
            except Exception:
                pass
        time.sleep(0.6)
        for pid in sorted(kill_pids, reverse=True):
            try:
                if psutil.pid_exists(pid):
                    psutil.Process(pid).kill()
            except Exception:
                pass
        time.sleep(0.4)
        row["killed_pids"] = sorted(kill_pids)
        row["remaining_pids"] = [pid for pid in kill_pids if psutil.pid_exists(pid)]


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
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
    qg_restored = False
    try:
        for d in DOSES:
            row = run_trial(d, qg_hwnd)
            rows.append(row)
            print(f"[dose {d}] dx={row.get('dx')} (exp {2*d}) err_move={row.get('err_move')} "
                  f"x_back={row.get('x_back')} err_back={row.get('err_back')} err={row.get('error')}", flush=True)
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
    ok_rows = [r for r in rows
               if r.get("dx") is not None and abs(r["dx"] - 2 * r["dose"]) <= 0.01
               and r.get("x_back") is not None and abs(r["x_back"] - START_X) <= 0.01
               and isinstance(r.get("red"), dict) and r["red"].get("largest_area", 0) >= 5000
               and not r.get("remaining_pids")]
    n_ok = len(ok_rows)
    verdict = "calibration-ok" if n_ok == len(DOSES) else ("partial" if n_ok == len(DOSES) - 1 else "fail")
    remaining_all = sorted({pid for r in rows for pid in r.get("remaining_pids", [])})
    res = {
        "status": "ok",
        "meta": {"note": "M368 Inkscape object-move dose-response calibration d=1,3,6,10; largest red connected "
                         "component click -> Right x d -> Ctrl+S -> SVG rect@x -> Left x d -> Ctrl+S; 0 training, "
                         "0 collection; blocking-instrument for Sprint 2",
                 "seconds": round(time.time() - t_all, 1), "doses": DOSES, "start_x": START_X, "step_per_key": STEP,
                 "qgis_minimized_during_calibration": qg_min, "qgis_restored": qg_restored,
                 "qgis_window_hwnd": qg_hwnd},
        "rows": rows,
        "summary": {"n_doses": len(DOSES), "n_ok": n_ok, "remaining_pids": remaining_all,
                    "verdict": verdict},
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
