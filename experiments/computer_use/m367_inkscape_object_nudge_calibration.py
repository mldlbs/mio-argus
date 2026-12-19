"""M367: Sprint 2 pixel reversible calibration - Inkscape click red rect -> arrow nudge -> Ctrl+S -> SVG rect@x verifier.

Prereg: results/paper/M367_PREREG.md
Launches Inkscape with temp copy m367_work.svg, locates red rect by screenshot color, clicks its center,
presses Right arrow x10, Ctrl+S, parses SVG probe_rect@x; then Left x10, Ctrl+S, checks return to baseline.
Kills only own pid/children. 0 training, 0 collection. Blocking-instrument for Sprint 2.
"""
import json
import shutil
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

OUT = ROOT / "results/computer_use/m367_inkscape_object_nudge_calibration.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
BASE_SVG = SCRATCH / "m365_probe.svg"
WORK_SVG = SCRATCH / "m367_work.svg"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
SCREEN_W, SCREEN_H = 2560, 1440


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
            v = rect.attrib.get(name)
            try:
                return float(v)
            except Exception:
                return None
        return {"ok": True, "has_rect": True,
                "x": f("x"), "y": f("y"), "width": f("width"), "height": f("height"),
                "size": path.stat().st_size, "attrs": dict(list(rect.attrib.items())[:8])}
    except Exception as e:
        return {"ok": False, "error": repr(e)}


def find_red_bbox(win_rect):
    vx, vy, vw, vh = visible_rect(win_rect)
    if vw < 50 or vh < 50:
        return None, {"error": "offscreen", "visible_rect": [vx, vy, vw, vh]}
    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
    arr = np.asarray(shot)
    mask = (arr[:, :, 0] > 150) & (arr[:, :, 1] < 90) & (arr[:, :, 2] < 90)
    ys, xs = np.where(mask)
    info = {"visible_rect": [vx, vy, vw, vh], "red_pixels": int(len(xs))}
    if len(xs) < 500:
        return None, info
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    cx = int(round(float(xs.mean())))
    cy = int(round(float(ys.mean())))
    bbox = {"local_bbox": [x0, y0, x1 - x0 + 1, y1 - y0 + 1],
            "global_bbox": [vx + x0, vy + y0, x1 - x0 + 1, y1 - y0 + 1],
            "center_global": [vx + cx, vy + cy], "area": int((x1 - x0 + 1) * (y1 - y0 + 1))}
    info.update(bbox)
    return bbox, info


def find_qgis_window():
    found = []

    def cb(hwnd, extra):
        try:
            if not win32gui.IsWindowVisible(hwnd):
                return True
            _, wpid = win32process.GetWindowThreadProcessId(hwnd)
            if wpid != 7508:
                return True
            r = win32gui.GetWindowRect(hwnd)
            if r[2] - r[0] >= 600 and r[3] - r[1] >= 400:
                found.append((hwnd, win32gui.GetWindowText(hwnd)))
        except Exception:
            pass
        return True

    try:
        win32gui.EnumWindows(cb, None)
    except Exception:
        pass
    return found[0] if found else (None, None)


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not BASE_SVG.exists():
        raise SystemExit(f"missing base svg: {BASE_SVG}")
    base_bytes = BASE_SVG.read_bytes()
    shutil.copy2(BASE_SVG, WORK_SVG)
    r0 = parse_rect(WORK_SVG)
    qg_hwnd, qg_title = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    proc = subprocess.Popen([str(EXE), str(WORK_SVG)])
    own_pid = proc.pid
    print(f"[launch] inkscape pid={own_pid} svg={WORK_SVG}", flush=True)
    win = None
    moved = False
    move_err = None
    render = {"error": "no_window"}
    bbox = None
    red_info = {}
    r_move = r_back = None
    click_pos = None
    fg_info = {}
    try:
        time.sleep(1.5)
        pids = {own_pid} | descendants(own_pid)
        win = find_window_for_pids(pids, timeout=8.0)
        if win:
            r = win["rect"]
            vx, vy, vw, vh = visible_rect(r)
            if vw < 800 or vh < 500:
                try:
                    win32gui.ShowWindow(win["hwnd"], win32con.SW_RESTORE)
                    win32gui.MoveWindow(win["hwnd"], 80, 80, 1200, 800, True)
                    time.sleep(0.6)
                    moved = True
                except Exception as e:
                    move_err = repr(e)
        time.sleep(1.5)
        pids = {own_pid} | descendants(own_pid)
        live = find_window_for_pids(pids, timeout=2.0)
        if live is not None:
            win = live
        if not win:
            raise RuntimeError("no Inkscape window found")
        rr = safe_rect(win["hwnd"])
        if rr:
            win["rect"] = rr
        try:
            win32gui.ShowWindow(win["hwnd"], win32con.SW_RESTORE)
            win32gui.SetWindowPos(win["hwnd"], win32con.HWND_TOP, 0, 0, 0, 0,
                                  win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW)
        except Exception:
            pass
        time.sleep(0.2)
        fg_before = win32gui.GetForegroundWindow()
        wx, wy, ww, wh = win["rect"]
        for _ in range(5):
            if win32gui.GetForegroundWindow() == win["hwnd"]:
                break
            try:
                win32gui.SetForegroundWindow(win["hwnd"])
            except Exception:
                pass
            pyautogui.click(wx + ww // 2, max(6, min(wy + 14, 20)))
            time.sleep(0.4)
        fg_after = win32gui.GetForegroundWindow()
        fg_info = {"foreground_before": int(fg_before), "foreground_after": int(fg_after),
                   "window_hwnd": int(win["hwnd"]), "is_foreground": bool(fg_after == win["hwnd"])}
        print(f"[fg] {fg_info}", flush=True)
        time.sleep(0.4)
        render = render_stats(win["rect"])
        bbox, red_info = find_red_bbox(win["rect"])
        if bbox is None:
            time.sleep(1.0)
            bbox, red_info = find_red_bbox(win["rect"])
        print(f"[red] {json.dumps(red_info)[:300]}", flush=True)
        if bbox:
            click_pos = bbox["center_global"]
            pyautogui.click(click_pos[0], click_pos[1])
            time.sleep(0.4)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(0.5)
            # nudge right x10
            for _ in range(10):
                pyautogui.press("right")
                time.sleep(0.1)
            time.sleep(0.4)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(0.9)
            r_move = parse_rect(WORK_SVG)
            print(f"[after_move] {json.dumps(r_move)[:300]}", flush=True)
            # nudge left x10 back
            for _ in range(10):
                pyautogui.press("left")
                time.sleep(0.1)
            time.sleep(0.4)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(0.9)
            r_back = parse_rect(WORK_SVG)
            print(f"[after_back] {json.dumps(r_back)[:300]}", flush=True)
    except Exception as e:
        move_err = (move_err or "") + " | main_exc=" + repr(e)
    finally:
        kill_pids = {own_pid} | descendants(own_pid)
        for pid in sorted(kill_pids, reverse=True):
            try:
                psutil.Process(pid).terminate()
            except Exception:
                pass
        time.sleep(0.8)
        for pid in sorted(kill_pids, reverse=True):
            try:
                if psutil.pid_exists(pid):
                    psutil.Process(pid).kill()
            except Exception:
                pass
        time.sleep(0.6)
    remaining = [pid for pid in kill_pids if psutil.pid_exists(pid)]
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
    base_unchanged = (BASE_SVG.read_bytes() == base_bytes)
    x0 = r0.get("x") if r0.get("ok") else None
    xm = r_move.get("x") if isinstance(r_move, dict) and r_move.get("ok") else None
    xb = r_back.get("x") if isinstance(r_back, dict) and r_back.get("ok") else None
    dx_move = round(xm - x0, 4) if (x0 is not None and xm is not None) else None
    err_back = round(abs(xb - x0), 4) if (x0 is not None and xb is not None) else None
    ok = (bool(bbox) and dx_move is not None and abs(dx_move) >= 0.5 and err_back is not None
          and err_back <= 0.01 and len(remaining) == 0 and isinstance(r_back, dict) and r_back.get("ok"))
    partial = (dx_move is not None and abs(dx_move) >= 0.5 and isinstance(r_back, dict) and r_back.get("ok"))
    verdict = "calibration-ok" if ok else ("partial" if partial else "fail")
    res = {
        "status": "ok",
        "meta": {"note": "M367 Inkscape pixel click red rect -> arrow nudge -> Ctrl+S -> SVG rect@x verifier calibration; "
                         "0 training, 0 collection; blocking-instrument for Sprint 2 non-map/non-Electron pixel task",
                 "seconds": round(time.time() - t_all, 1), "exe": str(EXE),
                 "work_svg": str(WORK_SVG.relative_to(ROOT)).replace("\\", "/")},
        "window": win,
        "moved_onscreen": moved,
        "move_error": move_err,
        "render": render,
        "foreground": fg_info,
        "red_locate": red_info,
        "click_pos": click_pos,
        "rect": {"baseline": r0, "after_move_right10": r_move, "after_back_left10": r_back,
                 "dx_move": dx_move, "err_back": err_back},
        "base_svg_unchanged": base_unchanged,
        "qgis_minimized_during_probe": qg_min,
        "qgis_restored": qg_restored,
        "qgis_window": {"hwnd": qg_hwnd, "title": qg_title},
        "cleanup": {"killed_pids": sorted(kill_pids), "remaining_pids": remaining},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[rect]", json.dumps({"x0": x0, "xm": xm, "xb": xb, "dx_move": dx_move, "err_back": err_back}), flush=True)
    print("[cleanup] remaining=", remaining, "base_unchanged=", base_unchanged, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
