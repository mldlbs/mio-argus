"""M463: Blender vertical z-axis task-template feasibility probe (G Z dose Enter + headless location.z).

Prereg: results/paper/M463_PREREG.md
Generates one fresh .blend with magenta ProbeCube at (0,0,0) and ortho camera (ortho_scale 8.0) so z moves are
visible; launches GUI, focuses, clicks magenta center, presses G Z 2 Enter + Ctrl+S, verifies headless location.z
0->2.0 (x stays 0), then G Z -2 Enter + Ctrl+S, verifies z back 0.0. 0 train, 0 collect (no saved screenshots).
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows  # noqa: E402
from m409_blender_third_category_probe import BLENDER, SCRATCH, focus_fixed, kill_own  # noqa: E402
from m411_blender_v1_collection import wait_magenta  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m463_blender_z_task_probe.json"
PROBE_DIR = SCRATCH / "m463_probe"
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]


def read_xyz(path):
    expr = ("import bpy; o=bpy.data.objects.get('ProbeCube'); "
            "print('PROBEXYZ', (round(o.location.x,4), round(o.location.y,4), round(o.location.z,4)) if o else None)")
    r = subprocess.run([str(BLENDER), "-b", str(path), "--python-expr", expr],
                       capture_output=True, text=True, timeout=90)
    for line in (r.stdout or "").splitlines():
        if "PROBEXYZ" in line:
            try:
                return eval(line.split("PROBEXYZ")[1].strip()), r.returncode
            except Exception:
                return None, r.returncode
    return None, r.returncode


def gen_blend(dst):
    code = (
        "import bpy, math\n"
        "bpy.ops.wm.read_factory_settings(use_empty=True)\n"
        "bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.0, 0.0, 0.0))\n"
        "cube = bpy.context.active_object; cube.name = 'ProbeCube'\n"
        "mat = bpy.data.materials.new('ProbeMagentaMat'); mat.use_nodes = True\n"
        "mat.diffuse_color = (0.9, 0.1, 0.9, 1.0)\n"
        "bsdf = mat.node_tree.nodes.get('Principled BSDF')\n"
        "if bsdf is not None:\n"
        "    for key in ('Base Color', 'Emission Color', 'Emission'):\n"
        "        if key in bsdf.inputs:\n"
        "            try: bsdf.inputs[key].default_value = (0.9, 0.1, 0.9, 1.0)\n"
        "            except Exception: pass\n"
        "    if 'Emission Strength' in bsdf.inputs:\n"
        "        try: bsdf.inputs['Emission Strength'].default_value = 1.0\n"
        "        except Exception: pass\n"
        "cube.data.materials.append(mat)\n"
        "cam_data = bpy.data.cameras.new('ProbeCam'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = 8.0\n"
        "cam = bpy.data.objects.new('ProbeCam', cam_data)\n"
        "bpy.context.collection.objects.link(cam)\n"
        "cam.location = (0.0, -6.0, 0.0); cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)\n"
        "bpy.context.scene.camera = cam\n"
        "world = bpy.data.worlds.new('ProbeWorld'); world.use_nodes = True\n"
        "try:\n"
        "    bg = world.node_tree.nodes.get('Background')\n"
        "    if bg is not None: bg.inputs[0].default_value = (0.85, 0.85, 0.85, 1.0)\n"
        "except Exception: pass\n"
        "bpy.context.scene.world = world\n"
        "bpy.ops.wm.save_as_mainfile(filepath=r'" + str(dst) + "')\n"
        "print('GEN_OK')\n"
    )
    gen_py = PROBE_DIR / "m463_gen.py"
    gen_py.write_text(code, encoding="utf-8")
    r = subprocess.run([str(BLENDER), "-b", "--python", str(gen_py)],
                       capture_output=True, text=True, timeout=120)
    return r.returncode == 0 and dst.exists()


def press_gz(dose):
    pyautogui.press("g")
    time.sleep(0.5)
    pyautogui.press("z")
    time.sleep(0.5)
    if dose < 0:
        pyautogui.press("-")
        time.sleep(0.35)
    for ch in str(abs(int(dose))):
        pyautogui.press(ch)
        time.sleep(0.45)
    pyautogui.press("enter")
    time.sleep(0.6)
    pyautogui.hotkey("ctrl", "s")
    time.sleep(1.4)


def main():
    t_all = time.time()
    PROBE_DIR.mkdir(parents=True, exist_ok=True)
    blend = PROBE_DIR / "m463_z_probe.blend"
    gen_ok = gen_blend(blend)
    xyz0, rc0 = read_xyz(blend) if gen_ok else (None, None)
    row = {"gen_ok": gen_ok, "xyz0": xyz0, "steps": [], "xyz_after_plus2": None, "xyz_after_minus2": None,
           "success": False, "error": None, "remaining_pids": []}
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    qg_restored = False
    leftover = []
    try:
        if not gen_ok:
            row["error"] = "gen_failed"
        else:
            proc = subprocess.Popen([str(BLENDER), str(blend)])
            own_pid = proc.pid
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
                    row["error"] = "no_main_window"
                else:
                    time.sleep(1.8)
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
                    focus = focus_fixed(win["hwnd"], 4)
                    row["focus"] = focus
                    time.sleep(0.4)
                    rr = safe_rect(win["hwnd"]) or [0, 0, 1200, 800]
                    pyautogui.click(rr[0] + 300, rr[1] + 300)
                    time.sleep(0.8)
                    focus_fixed(win["hwnd"], 3)
                    vx, vy, vw, vh = visible_rect(win["rect"])
                    mag, _ = wait_magenta(vx, vy, vw, vh, 10)
                    row["magenta"] = mag
                    if not (mag and mag["area"] >= 3000):
                        row["error"] = "magenta_not_detected"
                    else:
                        cx = vx + mag["x"] + mag["w"] // 2
                        cy = vy + mag["y"] + mag["h"] // 2
                        pyautogui.moveTo(cx, cy, duration=0.25)
                        time.sleep(0.3)
                        pyautogui.click(cx, cy)
                        time.sleep(0.6)
                        press_gz(2)
                        xyz1, _ = read_xyz(blend)
                        row["xyz_after_plus2"] = xyz1
                        row["steps"].append({"action": "G Z 2 Enter Ctrl+S", "xyz": xyz1})
                        # re-click magenta then G Z -2
                        mag2, _ = wait_magenta(vx, vy, vw, vh, 8)
                        row["magenta_after_plus2"] = mag2
                        if mag2 and mag2["area"] >= 3000:
                            cx2 = vx + mag2["x"] + mag2["w"] // 2
                            cy2 = vy + mag2["y"] + mag2["h"] // 2
                            pyautogui.moveTo(cx2, cy2, duration=0.25)
                            time.sleep(0.3)
                            pyautogui.click(cx2, cy2)
                            time.sleep(0.6)
                        press_gz(-2)
                        xyz2, _ = read_xyz(blend)
                        row["xyz_after_minus2"] = xyz2
                        row["steps"].append({"action": "G Z -2 Enter Ctrl+S", "xyz": xyz2})
                        ok1 = bool(xyz1 and abs(xyz1[2] - 2.0) <= 0.01 and abs(xyz1[0]) <= 0.01)
                        ok2 = bool(xyz2 and abs(xyz2[2] - 0.0) <= 0.01 and abs(xyz2[0]) <= 0.01)
                        row["success"] = bool(ok1 and ok2)
            except Exception as e:
                row["error"] = repr(e)
            finally:
                kill_pids, remaining = kill_own(own_pid)
                row["remaining_pids"] = remaining
                leftover = remaining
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
    row["qgis_ok"] = qg_ok
    row["leftover_pids"] = leftover
    if row["success"] and len(leftover) == 0 and qg_ok:
        verdict = "probe-ok"
    elif row["xyz_after_plus2"] is not None or row["magenta"]:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {"status": "ok",
           "meta": {"note": "M463 Blender vertical z-axis task-template probe: magenta ProbeCube at (0,0,0), ortho cam "
                            "ortho_scale 8.0; click + G Z 2 Enter + Ctrl+S -> headless location.z; then G Z -2 -> 0; "
                            "0 train/0 collect (no saved dataset screenshots)",
                    "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                    "qgis_restored": qg_restored, "qgis_ok": qg_ok},
           "summary": {"gen_ok": gen_ok, "xyz0": xyz0, "xyz_after_plus2": row["xyz_after_plus2"],
                       "xyz_after_minus2": row["xyz_after_minus2"], "success": row["success"],
                       "remaining_pids": sorted(leftover), "qgis_ok": qg_ok, "verdict": verdict},
           "probe": row}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
