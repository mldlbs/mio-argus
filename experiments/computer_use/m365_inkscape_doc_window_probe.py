"""M365: Sprint 2 non-map/non-Electron startup - Inkscape temp SVG document window calibration.

Prereg: results/paper/M365_PREREG.md
Generates temp SVG under artifacts/computer_use/m5v/inkscape_scratch/, launches Inkscape with it,
finds new-pid doc window (win32gui), moves on-screen if offscreen, captures render stats + UIA names,
verifies inkscape --query-all CLI, kills only own pid/children, checks no leftovers.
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

OUT = ROOT / "results/computer_use/m365_inkscape_doc_window_probe.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
SVG = SCRATCH / "m365_probe.svg"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
COM = Path(r"C:\Program Files\Inkscape\bin\inkscape.com")
SCREEN_W, SCREEN_H = 2560, 1440
SVG_TEXT = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300">
  <rect id="probe_rect" x="40" y="40" width="180" height="120" fill="#d33a3a" stroke="#222" stroke-width="4"/>
  <circle id="probe_circle" cx="280" cy="180" r="70" fill="#3366cc" stroke="#111" stroke-width="4"/>
</svg>
"""


def descendants(pid):
    try:
        return set(c.pid for c in psutil.Process(pid).children(recursive=True))
    except Exception:
        return set()


def find_window_for_pids(pids, timeout=8.0, min_w=250, min_h=150):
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
                if w < min_w or h < min_h:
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


def safe_rect(hwnd):
    try:
        if not hwnd or not win32gui.IsWindow(hwnd):
            return None
        r = win32gui.GetWindowRect(hwnd)
        return [int(r[0]), int(r[1]), int(r[2] - r[0]), int(r[3] - r[1])]
    except Exception:
        return None


def visible_rect(rect):
    x, y, w, h = rect
    sx1, sy1 = max(0, x), max(0, y)
    sx2, sy2 = min(SCREEN_W, x + w), min(SCREEN_H, y + h)
    return [sx1, sy1, max(0, sx2 - sx1), max(0, sy2 - sy1)]


def render_stats(rect):
    try:
        vx, vy, vw, vh = visible_rect(rect)
        if vw < 20 or vh < 20:
            return {"error": "offscreen", "visible_rect": [vx, vy, vw, vh]}
        shot = np.asarray(pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB"), dtype=np.float32)
        gray = shot.mean(axis=2)
        q = (shot // 8).astype(np.uint8)
        return {"visible_rect": [vx, vy, vw, vh], "mean_gray": round(float(gray.mean()), 2),
                "std_gray": round(float(gray.std()), 2),
                "quantized_unique_colors": int(len(np.unique(q.reshape(-1, 3), axis=0)))}
    except Exception as e:
        return {"error": str(e)}


def walk_named(hwnd, max_level=2, budget=3.0):
    t0 = time.time()
    named, total = [], 0
    try:
        from pywinauto import Desktop
        w = Desktop(backend="uia").window(handle=hwnd)
    except Exception as e:
        return 0, [], 0, str(e)
    stack = [(w, 0)]
    while stack and (time.time() - t0) < budget:
        node, depth = stack.pop(0)
        try:
            kids = node.children()
        except Exception:
            kids = []
        total += len(kids)
        for k in kids:
            if (time.time() - t0) > budget:
                break
            try:
                t = (k.window_text() or "").strip()
                ct = k.element_info.control_type or ""
            except Exception:
                t, ct = "", ""
            if t:
                named.append({"text": t[:40], "control_type": ct, "depth": depth + 1})
            if depth + 1 < max_level and len(named) < 80:
                stack.append((k, depth + 1))
    return len(named), named[:18], total, None


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    SVG.write_text(SVG_TEXT, encoding="utf-8")
    tree = ET.parse(SVG)
    root = tree.getroot()
    objs = [el.tag.split("}")[-1] for el in root.iter() if el.tag.split("}")[-1] in ("rect", "circle")]
    svg_parse = {"ok": True, "objects": objs, "n_objects": len(objs)}

    proc = subprocess.Popen([str(EXE), str(SVG)])
    own_pid = proc.pid
    print(f"[launch] inkscape pid={own_pid} svg={SVG}", flush=True)
    time.sleep(1.2)
    pids = {own_pid} | descendants(own_pid)
    win = None
    moved = False
    move_err = None
    render = {"error": "no_window"}
    uia_n, uia_named, uia_total, uia_err = 0, [], 0, "no_window"
    cli = {"returncode": None, "lines": 0, "head": [], "error": None}
    kill_pids = {own_pid}
    alive_early = None
    try:
        time.sleep(1.5)
        alive_early = proc.poll()
        pids = {own_pid} | descendants(own_pid)
        win = find_window_for_pids(pids, timeout=8.0)
        if win:
            r = win["rect"]
            vx, vy, vw, vh = visible_rect(r)
            needs_move = vw < 800 or vh < 500 or r[0] < 0 or r[1] < 0
            if needs_move:
                try:
                    win32gui.ShowWindow(win["hwnd"], win32con.SW_RESTORE)
                    win32gui.MoveWindow(win["hwnd"], 80, 80, 1200, 800, True)
                    time.sleep(0.5)
                    try:
                        win32gui.SetForegroundWindow(win["hwnd"])
                    except Exception:
                        pass
                    time.sleep(1.0)
                    nr = safe_rect(win["hwnd"])
                    if nr:
                        win["rect_after_move"] = nr
                        win["rect"] = nr
                    moved = True
                except Exception as e:
                    move_err = repr(e)
        time.sleep(2.5)
        # re-snapshot pids + pick live largest window (handles transient splash windows)
        pids = {own_pid} | descendants(own_pid)
        live = find_window_for_pids(pids, timeout=2.0)
        if live is not None:
            win2 = live
        elif win and safe_rect(win.get("hwnd")):
            win2 = win
        else:
            win2 = None
        if win2:
            rr = safe_rect(win2["hwnd"])
            if rr:
                win2["rect"] = rr
            render = render_stats(win2["rect"])
            uia_n, uia_named, uia_total, uia_err = walk_named(win2["hwnd"])
        else:
            win2 = win
    except Exception as e:
        win2 = win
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

    try:
        cp = subprocess.run([str(COM), "--query-all", str(SVG)], capture_output=True, text=True, timeout=15)
        lines = [ln for ln in cp.stdout.splitlines() if ln.strip()]
        cli = {"returncode": cp.returncode, "lines": len(lines), "head": lines[:6],
               "stderr": cp.stderr[:300]}
    except Exception as e:
        cli["error"] = repr(e)

    vr = render.get("visible_rect", [0, 0, 0, 0]) if isinstance(render, dict) else [0, 0, 0, 0]
    ok = (bool(win2) and vr[2] >= 800 and vr[3] >= 500 and render.get("std_gray", 0) >= 5
          and render.get("quantized_unique_colors", 0) >= 20 and svg_parse["n_objects"] >= 2
          and cli.get("returncode") == 0 and cli.get("lines", 0) > 0 and len(remaining) == 0)
    partial = (render.get("std_gray", 0) >= 5 and render.get("quantized_unique_colors", 0) >= 20)
    verdict = "open-render-ok" if ok else ("partial" if partial else "fail")
    res = {
        "status": "ok",
        "meta": {"note": "M365 Sprint 2 Inkscape temp SVG doc window calibration probe; 0 training, 0 collection; "
                         "blocking-instrument for non-map/non-Electron pixel pipeline",
                 "seconds": round(time.time() - t_all, 1), "exe": str(EXE), "svg": str(SVG.relative_to(ROOT)).replace("\\", "/")},
        "svg_parse": svg_parse,
        "launch": {"pid": own_pid, "poll_after_raise_s": alive_early},
        "window": win2,
        "moved_onscreen": moved,
        "move_error": move_err,
        "render": render,
        "uia": {"named_count": uia_n, "named_sample": uia_named, "total_children": uia_total, "error": uia_err},
        "query_all_cli": cli,
        "cleanup": {"killed_pids": sorted(kill_pids), "remaining_pids": remaining},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[window]", json.dumps(win2, ensure_ascii=False), flush=True)
    print("[render]", json.dumps(render), flush=True)
    print("[cli]", json.dumps(cli)[:300], flush=True)
    print("[cleanup] remaining=", remaining, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
