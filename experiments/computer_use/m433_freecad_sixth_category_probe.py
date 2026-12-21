"""M433: optional sixth candidate FreeCAD 26.3 link probe (headless .FCStd + GUI + Document.xml verifier).

Prereg: results/paper/M433_PREREG.md
Headless freecadcmd Python generates m433_probe.FCStd (Part::Box ProbeBox at Base 0,0,0); GUI freecad opens it;
screenshot/render, try simple pixel/keyboard actions (click 3D view center + Right x5 + Ctrl+S; then drag +60px +
Ctrl+S), parse Document.xml Placement Px before/after; cleanup own pid/children; restore QGIS canonical.
0 train, 0 collect.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows, uia_nodes  # noqa: E402
from m418_gimp_fourth_category_probe import focus_fixed  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m433_freecad_sixth_category_probe.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/freecad_scratch"
FCSTD = SCRATCH / "m433_probe.FCStd"
GEN_PY = SCRATCH / "m433_gen.py"
SHOT = SCRATCH / "m433_probe.png"
LOCAL = Path(os.environ.get("LOCALAPPDATA", r"C:\Users\gf191\AppData\Local"))
FC_BIN = LOCAL / "Programs" / "FreeCAD 26.3" / "bin"
FC_CMD = FC_BIN / "freecadcmd.exe"
FC_GUI = FC_BIN / "freecad.exe"
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]

GEN_CODE = r'''import FreeCAD, os
out = r"__FCSTD__"
doc = FreeCAD.newDocument("Probe")
box = doc.addObject("Part::Box", "ProbeBox")
box.Length = 10.0; box.Width = 10.0; box.Height = 10.0
box.Placement.Base = FreeCAD.Vector(0.0, 0.0, 0.0)
doc.recompute()
doc.saveAs(out)
print("GEN_OK", os.path.exists(out), os.path.getsize(out))
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_px(path):
    try:
        z = zipfile.ZipFile(path)
        t = z.read("Document.xml").decode("utf-8", errors="ignore")
        m = re.search(r'<Property name="Placement"[^>]*>\s*<PropertyPlacement Px="([-0-9.]+)"', t)
        if m:
            return float(m.group(1))
    except Exception:
        pass
    return None


def kill_own(own_pid):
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
    time.sleep(0.4)
    return kill_pids, [pid for pid in kill_pids if psutil.pid_exists(pid)]


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not FC_CMD.exists() or not FC_GUI.exists():
        raise SystemExit(f"missing freecad exe: {FC_CMD.exists()} {FC_GUI.exists()}")
    GEN_PY.write_text(GEN_CODE.replace("__FCSTD__", str(FCSTD)), encoding="utf-8")
    gen = subprocess.run([str(FC_CMD), str(GEN_PY)], capture_output=True, text=True, timeout=120)
    if not FCSTD.exists():
        raise SystemExit(f"FCStd generation failed rc={gen.returncode} out={gen.stdout[-300:]} err={gen.stderr[-300:]}")
    x0 = parse_px(FCSTD)
    sha_before = sha(FCSTD)
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    proc = subprocess.Popen([str(FC_GUI), str(FCSTD)])
    own_pid = proc.pid
    print(f"[launch] freecad pid={own_pid} fcstd={FCSTD} x0={x0}", flush=True)
    win = None
    dialogs = []
    focus = {}
    render = {}
    actions = []
    error = None
    x_after = None
    sha_after = None
    try:
        t0 = time.time()
        pref = ("关闭", "Close", "取消", "Cancel", "确定", "OK", "跳过", "Skip")
        while time.time() - t0 < 60.0:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
            if big:
                win = big[0]
                break
            dlgs = [w for w in ws if w["area"] > 2000 and w["rect"][2] < 900]
            if dlgs:
                dlg = dlgs[0]
                nodes, uia_err = uia_nodes(dlg["hwnd"], 3, 3.0)
                rec = {"window": dlg, "uia_nodes": nodes[:8], "uia_err": uia_err, "clicked": None}
                buttons = [nd for nd in nodes if nd.get("control_type") == "Button" and nd.get("rect")]
                chosen = None
                for key in pref:
                    for nd in buttons:
                        if key in nd["text"]:
                            chosen = nd
                            break
                    if chosen:
                        break
                try:
                    win32gui.SetForegroundWindow(dlg["hwnd"])
                except Exception:
                    pass
                if chosen is not None:
                    bx1, by1, bx2, by2 = chosen["rect"]
                    pyautogui.click((bx1 + bx2) // 2, (by1 + by2) // 2)
                    rec["clicked"] = chosen["text"]
                else:
                    pyautogui.press("esc")
                    rec["clicked"] = "esc"
                time.sleep(0.8)
                rec["closed"] = bool(not win32gui.IsWindow(dlg["hwnd"]))
                dialogs.append(rec)
                continue
            time.sleep(0.6)
        if win is None:
            error = "no_main_window"
        else:
            time.sleep(3.0)
            r0 = safe_rect(win["hwnd"])
            if r0:
                vx0, vy0, vw0, vh0 = visible_rect(r0)
                if vw0 < 1200 or vh0 < 700 or r0[0] < 0 or r0[1] < 0 or r0[1] > 300:
                    try:
                        win32gui.ShowWindow(win["hwnd"], win32con.SW_RESTORE)
                        win32gui.MoveWindow(win["hwnd"], 120, 80, 1800, 1050, True)
                        time.sleep(0.6)
                    except Exception:
                        pass
                    r0 = safe_rect(win["hwnd"])
                    if r0:
                        win["rect"] = r0
                        win["moved"] = True
            focus = focus_fixed(win["hwnd"], 4)
            time.sleep(0.5)
            vx, vy, vw, vh = visible_rect(win["rect"])
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
            shot.save(SHOT)
            render = render_stats(win["rect"])
            cx, cy = vx + vw // 2, vy + vh // 2
            pyautogui.click(cx, cy)
            time.sleep(0.5)
            for _ in range(5):
                pyautogui.press("right")
                time.sleep(0.15)
            time.sleep(0.4)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.5)
            x1 = parse_px(FCSTD)
            actions.append({"action": "click_center_right_x5_ctrl_s", "x_after": x1})
            if x1 is not None and x0 is not None and abs(x1 - x0) <= 1e-6:
                # try drag +60px
                pyautogui.moveTo(cx, cy)
                pyautogui.dragTo(cx + 60, cy, duration=0.7, button="left")
                time.sleep(0.5)
                pyautogui.hotkey("ctrl", "s")
                time.sleep(1.5)
                x2 = parse_px(FCSTD)
                actions.append({"action": "drag_+60px_ctrl_s", "x_after": x2})
            x_after = parse_px(FCSTD)
    except Exception as e:
        error = repr(e)
    finally:
        kill_pids, remaining = kill_own(own_pid)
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
    qg_canvas = None
    try:
        sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
        from client import call
        call({"op": "win", "maximize": True}, timeout=5)
        call({"op": "set_extent", "box": CANON_EXT}, timeout=5)
        qg_canvas = call({"op": "canvas"}, timeout=5)
    except Exception as e:
        qg_canvas = {"error": repr(e)}
    ext_ok = bool(isinstance(qg_canvas, dict) and isinstance(qg_canvas.get("extent"), list)
                  and all(abs(float(a) - float(b)) < 1e-4 for a, b in zip(qg_canvas["extent"], CANON_EXT)))
    qg_ok = bool(isinstance(qg_canvas, dict) and qg_canvas.get("ok")
                 and abs(float(qg_canvas.get("scale", 0)) - 318059.1985124024) < 0.01
                 and ext_ok and (not qg_min or qg_restored))
    if x_after is None:
        x_after = parse_px(FCSTD)
    sha_after = sha(FCSTD)
    dx = round(x_after - x0, 4) if (x_after is not None and x0 is not None) else None
    vr = render.get("visible_rect", [0, 0, 0, 0]) if isinstance(render, dict) else [0, 0, 0, 0]
    render_ok = bool(vr[2] >= 800 and vr[3] >= 500 and render.get("std_gray", 0) >= 5
                     and render.get("quantized_unique_colors", 0) >= 20)
    move_ok = bool(dx is not None and dx > 0.01)
    cleanup_ok = len(remaining) == 0 and qg_ok
    if error is None and render_ok and move_ok and cleanup_ok:
        verdict = "probe-ok"
    elif win is not None and render_ok and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M433 optional sixth non-map category candidate FreeCAD 26.3 link probe: headless .FCStd "
                         "+ GUI + Document.xml Placement Px verifier; 0 train/0 collect; probe shot only under "
                         "freecad_scratch",
                 "seconds": round(time.time() - t_all, 1), "freecadcmd": str(FC_CMD), "freecad_gui": str(FC_GUI),
                 "fcstd": str(FCSTD.relative_to(ROOT)).replace("\\", "/"),
                 "probe_shot": str(SHOT.relative_to(ROOT)).replace("\\", "/")},
        "gen_rc": gen.returncode, "x_before": x0, "x_after": x_after, "dx": dx,
        "sha_before": sha_before[:16], "sha_after": sha_after[:16],
        "window": win, "dialogs": dialogs, "focus": focus, "render": render, "actions": actions,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored, "qgis_canvas": qg_canvas,
        "cleanup": {"killed_pids": sorted(kill_pids), "remaining_pids": remaining},
        "checks": {"render_ok": render_ok, "move_ok": move_ok, "cleanup_ok": cleanup_ok, "error": error},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[window]", json.dumps(win, ensure_ascii=False), flush=True)
    print("[dialogs]", json.dumps([{"title": d["window"]["title"], "clicked": d.get("clicked"),
                                    "closed": d.get("closed")} for d in dialogs], ensure_ascii=False)[:400], flush=True)
    print("[focus]", json.dumps(focus), "render", json.dumps(render), flush=True)
    print("[actions]", json.dumps(actions), flush=True)
    print("[fcstd] Px", x0, "->", x_after, "dx", dx, "sha", sha_before[:16], sha_after[:16], flush=True)
    print("[qgis]", qg_min, qg_restored, json.dumps(qg_canvas)[:160], flush=True)
    print("[cleanup] remaining=", remaining, "error=", error, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
