"""M366: Sprint 2 pixel reversible task calibration - Inkscape zoom action -> Ctrl+S -> SVG namedview zoom verifier.

Prereg: results/paper/M366_PREREG.md
Uses temp copy m366_work.svg under artifacts/computer_use/m5v/inkscape_scratch/, launches Inkscape,
moves window on-screen, sends Ctrl+S + Ctrl+wheel zoom (fallback '+' key), saves, parses SVG
namedview inkscape:zoom/cx/cy, reverses zoom and verifies return to baseline. Kills only own pid/children.
0 training, 0 collection. Blocking-instrument for Sprint 2.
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

import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

OUT = ROOT / "results/computer_use/m366_inkscape_zoom_calibration.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
BASE_SVG = SCRATCH / "m365_probe.svg"
WORK_SVG = SCRATCH / "m366_work.svg"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")

# reuse render_stats / walk_named from M365 (no side effects on import)
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m365_inkscape_doc_window_probe import render_stats, walk_named, visible_rect, safe_rect  # noqa: E402


def descendants(pid):
    try:
        return set(c.pid for c in psutil.Process(pid).children(recursive=True))
    except Exception:
        return set()


def find_window_for_pids(pids, timeout=8.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        found = []

        def cb(hwnd, extra):
            try:
                if not win32gui.IsWindowVisible(hwnd):
                    return True
                _, wpid = win32process.GetWindowThreadProcessId(hwnd)
                if wpid not in pids:
                    return True
                r = win32gui.GetWindowRect(hwnd)
                w, h = r[2] - r[0], r[3] - r[1]
                if w < 250 or h < 150:
                    return True
                title = win32gui.GetWindowText(hwnd) or ""
                cls = win32gui.GetClassName(hwnd) or ""
                found.append((w * h, hwnd, wpid, title, cls, [int(r[0]), int(r[1]), int(w), int(h)]))
            except Exception:
                pass
            return True

        try:
            win32gui.EnumWindows(cb, None)
        except Exception:
            found = []
        if found:
            found.sort(reverse=True)
            _, hwnd, wpid, title, cls, rect = found[0]
            return {"hwnd": hwnd, "pid": wpid, "title": title, "class": cls, "rect": rect,
                    "wait_s": round(time.time() - t0, 2)}
        time.sleep(0.25)
    return None


def parse_namedview(path):
    try:
        tree = ET.parse(path)
        root = tree.getroot()
        nv = None
        for el in root.iter():
            if el.tag.split("}")[-1] == "namedview":
                nv = el
                break
        if nv is None:
            return {"ok": True, "has_namedview": False, "zoom": None, "cx": None, "cy": None,
                    "attrs": {}, "size": path.stat().st_size}
        attrs = {}
        for k, v in nv.attrib.items():
            lk = k.split("}")[-1]
            if lk in ("zoom", "cx", "cy", "window-width", "window-height", "window-x", "window-y",
                      "inkscape:zoom", "inkscape:cx", "inkscape:cy", "current-layer", "pageopacity"):
                attrs[lk] = v
        zoom = nv.attrib.get("{http://www.inkscape.org/namespaces/inkscape}zoom")
        cx = nv.attrib.get("{http://www.inkscape.org/namespaces/inkscape}cx")
        cy = nv.attrib.get("{http://www.inkscape.org/namespaces/inkscape}cy")
        if zoom is None:
            zoom = nv.attrib.get("inkscape:zoom")
        if cx is None:
            cx = nv.attrib.get("inkscape:cx")
        if cy is None:
            cy = nv.attrib.get("inkscape:cy")
        return {"ok": True, "has_namedview": True,
                "zoom": float(zoom) if zoom not in (None, "") else None,
                "cx": float(cx) if cx not in (None, "") else None,
                "cy": float(cy) if cy not in (None, "") else None,
                "attrs": attrs, "size": path.stat().st_size}
    except Exception as e:
        return {"ok": False, "error": repr(e)}


def apply_zoom(hwnd, mode, clicks=3):
    try:
        win32gui.SetForegroundWindow(hwnd)
    except Exception:
        pass
    time.sleep(0.2)
    r = safe_rect(hwnd)
    wx, wy, ww, wh = r
    cx = wx + ww // 2 + 40
    cy = wy + wh // 2 - 40
    pyautogui.moveTo(cx, cy)
    if mode == "wheel_up":
        pyautogui.keyDown("ctrl")
        pyautogui.scroll(clicks, x=cx, y=cy)
        pyautogui.keyUp("ctrl")
    elif mode == "wheel_down":
        pyautogui.keyDown("ctrl")
        pyautogui.scroll(-clicks, x=cx, y=cy)
        pyautogui.keyUp("ctrl")
    elif mode == "key_plus":
        for _ in range(clicks):
            pyautogui.press("+")
            time.sleep(0.12)
    elif mode == "key_minus":
        for _ in range(clicks):
            pyautogui.press("-")
            time.sleep(0.12)
    time.sleep(0.5)
    return {"mode": mode, "clicks": clicks, "at": [cx, cy]}


def save_and_parse(hwnd, path, wait_save=0.8):
    try:
        win32gui.SetForegroundWindow(hwnd)
    except Exception:
        pass
    time.sleep(0.15)
    pyautogui.hotkey("ctrl", "s")
    time.sleep(wait_save)
    return parse_namedview(path)


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not BASE_SVG.exists():
        raise SystemExit(f"missing base svg: {BASE_SVG}")
    base_bytes = BASE_SVG.read_bytes()
    shutil.copy2(BASE_SVG, WORK_SVG)
    proc = subprocess.Popen([str(EXE), str(WORK_SVG)])
    own_pid = proc.pid
    print(f"[launch] inkscape pid={own_pid} svg={WORK_SVG}", flush=True)
    win = None
    moved = False
    move_err = None
    steps = []
    render = {"error": "no_window"}
    nv0 = nvA = nvA2 = nvB = None
    cal_path = None
    try:
        time.sleep(1.5)
        pids = {own_pid} | descendants(own_pid)
        win = find_window_for_pids(pids, timeout=8.0)
        if win:
            r = win["rect"]
            vx, vy, vw, vh = visible_rect(r)
            if vw < 800 or vh < 500 or r[0] < 0 or r[1] < 0:
                try:
                    win32gui.ShowWindow(win["hwnd"], win32con.SW_RESTORE)
                    win32gui.MoveWindow(win["hwnd"], 80, 80, 1200, 800, True)
                    time.sleep(0.6)
                    try:
                        win32gui.SetForegroundWindow(win["hwnd"])
                    except Exception:
                        pass
                    time.sleep(1.0)
                    moved = True
                except Exception as e:
                    move_err = repr(e)
        time.sleep(1.2)
        pids = {own_pid} | descendants(own_pid)
        live = find_window_for_pids(pids, timeout=2.0)
        if live is not None:
            win = live
        if win:
            rr = safe_rect(win["hwnd"])
            if rr:
                win["rect"] = rr
            render = render_stats(win["rect"])
            # focus blank canvas click near right-lower blank area inside window
            wx, wy, ww, wh = win["rect"]
            try:
                win32gui.SetForegroundWindow(win["hwnd"])
            except Exception:
                pass
            time.sleep(0.2)
            pyautogui.click(wx + ww - 120, wy + wh - 90)
            time.sleep(0.3)
            nv0 = save_and_parse(win["hwnd"], WORK_SVG)
            print(f"[baseline] {json.dumps(nv0)[:400]}", flush=True)
            # Action A: Ctrl+wheel up 3
            act_a = apply_zoom(win["hwnd"], "wheel_up", 3)
            nvA = save_and_parse(win["hwnd"], WORK_SVG)
            used_mode = "wheel_up"
            fb_a = None
            z0 = nv0.get("zoom") if nv0 and nv0.get("ok") else None
            zA = nvA.get("zoom") if nvA and nvA.get("ok") else None
            rel_a = (abs(zA - z0) / z0) if (z0 and zA) else 0.0
            if rel_a < 0.01:
                fb_a = apply_zoom(win["hwnd"], "key_plus", 3)
                nvA2 = save_and_parse(win["hwnd"], WORK_SVG)
                used_mode = "key_plus"
                zA = nvA2.get("zoom") if nvA2 and nvA2.get("ok") else zA
            # Action B: reverse same mode
            if used_mode == "wheel_up":
                act_b = apply_zoom(win["hwnd"], "wheel_down", 3)
            else:
                act_b = apply_zoom(win["hwnd"], "key_minus", 3)
            nvB = save_and_parse(win["hwnd"], WORK_SVG)
            steps = [{"step": "baseline_save", "namedview": nv0}, {"step": "action_A", "action": act_a,
                      "namedview": nvA, "fallback": fb_a, "fallback_namedview": nvA2, "used_mode": used_mode},
                     {"step": "action_B_reverse", "action": act_b, "namedview": nvB}]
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
    base_unchanged = (BASE_SVG.read_bytes() == base_bytes)
    z0 = nv0.get("zoom") if isinstance(nv0, dict) and nv0.get("ok") else None
    zA = None
    for cand in (nvA2, nvA):
        if isinstance(cand, dict) and cand.get("ok") and cand.get("zoom") is not None:
            zA = cand["zoom"]
            break
    zB = nvB.get("zoom") if isinstance(nvB, dict) and nvB.get("ok") else None
    rel_a = (abs(zA - z0) / z0) if (z0 and zA is not None) else 0.0
    rel_b_back = (abs(zB - z0) / z0) if (z0 and zB is not None) else None
    svg_ok = bool(isinstance(nvB, dict) and nvB.get("ok"))
    ok = (svg_ok and rel_a >= 0.05 and rel_b_back is not None and rel_b_back <= 0.02 and len(remaining) == 0)
    partial = (svg_ok and rel_a >= 0.05)
    verdict = "calibration-ok" if ok else ("partial" if partial else "fail")
    res = {
        "status": "ok",
        "meta": {"note": "M366 Inkscape pixel zoom -> Ctrl+S -> SVG namedview zoom calibration; 0 training, 0 collection; "
                         "blocking-instrument for Sprint 2 non-map/non-Electron pixel task",
                 "seconds": round(time.time() - t_all, 1), "exe": str(EXE),
                 "work_svg": str(WORK_SVG.relative_to(ROOT)).replace("\\", "/")},
        "window": win,
        "moved_onscreen": moved,
        "move_error": move_err,
        "render": render,
        "steps": steps,
        "zoom": {"baseline": z0, "after_action_A": zA, "after_action_B": zB,
                 "rel_change_A": round(rel_a, 5) if z0 else None,
                 "rel_back_B": round(rel_b_back, 5) if rel_b_back is not None else None},
        "base_svg_unchanged": base_unchanged,
        "cleanup": {"killed_pids": sorted(kill_pids), "remaining_pids": remaining},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[zoom]", json.dumps(res["zoom"]), flush=True)
    print("[cleanup] remaining=", remaining, "base_unchanged=", base_unchanged, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
