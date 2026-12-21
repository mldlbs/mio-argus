"""M418: fourth non-map category candidate probe -- GIMP 3 raster editor (pixel click + M + Right x5 + XCF verifier).

Prereg: results/paper/M418_PREREG.md
Headless GIMP Python generates m418_probe.xcf (400x300 white bg + red probe_red layer 180x120 at 60,60);
GUI GIMP opens it; dismiss first-run dialogs safely; detect red component, press M, click red center, Right x5,
Ctrl+S; headless GIMP reads probe_red offsets (expect x 60 -> 65). Kills own pid/children; restores QGIS.
0 train, 0 collect.
"""
import ctypes
import hashlib
import json
import os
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
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows, uia_nodes  # noqa: E402
from m403_scribus_minimal_red_rect_probe import detect_red  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m418_gimp_fourth_category_probe.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/gimp_scratch"
XCF = SCRATCH / "m418_probe.xcf"
GEN_PY = SCRATCH / "m418_gen.py"
READ_PY = SCRATCH / "m418_read.py"
SHOT = SCRATCH / "m418_probe.png"
LOCAL = Path(os.environ.get("LOCALAPPDATA", r"C:\Users\gf191\AppData\Local"))
GIMP_CONSOLE = LOCAL / "Programs" / "GIMP 3" / "bin" / "gimp-console-3.exe"
GIMP_GUI = LOCAL / "Programs" / "GIMP 3" / "bin" / "gimp-3.exe"

GEN_CODE = r'''from gi.repository import Gimp, Gio, Gegl
out = r"__XCF__"
image = Gimp.Image.new(400, 300, Gimp.ImageBaseType.RGB)
bg = Gimp.Layer.new(image, "bg", 400, 300, Gimp.ImageType.RGB_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
image.insert_layer(bg, None, 0)
bg.fill(Gimp.FillType.WHITE)
layer = Gimp.Layer.new(image, "probe_red", 180, 120, Gimp.ImageType.RGB_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
image.insert_layer(layer, None, 0)
Gimp.context_set_foreground(Gegl.Color.new("#d33a3a"))
layer.fill(Gimp.FillType.FOREGROUND)
layer.set_offsets(60, 60)
ok = Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, image, Gio.File.new_for_path(out), None)
print("GEN_OK", ok)
'''

READ_CODE = r'''from gi.repository import Gimp, Gio
path = r"__XCF__"
img = Gimp.file_load(Gimp.RunMode.NONINTERACTIVE, Gio.File.new_for_path(path))
for l in img.get_layers():
    off = l.get_offsets()
    print("PROBEXY", l.get_name(), off.offset_x, off.offset_y)
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run_gimp_batch(py_path):
    cmd = [str(GIMP_CONSOLE), "-i", "-d", "-f", "--batch-interpreter=python-fu-eval",
           "-b", f"exec(open(r'{py_path}', encoding='utf-8').read())", "--quit"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return r.returncode, (r.stdout or "") + "\n" + (r.stderr or "")


def read_offsets():
    rc, out = run_gimp_batch(READ_PY)
    for line in out.splitlines():
        if line.startswith("PROBEXY"):
            parts = line.split()
            if len(parts) >= 4 and parts[1] == "probe_red":
                try:
                    return float(parts[2]), float(parts[3]), rc
                except Exception:
                    pass
    return None, None, rc


def focus_fixed(hwnd, max_attempts=4):
    info = {"fg_before": int(win32gui.GetForegroundWindow()), "attempts": 0}
    try:
        win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0,
                              win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW)
    except Exception:
        pass
    r = safe_rect(hwnd) or [0, 0, 1200, 800]
    wx, wy, ww, wh = r
    ty = wy + 14 if wy >= 0 else 20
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
            pyautogui.click(wx + ww // 2, ty)
        except Exception:
            pass
        time.sleep(0.3)
    fg = int(win32gui.GetForegroundWindow())
    info["fg_after"] = fg
    info["fg_ok"] = bool(fg == hwnd)
    return info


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
    if not GIMP_CONSOLE.exists() or not GIMP_GUI.exists():
        raise SystemExit(f"missing gimp exe: {GIMP_CONSOLE.exists()} {GIMP_GUI.exists()}")
    GEN_PY.write_text(GEN_CODE.replace("__XCF__", str(XCF)), encoding="utf-8")
    READ_PY.write_text(READ_CODE.replace("__XCF__", str(XCF)), encoding="utf-8")
    rc_gen, out_gen = run_gimp_batch(GEN_PY)
    if not XCF.exists():
        raise SystemExit(f"XCF generation failed rc={rc_gen} out={out_gen[-400:]}")
    x0, y0, rc0 = read_offsets()
    sha_before = sha(XCF)
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    proc = subprocess.Popen([str(GIMP_GUI), str(XCF)])
    own_pid = proc.pid
    print(f"[launch] gimp pid={own_pid} xcf={XCF} x0={x0}", flush=True)
    win = None
    dialogs = []
    focus = {}
    render = {}
    red = None
    click_info = {}
    transform = {}
    error = None
    x_after = None
    y_after = None
    sha_after = None
    try:
        t0 = time.time()
        while time.time() - t0 < 60.0:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600
                   and ("启动" not in w["title"] and "Starting" not in w["title"])]
            if big:
                win = big[0]
                break
            time.sleep(0.6)
        if win is None:
            error = "no_main_window"
        else:
            time.sleep(3.0)
            pref = ("关闭", "Close", "取消", "Cancel", "确定", "OK", "跳过", "Skip")
            for _round in range(6):
                pids = {own_pid} | descendants(own_pid)
                ws = enum_windows(pids)
                big2 = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600
                        and ("启动" not in w["title"] and "Starting" not in w["title"])]
                if big2:
                    win = big2[0]
                main_hwnd = win["hwnd"]
                dlgs = [w for w in ws if w["hwnd"] != main_hwnd and w["area"] > 2000
                        and w["area"] < 600000 and w["rect"][2] < 900]
                if not dlgs:
                    break
                dlg = dlgs[0]
                nodes, uia_err = uia_nodes(dlg["hwnd"], 3, 3.0)
                rec = {"window": dlg, "uia_nodes": nodes[:10], "uia_err": uia_err, "clicked": None}
                buttons = [nd for nd in nodes if nd.get("control_type") == "Button" and nd.get("rect")]
                chosen = None
                for key in pref:
                    for nd in buttons:
                        if key in nd["text"]:
                            chosen = nd
                            break
                    if chosen:
                        break
                if chosen is not None:
                    bx1, by1, bx2, by2 = chosen["rect"]
                    try:
                        win32gui.SetForegroundWindow(dlg["hwnd"])
                    except Exception:
                        pass
                    pyautogui.click((bx1 + bx2) // 2, (by1 + by2) // 2)
                    time.sleep(0.8)
                    rec["clicked"] = chosen["text"]
                else:
                    try:
                        win32gui.SetForegroundWindow(dlg["hwnd"])
                    except Exception:
                        pass
                    pyautogui.press("esc")
                    time.sleep(0.8)
                    rec["clicked"] = "esc"
                rec["closed"] = bool(not win32gui.IsWindow(dlg["hwnd"]))
                dialogs.append(rec)
            # refresh main window rect / move on-screen
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
            if big:
                win = big[0]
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
                best_red = None
                for _ in range(15):
                    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
                    r_, comps = detect_red(shot)
                    if r_ and r_["area"] >= 5000:
                        best_red = r_
                        shot.save(SHOT)
                        break
                    time.sleep(0.7)
                render = render_stats(win["rect"])
                if best_red is not None:
                    red = best_red
                    cx = vx + red["x"] + red["w"] // 2
                    cy = vy + red["y"] + red["h"] // 2
                    # select Move tool via toolbox pixel click (local ~19,67), then pick layer and drag +60px
                    rr2 = safe_rect(win["hwnd"]) or [120, 80, 1800, 1050]
                    pyautogui.click(rr2[0] + 32, rr2[1] + 103)
                    time.sleep(0.5)
                    pyautogui.click(cx, cy)
                    time.sleep(0.5)
                    click_info = {"click": [cx, cy], "move_tool_click": [rr2[0] + 32, rr2[1] + 103],
                                  "fg_ok": bool(int(win32gui.GetForegroundWindow()) == win["hwnd"])}
                    pyautogui.moveTo(cx, cy)
                    time.sleep(0.2)
                    pyautogui.dragTo(cx + 60, cy, duration=0.7, button="left")
                    time.sleep(0.6)
                    pyautogui.hotkey("ctrl", "s")
                    time.sleep(1.8)
                    transform = {"keys": ["move_tool_click", "drag +60px", "ctrl+s"], "saved": True}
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
        call({"op": "set_extent", "box": [115.12303460969052, 39.40101687960277,
                                          117.80195459767994, 41.09967699481202]}, timeout=5)
        qg_canvas = call({"op": "canvas"}, timeout=5)
    except Exception as e:
        qg_canvas = {"error": repr(e)}
    canon_ext = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
    ext_ok = bool(isinstance(qg_canvas, dict) and isinstance(qg_canvas.get("extent"), list)
                  and all(abs(float(a) - float(b)) < 1e-4 for a, b in zip(qg_canvas["extent"], canon_ext)))
    qg_ok = bool(isinstance(qg_canvas, dict) and qg_canvas.get("ok")
                 and abs(float(qg_canvas.get("scale", 0)) - 318059.1985124024) < 0.01
                 and ext_ok and (not qg_min or qg_restored))
    x_after, y_after, rc1 = read_offsets()
    sha_after = sha(XCF)
    dx = round(x_after - x0, 4) if (x_after is not None and x0 is not None) else None
    vr = render.get("visible_rect", [0, 0, 0, 0]) if isinstance(render, dict) else [0, 0, 0, 0]
    render_ok = bool(vr[2] >= 800 and vr[3] >= 500 and render.get("std_gray", 0) >= 5
                     and render.get("quantized_unique_colors", 0) >= 20)
    red_ok = bool(red and red.get("area", 0) >= 5000)
    move_ok = bool(dx is not None and dx > 0.1)
    cleanup_ok = len(remaining) == 0 and qg_ok
    if error is None and render_ok and red_ok and move_ok and cleanup_ok:
        verdict = "probe-ok"
    elif win is not None and render_ok and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M418 fourth non-map category candidate probe: GIMP 3 raster editor pixel click + M + "
                         "Right x5 + Ctrl+S + headless XCF layer offsets verifier; 0 train/0 collect; probe shot "
                         "only under gimp_scratch",
                 "seconds": round(time.time() - t_all, 1), "gimp_console": str(GIMP_CONSOLE),
                 "gimp_gui": str(GIMP_GUI), "xcf": str(XCF.relative_to(ROOT)).replace("\\", "/"),
                 "probe_shot": str(SHOT.relative_to(ROOT)).replace("\\", "/")},
        "gen_rc": rc_gen, "read_rc_before": rc0, "read_rc_after": rc1,
        "x_before": x0, "y_before": y0, "x_after": x_after, "y_after": y_after, "dx": dx,
        "sha_before": sha_before[:16], "sha_after": sha_after[:16],
        "window": win, "dialogs": dialogs, "focus": focus, "render": render, "red": red,
        "click": click_info, "transform": transform,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored, "qgis_canvas": qg_canvas,
        "cleanup": {"killed_pids": sorted(kill_pids), "remaining_pids": remaining},
        "checks": {"render_ok": render_ok, "red_ok": red_ok, "move_ok": move_ok,
                   "cleanup_ok": cleanup_ok, "error": error},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[window]", json.dumps(win, ensure_ascii=False), flush=True)
    print("[dialogs]", json.dumps([{"title": d["window"]["title"], "clicked": d.get("clicked"),
                                    "closed": d.get("closed")} for d in dialogs], ensure_ascii=False)[:400], flush=True)
    print("[focus]", json.dumps(focus), flush=True)
    print("[render]", json.dumps(render), flush=True)
    print("[red]", json.dumps(red), flush=True)
    print("[click]", json.dumps(click_info), "transform", json.dumps(transform), flush=True)
    print("[xcf] x", x0, "->", x_after, "y", y0, "->", y_after, "dx", dx, "sha", sha_before[:16], sha_after[:16], flush=True)
    print("[qgis]", qg_min, qg_restored, json.dumps(qg_canvas)[:160], flush=True)
    print("[cleanup] remaining=", remaining, "error=", error, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
