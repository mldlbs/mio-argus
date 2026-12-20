"""M409: third non-map category candidate probe -- Blender 3D (pixel click + G/X/5/Enter + .blend verifier).

Prereg: results/paper/M409_PREREG.md
Headless Blender generates minimal m409_probe.blend (red ProbeCube + ortho camera); GUI Blender opens it;
probe screenshots only under blender_scratch (not dataset); pixel-detect red cube, click center, press G X 5 Enter,
Ctrl+S; headless Blender reads ProbeCube.location.x (expect 5.0). Kills only own pid/children; restores QGIS.
0 training, 0 collection.
"""
import ctypes
import hashlib
import json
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

OUT = ROOT / "results/computer_use/m409_blender_third_category_probe.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/blender_scratch"
BLEND = SCRATCH / "m409_probe.blend"
GEN_PY = SCRATCH / "m409_gen.py"
SHOT = SCRATCH / "m409_probe.png"
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")

GEN_CODE = r'''import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.0, 0.0, 0.0))
cube = bpy.context.active_object
cube.name = "ProbeCube"
mat = bpy.data.materials.new("ProbeMagentaMat")
mat.use_nodes = True
mat.diffuse_color = (0.9, 0.1, 0.9, 1.0)
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf is not None:
    for key in ("Base Color", "Emission Color", "Emission"):
        if key in bsdf.inputs:
            try:
                bsdf.inputs[key].default_value = (0.9, 0.1, 0.9, 1.0)
            except Exception:
                pass
    if "Emission Strength" in bsdf.inputs:
        try:
            bsdf.inputs["Emission Strength"].default_value = 1.0
        except Exception:
            pass
cube.data.materials.append(mat)
cam_data = bpy.data.cameras.new("ProbeCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 4.0
cam = bpy.data.objects.new("ProbeCam", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (0.0, -6.0, 0.0)
cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)
bpy.context.scene.camera = cam
world = bpy.data.worlds.new("ProbeWorld")
world.use_nodes = True
try:
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs[0].default_value = (0.85, 0.85, 0.85, 1.0)
except Exception:
    pass
bpy.context.scene.world = world
bpy.ops.wm.save_as_mainfile(filepath=r"__BLEND__")
print("GEN_OK", cube.name, cube.location.x)
'''


def detect_magenta(shot_rgb):
    import cv2
    a = np.asarray(shot_rgb).astype(np.int16)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    mask = ((R >= 120) & (B >= 120) & ((R - G) >= 50) & ((B - G) >= 50)).astype(np.uint8)
    n, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
    comps = []
    for i in range(1, n):
        x, y, w, h, area = [int(v) for v in stats[i]]
        if area < 500:
            continue
        comps.append({"x": x, "y": y, "w": w, "h": h, "area": area,
                      "cx": round(float(centroids[i][0]), 1), "cy": round(float(centroids[i][1]), 1)})
    comps.sort(key=lambda c: -c["area"])
    return (comps[0] if comps else None), comps[:5]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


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


def read_blend_x(path):
    expr = "import bpy; o=bpy.data.objects.get('ProbeCube'); print('PROBEX', (o.location.x if o else None))"
    r = subprocess.run([str(BLENDER), "-b", str(path), "--python-expr", expr],
                       capture_output=True, text=True, timeout=90)
    for line in (r.stdout or "").splitlines():
        if "PROBEX" in line:
            try:
                return float(line.split("PROBEX")[1].strip()), r.returncode
            except Exception:
                return None, r.returncode
    return None, r.returncode


def kill_own(own_pid):
    kill_pids = {own_pid} | descendants(own_pid)
    for pid in sorted(kill_pids, reverse=True):
        try:
            psutil.Process(pid).terminate()
        except Exception:
            pass
    time.sleep(0.7)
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
    if not BLENDER.exists():
        raise SystemExit(f"missing blender: {BLENDER}")
    GEN_PY.write_text(GEN_CODE.replace("__BLEND__", str(BLEND)), encoding="utf-8")
    gen = subprocess.run([str(BLENDER), "-b", "-P", str(GEN_PY)], capture_output=True, text=True, timeout=120)
    if not BLEND.exists():
        raise SystemExit(f"blend generation failed rc={gen.returncode} out={gen.stdout[-300:]} err={gen.stderr[-300:]}")
    x0, rc0 = read_blend_x(BLEND)
    sha_before = sha(BLEND)
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    proc = subprocess.Popen([str(BLENDER), str(BLEND)])
    own_pid = proc.pid
    print(f"[launch] blender pid={own_pid} blend={BLEND} x0={x0}", flush=True)
    win = None
    focus = {}
    render = {}
    red = None
    click_info = {}
    transform = {}
    dialogs = []
    error = None
    x_after = None
    sha_after = None
    try:
        t0 = time.time()
        while time.time() - t0 < 25.0:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
            if big:
                win = big[0]
                break
            time.sleep(0.5)
        if win is None:
            error = "no_main_window"
        else:
            time.sleep(2.0)
            # ensure Blender window is on-screen and reasonable size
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
            # handle any extra modal/child dialogs if present (read-only + close)
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            extra = [w for w in ws if w["hwnd"] != win["hwnd"] and w["area"] > 2000]
            for dlg in extra[:3]:
                nodes, uia_err = uia_nodes(dlg["hwnd"], 2, 2.0)
                rec = {"window": dlg, "uia_nodes": nodes[:6], "uia_err": uia_err}
                dialogs.append(rec)
            focus = focus_fixed(win["hwnd"], 4)
            time.sleep(0.4)
            # dismiss first-run splash/quick-setup by clicking empty viewport area (outside center splash)
            rr = safe_rect(win["hwnd"]) or [0, 0, 1200, 800]
            pyautogui.click(rr[0] + 300, rr[1] + 300)
            time.sleep(0.8)
            focus = focus_fixed(win["hwnd"], 3)
            vx, vy, vw, vh = visible_rect(win["rect"])
            best_red = None
            for _ in range(10):
                shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
                red, comps = detect_magenta(shot)
                if red and red["area"] >= 3000:
                    best_red = red
                    shot.save(SHOT)
                    break
                time.sleep(0.8)
            if best_red is not None:
                red = best_red
                cx = vx + red["x"] + red["w"] // 2
                cy = vy + red["y"] + red["h"] // 2
                pyautogui.click(cx, cy)
                time.sleep(0.5)
                click_info = {"click": [cx, cy], "fg_ok": bool(int(win32gui.GetForegroundWindow()) == win["hwnd"])}
                pyautogui.press("g")
                time.sleep(0.5)
                try:
                    pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").save(SCRATCH / "m409_g.png")
                except Exception:
                    pass
                pyautogui.press("x")
                time.sleep(0.5)
                try:
                    pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").save(SCRATCH / "m409_gx.png")
                except Exception:
                    pass
                pyautogui.press("5")
                time.sleep(0.7)
                pyautogui.press("enter")
                time.sleep(0.7)
                try:
                    pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").save(SCRATCH / "m409_mid.png")
                except Exception:
                    pass
                pyautogui.hotkey("ctrl", "s")
                time.sleep(1.5)
                try:
                    pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").save(SCRATCH / "m409_after.png")
                except Exception:
                    pass
                transform = {"keys": ["g", "x", "5", "enter"], "saved": True}
            render = render_stats(win["rect"])
            if best_red is None:
                red = None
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
        qg_canvas = call({"op": "canvas"}, timeout=5)
    except Exception as e:
        qg_canvas = {"error": repr(e)}
    qg_ok = bool(isinstance(qg_canvas, dict) and qg_canvas.get("ok")
                 and abs(float(qg_canvas.get("scale", 0)) - 318059.1985124024) < 0.01
                 and (not qg_min or qg_restored))
    x_after, rc1 = read_blend_x(BLEND)
    sha_after = sha(BLEND)
    delta_x = round(x_after - x0, 4) if (x_after is not None and x0 is not None) else None
    vr = render.get("visible_rect", [0, 0, 0, 0]) if isinstance(render, dict) else [0, 0, 0, 0]
    render_ok = bool(vr[2] >= 800 and vr[3] >= 500 and render.get("std_gray", 0) >= 5
                     and render.get("quantized_unique_colors", 0) >= 20)
    red_ok = bool(red and red.get("area", 0) >= 5000)
    move_ok = bool(delta_x is not None and delta_x > 0.1)
    cleanup_ok = len(remaining) == 0 and qg_ok
    if error is None and render_ok and red_ok and move_ok and cleanup_ok:
        verdict = "probe-ok"
    elif win is not None and render_ok and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M409 third non-map category candidate probe: Blender 3D pixel click + G/X/5/Enter + "
                         "headless .blend location.x verifier; 0 train/0 collect; probe shot only under "
                         "blender_scratch",
                 "seconds": round(time.time() - t_all, 1), "blender": str(BLENDER),
                 "blend": str(BLEND.relative_to(ROOT)).replace("\\", "/"),
                 "probe_shot": str(SHOT.relative_to(ROOT)).replace("\\", "/")},
        "gen_rc": gen.returncode, "x_before": x0, "x_after": x_after, "delta_x": delta_x,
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
    print("[focus]", json.dumps(focus), "fg_ok", focus.get("fg_ok"), flush=True)
    print("[render]", json.dumps(render), flush=True)
    print("[red]", json.dumps(red), flush=True)
    print("[click]", json.dumps(click_info), "transform", json.dumps(transform), flush=True)
    print("[x] before", x0, "after", x_after, "delta", delta_x, "sha", sha_before[:16], sha_after[:16], flush=True)
    print("[qgis]", qg_min, qg_restored, json.dumps(qg_canvas)[:160], flush=True)
    print("[cleanup] remaining=", remaining, "error=", error, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
