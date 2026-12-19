"""M343: probe non-map native OSS + Electron isolated candidates for M5-V (non-UIA pixel-primary).

Prereg: results/paper/M343_PREREG.md
Launches empty docs / temp profile only; measures win32gui physical window rect, screenshot
render stats, UIA named counts; closes/terminates only launched pids. 0 training/0 collection.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import psutil  # noqa: E402
import win32gui  # noqa: E402
from pywinauto import Desktop  # noqa: E402

OUT = ROOT / "results/computer_use/m343_nonmap_electron_probe.json"
QGIS_PID = 10408
ASSET_DIR = ROOT / "artifacts" / "computer_use" / "m5v"


def descendants(pid):
    try:
        return set(c.pid for c in psutil.Process(pid).children(recursive=True))
    except Exception:
        return set()


def find_window_win32(pids, timeout=15.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        found = []

        def cb(hwnd, extra):
            try:
                if not win32gui.IsWindowVisible(hwnd):
                    return True
                _, wpid = win32process_getpid(hwnd)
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
            return hwnd, wpid, title, cls, rect, round(time.time() - t0, 2)
        time.sleep(0.3)
    return None, None, None, None, None, round(time.time() - t0, 2)


def win32process_getpid(hwnd):
    try:
        import win32process
        return win32process.GetWindowThreadProcessId(hwnd)
    except Exception:
        return (0, 0)


def walk_named(hwnd, max_level=2, budget=3.0):
    t0 = time.time()
    named, total = [], 0
    try:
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


def render_stats(rect):
    try:
        x, y, w, h = rect
        sx1, sy1 = max(0, x), max(0, y)
        sx2, sy2 = min(2560, x + w), min(1440, y + h)
        if sx2 - sx1 < 20 or sy2 - sy1 < 20:
            return {"error": "offscreen", "visible_rect": [sx1, sy1, max(0, sx2 - sx1), max(0, sy2 - sy1)]}
        shot = np.asarray(pyautogui.screenshot(region=(sx1, sy1, sx2 - sx1, sy2 - sy1)).convert("RGB"),
                          dtype=np.float32)
        gray = shot.mean(axis=2)
        q = (shot // 8).astype(np.uint8)
        return {"visible_rect": [sx1, sy1, sx2 - sx1, sy2 - sy1],
                "mean_gray": round(float(gray.mean()), 2), "std_gray": round(float(gray.std()), 2),
                "quantized_unique_colors": int(len(np.unique(q.reshape(-1, 3), axis=0)))}
    except Exception as e:
        return {"error": str(e)}


def locate(cands):
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def main():
    t_all = time.time()
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    scratch = ASSET_DIR / "vscode_scratch"
    scratch.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.gettempdir()) / "m343_vscode_profile"
    if tmp.exists():
        shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True, exist_ok=True)
    tmp_ext = Path(tempfile.gettempdir()) / "m343_vscode_ext"
    tmp_ext.mkdir(parents=True, exist_ok=True)

    apps = [
        {"name": "Scribus", "exe": locate([r"C:\Program Files\Scribus 1.6.6\Scribus.exe"]),
         "args": [], "verifier": "SLA XML (objects/positions)", "wait": 2.5},
        {"name": "Inkscape", "exe": locate([r"C:\Program Files\Inkscape\bin\inkscape.exe"]),
         "args": [], "verifier": "SVG XML / --query-all", "wait": 3.0},
        {"name": "KiCad", "exe": locate([os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\10.0\bin\kicad.exe")]),
         "args": [], "verifier": "kicad_sch/kicad_pcb s-expr", "wait": 2.5},
        {"name": "FreeCAD", "exe": locate([os.path.expandvars(r"%LOCALAPPDATA%\Programs\FreeCAD 26.3\bin\freecad.exe")]),
         "args": [], "verifier": "FCStd / Python API", "wait": 2.5},
        {"name": "Blender", "exe": locate([r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"]),
         "args": [], "verifier": "bpy / scene / .blend", "wait": 2.5},
        {"name": "GIMP", "exe": locate([os.path.expandvars(r"%LOCALAPPDATA%\Programs\GIMP 3\bin\gimp-3.exe")]),
         "args": [], "verifier": "XCF / PNG script-fu/python", "wait": 2.5},
        {"name": "VSCode_isolated",
         "exe": locate([os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
                        r"C:\Program Files\Microsoft VS Code\Code.exe"]),
         "args": ["--user-data-dir", str(tmp), "--extensions-dir", str(tmp_ext), "--new-window", str(scratch)],
         "verifier": "scratch workspace file / isolated CDP", "wait": 3.0},
        {"name": "Obsidian_locate_only",
         "exe": locate([os.path.expandvars(r"%LOCALAPPDATA%\Obsidian\Obsidian.exe"),
                        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Obsidian\Obsidian.exe"),
                        os.path.expandvars(r"%LOCALAPPDATA%\Obsidian\Obsidian.exe")]),
         "args": None, "verifier": ".canvas JSON / .md in temp vault", "wait": 0},
    ]
    results = []
    for app in apps:
        entry = {"name": app["name"], "exe": app["exe"], "verifier": app["verifier"]}
        if app["name"] == "Obsidian_locate_only":
            entry["status"] = "exe_found_not_launched" if app["exe"] else "missing_exe"
            entry["note"] = "not launched to avoid personal vault/config; isolation protocol needed (temp APPDATA/user-data-dir)"
            results.append(entry)
            print(f"[{app['name']}] {entry['status']} {app['exe']}", flush=True)
            continue
        if not app["exe"]:
            entry["status"] = "missing_exe"
            results.append(entry)
            print(f"[{app['name']}] missing_exe", flush=True)
            continue
        proc = None
        new_pids = set()
        hwnd = None
        try:
            proc = subprocess.Popen([app["exe"]] + app["args"], cwd=str(Path(app["exe"]).parent))
            new_pids = {proc.pid} | descendants(proc.pid)
            hwnd, wpid, title, cls, rect, launch_s = find_window_win32(new_pids, timeout=15.0)
            new_pids |= descendants(proc.pid)
            if hwnd is None:
                entry.update({"status": "no_window_15s", "launch_s": launch_s})
            else:
                try:
                    win32gui.SetForegroundWindow(hwnd)
                except Exception:
                    pass
                time.sleep(app["wait"])
                rs = render_stats(rect)
                n_named, samples, total_kids, uia_err = walk_named(hwnd)
                entry.update({"status": "window_found", "launch_s": launch_s, "pid": wpid,
                              "title": title[:80], "class_name": cls[:80], "rect": rect,
                              "render": rs, "uia_named_2level": n_named,
                              "uia_named_samples": samples[:10],
                              "uia_direct_child_total": total_kids, "uia_error": uia_err})
        except Exception as e:
            entry.update({"status": "error", "error": f"{type(e).__name__}: {e}"})
        finally:
            try:
                if proc is not None:
                    new_pids = (new_pids | {proc.pid} | descendants(proc.pid)) - {QGIS_PID}
            except Exception:
                pass
            new_pids.discard(QGIS_PID)
            if hwnd:
                try:
                    win32gui.PostMessage(hwnd, 0x0010, 0, 0)  # WM_CLOSE
                    time.sleep(2.0)
                except Exception:
                    pass
            for action in ("terminate", "kill"):
                for pid in list(new_pids):
                    try:
                        p = psutil.Process(pid)
                        if p.is_running():
                            getattr(p, action)()
                    except Exception:
                        pass
                time.sleep(0.5)
            remaining = [pid for pid in new_pids if pid != QGIS_PID and psutil.pid_exists(pid)]
            entry["remaining_pids"] = remaining
            time.sleep(0.3)
        results.append(entry)
        r = entry.get("render") or {}
        print(f"[{app['name']}] {entry.get('status')} exe={entry.get('exe')} launch={entry.get('launch_s')} "
              f"rect={entry.get('rect')} std={r.get('std_gray')} colors={r.get('quantized_unique_colors')} "
              f"uia_named={entry.get('uia_named_2level')} remaining={entry.get('remaining_pids')}", flush=True)

    measured = [r for r in results if r.get("status") == "window_found" and not (r.get("render") or {}).get("error")]
    verdict = "probe-ok" if len(measured) >= 4 else ("partial" if len(measured) >= 2 else "fail")
    res = {"status": "ok", "meta": {"note": "M343 probe non-map native OSS + Electron isolated candidate for M5-V "
                                             "(pixel-primary, non-UIA-dependent); launch/measure/close only; "
                                             "0 training/0 collection",
                                     "n_apps": len(apps), "n_measured_rendered": len(measured),
                                     "seconds": round(time.time() - t_all, 1)},
           "verdict": verdict, "apps": results}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", verdict, "measured_rendered", len(measured), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
