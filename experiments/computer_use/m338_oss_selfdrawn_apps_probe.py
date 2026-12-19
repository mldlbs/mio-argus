"""M338: read-only feasibility probe of installed OSS self-drawn apps for M5-V.

Prereg: results/paper/M338_PREREG.md
Launches each app with empty state, records new visible window title/class/rect,
screenshot render stats, direct+2nd-level UIA named children, closes/terminates only
pids created by this probe. 0 training/0 collection.
"""
import json
import os
import subprocess
import sys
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
from pywinauto import Desktop  # noqa: E402

OUT = ROOT / "results/computer_use/m338_oss_selfdrawn_apps_probe.json"
QGIS_PID = 10408

APPS = [
    {"name": "Tiled", "exe": r"C:\Program Files\Tiled\tiled.exe", "verifier": "TMX XML (tiles/layers)"},
    {"name": "Inkscape", "exe": r"C:\Program Files\Inkscape\bin\inkscape.exe", "verifier": "SVG XML / --query-all"},
    {"name": "Pinta", "exe": os.path.expandvars(r"%LOCALAPPDATA%\Programs\Pinta\bin\Pinta.exe"), "verifier": "PNG/ORA pixels"},
    {"name": "Scribus", "exe": r"C:\Program Files\Scribus 1.6.6\Scribus.exe", "verifier": "SLA XML objects"},
    {"name": "KiCad", "exe": os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\10.0\bin\kicad.exe"), "verifier": "kicad_sch/pcb S-expr"},
    {"name": "FreeCAD", "exe": os.path.expandvars(r"%LOCALAPPDATA%\Programs\FreeCAD 26.3\bin\freecad.exe"), "verifier": "FCStd zip XML / Python API"},
    {"name": "Blender", "exe": r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe", "verifier": "bpy/scene/.blend"},
    {"name": "GIMP", "exe": os.path.expandvars(r"%LOCALAPPDATA%\Programs\GIMP 3\bin\gimp-3.exe"), "verifier": "XCF/PNG, script-fu/python"},
    {"name": "Godot", "exe": r"C:\Program Files\Godot\Godot_v4.8-stable_win64.exe", "verifier": "tscn/scene"},
]


def all_pids():
    return set(p.pid for p in psutil.process_iter())


def descendants(pid):
    try:
        return set(c.pid for c in psutil.Process(pid).children(recursive=True))
    except Exception:
        return set()


def find_windows(pids, timeout=15.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        wins = []
        try:
            for w in Desktop(backend="uia").windows(visible_only=True):
                try:
                    pid = w.element_info.process_id
                    if pid in pids:
                        r = w.rectangle()
                        if r.width() > 120 and r.height() > 100:
                            wins.append((w, pid, w.window_text() or "", w.element_info.class_name or "",
                                         [int(r.left), int(r.top), int(r.width()), int(r.height())]))
                except Exception:
                    continue
        except Exception:
            pass
        if wins:
            return wins, round(time.time() - t0, 2)
        time.sleep(0.4)
    return [], round(time.time() - t0, 2)


def walk_named(win, max_level=2, time_budget=4.0):
    t0 = time.time()
    named = []
    total = 0
    stack = [(win, 0)]
    while stack and (time.time() - t0) < time_budget:
        node, depth = stack.pop(0)
        try:
            kids = node.children()
        except Exception:
            kids = []
        total += len(kids)
        for k in kids:
            if (time.time() - t0) > time_budget:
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
    return len(named), named[:25], total


def render_stats(rect):
    try:
        shot = np.asarray(pyautogui.screenshot(region=(rect[0], rect[1], rect[2], rect[3])).convert("RGB"),
                          dtype=np.float32)
        gray = shot.mean(axis=2)
        q = (shot // 8).astype(np.uint8)
        uniq = len(np.unique(q.reshape(-1, 3), axis=0))
        return {"mean_gray": round(float(gray.mean()), 2), "std_gray": round(float(gray.std()), 2),
                "quantized_unique_colors": int(uniq)}
    except Exception as e:
        return {"error": str(e)}


def main():
    t_all = time.time()
    results = []
    for app in APPS:
        entry = {"name": app["name"], "exe": app["exe"], "exists": os.path.exists(app["exe"]),
                 "verifier_format": app["verifier"]}
        if not entry["exists"]:
            entry["status"] = "missing_exe"
            results.append(entry)
            print(f"[{app['name']}] missing", flush=True)
            continue
        before = all_pids()
        proc = None
        new_pids = set()
        w = None
        try:
            proc = subprocess.Popen([app["exe"]], cwd=str(Path(app["exe"]).parent))
            new_pids = {proc.pid} | descendants(proc.pid)
            wins, launch_s = find_windows(new_pids, timeout=15.0)
            # refresh descendants (apps may spawn helper processes later)
            new_pids |= descendants(proc.pid)
            if not wins:
                entry.update({"status": "no_window_15s", "launch_s": launch_s})
            else:
                w, pid, title, cls, rect = wins[0]
                n_named, samples, total_kids = walk_named(w)
                stats = render_stats(rect)
                entry.update({
                    "status": "window_found", "launch_s": launch_s, "pid": pid,
                    "title": title[:80], "class_name": cls[:80], "rect": rect,
                    "window_px": rect[2] * rect[3],
                    "render": stats,
                    "uia_direct_child_total": total_kids,
                    "uia_named_2level": n_named,
                    "uia_named_samples": samples[:15],
                })
        except Exception as e:
            entry.update({"status": "error", "error": f"{type(e).__name__}: {e}"})
        finally:
            # close launched app only (never QGIS)
            try:
                if proc is not None:
                    new_pids = (new_pids | {proc.pid} | descendants(proc.pid)) - {QGIS_PID}
                else:
                    new_pids = set()
            finally:
                closed = False
                if w is not None and entry.get("status") == "window_found":
                    try:
                        w.close()
                        time.sleep(2.0)
                    except Exception:
                        pass
                try:
                    for pid in list(new_pids):
                        if pid == QGIS_PID:
                            continue
                        p = psutil.Process(pid)
                        if p.is_running():
                            p.terminate()
                except Exception:
                    pass
                time.sleep(1.0)
                try:
                    for pid in list(new_pids):
                        if pid == QGIS_PID:
                            continue
                        p = psutil.Process(pid)
                        if p.is_running():
                            p.kill()
                except Exception:
                    pass
                time.sleep(0.5)
                remaining = [pid for pid in new_pids if pid != QGIS_PID and psutil.pid_exists(pid)]
                entry["remaining_pids"] = remaining
        results.append(entry)
        print(f"[{app['name']}] {entry.get('status')} launch={entry.get('launch_s')} "
              f"title={entry.get('title')!r} rect={entry.get('rect')} render={entry.get('render')} "
              f"uia_named={entry.get('uia_named_2level')} child_total={entry.get('uia_direct_child_total')} "
              f"remaining={entry.get('remaining_pids')}", flush=True)

    measured = [r for r in results if r.get("status") == "window_found"]
    if len(measured) >= 5:
        verdict = "probe-ok"
    elif len(measured) >= 3:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M338 read-only feasibility probe of installed OSS self-drawn apps for M5-V; "
                         "empty-state launch/measure/close only; no login/network/file saves; 0 training/0 collection",
                 "seconds": round(time.time() - t_all, 1), "n_apps": len(APPS),
                 "n_measured": len(measured)},
        "verdict": verdict,
        "apps": results,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", verdict, "measured", len(measured), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
