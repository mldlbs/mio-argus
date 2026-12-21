"""M410: Blender 3D task-family calibration (selection verify + dose-response d in {1,3,6,10}).

Prereg: results/paper/M410_PREREG.md
Per d: headless Blender generates fresh m410_dose{d}.blend (magenta ProbeCube size 2.0 at origin, ortho camera);
launch GUI, MoveWindow [120,80,1800,1050], focus, click empty viewport to dismiss splash, magenta detect
area>=3000, click center, G X d Enter, Ctrl+S, headless read ProbeCube.location.x (expect dx == d exact).
For d=1 also selection verify: G X -1 Enter -> back to 0. Kills only own pid/children; restores QGIS.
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
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows  # noqa: E402
from m409_blender_third_category_probe import (  # noqa: E402
    BLENDER, SCRATCH, focus_fixed, detect_magenta, read_blend_x, kill_own,
)

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m410_blender_calibration_selection_dose.json"
GEN_PY = SCRATCH / "m410_gen.py"
DOSES = [1, 3, 6, 10]

GEN_TEMPLATE = r'''import bpy, math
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


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def gen_blend(blend_path):
    GEN_PY.write_text(GEN_TEMPLATE.replace("__BLEND__", str(blend_path)), encoding="utf-8")
    r = subprocess.run([str(BLENDER), "-b", "-P", str(GEN_PY)], capture_output=True, text=True, timeout=120)
    if not blend_path.exists():
        raise SystemExit(f"blend generation failed rc={r.returncode} out={r.stdout[-300:]} err={r.stderr[-300:]}")
    return r.returncode


def run_dose(d, qg_hwnd):
    blend = SCRATCH / f"m410_dose{d}.blend"
    gen_rc = gen_blend(blend)
    x0, rc0 = read_blend_x(blend)
    sha_before = sha(blend)
    proc = subprocess.Popen([str(BLENDER), str(blend)])
    own_pid = proc.pid
    rec = {"dose": d, "blend": str(blend.relative_to(ROOT)).replace("\\", "/"),
           "gen_rc": gen_rc, "x_before": x0, "dialogs": [], "window": None, "focus": {},
           "render": {}, "magenta": None, "click": {}, "keys": [], "x_after_dose": None,
           "dx": None, "x_after_back": None, "dx_back": None,
           "sha_before": sha_before[:16], "sha_after": None, "sha_after_back": None,
           "remaining_pids": [], "error": None}
    try:
        t0 = time.time()
        win = None
        while time.time() - t0 < 25.0:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
            if big:
                win = big[0]
                break
            time.sleep(0.5)
        if win is None:
            rec["error"] = "no_main_window"
            return rec
        time.sleep(2.0)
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
        rec["window"] = win
        pids = {own_pid} | descendants(own_pid)
        ws = enum_windows(pids)
        extra = [w for w in ws if w["hwnd"] != win["hwnd"] and w["area"] > 2000]
        rec["dialogs"] = [{"title": w.get("title"), "rect": w.get("rect")} for w in extra[:3]]
        focus = focus_fixed(win["hwnd"], 4)
        time.sleep(0.4)
        rr = safe_rect(win["hwnd"]) or [0, 0, 1200, 800]
        pyautogui.click(rr[0] + 300, rr[1] + 300)
        time.sleep(0.8)
        focus = focus_fixed(win["hwnd"], 3)
        rec["focus"] = focus
        vx, vy, vw, vh = visible_rect(win["rect"])
        mag = None
        for _ in range(10):
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
            mag, _ = detect_magenta(shot)
            if mag and mag["area"] >= 3000:
                break
            time.sleep(0.8)
        rec["magenta"] = mag
        if not (mag and mag["area"] >= 3000):
            rec["error"] = "magenta_not_detected"
            return rec
        cx = vx + mag["x"] + mag["w"] // 2
        cy = vy + mag["y"] + mag["h"] // 2
        attempts = []
        x1 = None
        for att in range(1, 4):
            pyautogui.click(cx, cy)
            time.sleep(0.8)
            fg_after_click = bool(int(win32gui.GetForegroundWindow()) == win["hwnd"])
            pyautogui.screenshot(region=(vx, vy, vw, vh)).save(SCRATCH / "m410_click.png")
            pyautogui.press("g")
            time.sleep(0.6)
            pyautogui.screenshot(region=(vx, vy, vw, vh)).save(SCRATCH / "m410_g.png")
            pyautogui.press("x")
            time.sleep(0.6)
            for ch in str(d):
                pyautogui.press(ch)
                time.sleep(0.5)
            pyautogui.press("enter")
            time.sleep(0.7)
            pyautogui.screenshot(region=(vx, vy, vw, vh)).save(SCRATCH / f"m410_dose{d}_mid.png")
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.5)
            x1, rc1 = read_blend_x(blend)
            dx_now = round(x1 - x0, 4) if (x1 is not None and x0 is not None) else None
            attempts.append({"attempt": att, "click": [cx, cy], "fg_ok": fg_after_click, "x_after": x1, "dx": dx_now})
            if dx_now is not None and abs(dx_now - d) <= 0.01:
                break
        rec["click"] = {"click": [cx, cy], "attempts": attempts}
        rec["keys"] = ["g", "x", *list(str(d)), "enter"]
        rec["x_after_dose"] = x1
        rec["dx"] = round(x1 - x0, 4) if (x1 is not None and x0 is not None) else None
        rec["sha_after"] = sha(blend)[:16]
        if d == 1:
            # selection verify: G X - 1 Enter -> back to 0
            xb = None
            back_attempts = []
            for batt in range(1, 4):
                pyautogui.press("g")
                time.sleep(0.6)
                pyautogui.press("x")
                time.sleep(0.6)
                pyautogui.press("-")
                time.sleep(0.4)
                pyautogui.press("1")
                time.sleep(0.5)
                pyautogui.press("enter")
                time.sleep(0.7)
                pyautogui.hotkey("ctrl", "s")
                time.sleep(1.5)
                xb, rcb = read_blend_x(blend)
                dxb_now = round(xb - x0, 4) if (xb is not None and x0 is not None) else None
                back_attempts.append({"attempt": batt, "x_after_back": xb, "dx_back": dxb_now})
                if dxb_now is not None and abs(dxb_now) <= 0.01:
                    break
            rec["x_after_back"] = xb
            rec["dx_back"] = round(xb - x0, 4) if (xb is not None and x0 is not None) else None
            rec["sha_after_back"] = sha(blend)[:16]
            rec["keys_back"] = ["g", "x", "-", "1", "enter"]
            rec["back_attempts"] = back_attempts
        rec["render"] = render_stats(win["rect"])
    except Exception as e:
        rec["error"] = repr(e)
    finally:
        kill_pids, remaining = kill_own(own_pid)
        rec["remaining_pids"] = remaining
    return rec


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not BLENDER.exists():
        raise SystemExit(f"missing blender: {BLENDER}")
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    runs = []
    try:
        for d in DOSES:
            r = run_dose(d, qg_hwnd)
            runs.append(r)
            print(f"[dose {d}] dx={r.get('dx')} back={r.get('x_after_back')} dx_back={r.get('dx_back')} "
                  f"mag={bool(r.get('magenta'))} fg_ok={r.get('focus',{}).get('fg_ok')} "
                  f"rem={r.get('remaining_pids')} err={r.get('error')}", flush=True)
    finally:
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
    mag_ok = all(bool(r.get("magenta") and r["magenta"].get("area", 0) >= 3000) for r in runs)
    dose_detail = []
    for r in runs:
        d = r["dose"]
        got = r.get("dx")
        dose_detail.append({"dose": d, "expected_dx": float(d), "dx": got,
                            "ok": bool(got is not None and abs(got - d) <= 0.01)})
    doses_ok = all(x["ok"] for x in dose_detail)
    r1 = next((r for r in runs if r["dose"] == 1), None)
    selection_ok = bool(r1 and r1.get("dx") is not None and abs(r1["dx"] - 1.0) <= 0.01
                        and r1.get("dx_back") is not None and abs(r1["dx_back"]) <= 0.01)
    cleanup_ok = all(len(r["remaining_pids"]) == 0 for r in runs) and qg_ok
    if mag_ok and doses_ok and selection_ok and cleanup_ok:
        verdict = "calib-ok"
    elif mag_ok and selection_ok and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M410 Blender 3D task-family calibration: selection verify (G X 1 Enter then G X -1 "
                         "Enter back to 0) and dose-response d in {1,3,6,10} from fresh .blend files; headless "
                         "ProbeCube.location.x external verifier; 0 train/0 collect",
                 "seconds": round(time.time() - t_all, 1), "doses": DOSES},
        "dose_detail": dose_detail, "selection_ok": selection_ok, "doses_ok": doses_ok,
        "magenta_ok": mag_ok, "cleanup_ok": cleanup_ok,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored, "qgis_canvas": qg_canvas,
        "runs": runs, "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[dose_detail]", json.dumps(dose_detail), flush=True)
    print("[checks]", json.dumps({"selection_ok": selection_ok, "doses_ok": doses_ok,
                                  "magenta_ok": mag_ok, "cleanup_ok": cleanup_ok, "qgis_ok": qg_ok}), flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
