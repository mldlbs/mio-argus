"""M477: rotation symmetry-breaking probe -- magenta ProbeCube + two blue child markers.

Prereg: results/paper/M477_PREREG.md
ProbeCube at (0,0,0) with blue child marker cubes at local A=(0.9,-0.9,0.9) and B=(0.9,0.9,-0.9), so z-rotation moves
their world x positions as 0.9(cos+sin) and 0.9(cos-sin) -> unique angle. GUI click + R Z 30 Enter + Ctrl+S ->
headless rotation_euler.z ~0.5236 and marker world positions rotated; R Z -30 -> back 0/initial. 0 train, 0 collect.
"""
import json
import math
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
from m464_blender_z_collection import CANON_EXT  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m477_blender_rot_asym_probe.json"
PROBE_DIR = SCRATCH / "m477_probe"
INIT_A = (0.9, -0.9, 0.9)
INIT_B = (0.9, 0.9, -0.9)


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
        "bmat = bpy.data.materials.new('MarkerBlueMat'); bmat.use_nodes = True\n"
        "bmat.diffuse_color = (0.1, 0.2, 0.9, 1.0)\n"
        "bbsdf = bmat.node_tree.nodes.get('Principled BSDF')\n"
        "if bbsdf is not None:\n"
        "    for key in ('Base Color', 'Emission Color', 'Emission'):\n"
        "        if key in bbsdf.inputs:\n"
        "            try: bbsdf.inputs[key].default_value = (0.1, 0.2, 0.9, 1.0)\n"
        "            except Exception: pass\n"
        "    if 'Emission Strength' in bbsdf.inputs:\n"
        "        try: bbsdf.inputs['Emission Strength'].default_value = 1.0\n"
        "        except Exception: pass\n"
        "for nm, loc in (('MarkerA', (0.9, -0.9, 0.9)), ('MarkerB', (0.9, 0.9, -0.9))):\n"
        "    bpy.ops.mesh.primitive_cube_add(size=0.5, location=loc)\n"
        "    m = bpy.context.active_object; m.name = nm\n"
        "    m.data.materials.append(bmat)\n"
        "    m.parent = cube\n"
        "    m.location = loc\n"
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
    gen_py = PROBE_DIR / "m477_gen.py"
    gen_py.write_text(code, encoding="utf-8")
    r = subprocess.run([str(BLENDER), "-b", "--python", str(gen_py)],
                       capture_output=True, text=True, timeout=120)
    return r.returncode == 0 and dst.exists()


def read_state(blend):
    expr = ("import bpy, math\n"
            "o=bpy.data.objects.get('ProbeCube')\n"
            "a=bpy.data.objects.get('MarkerA'); b=bpy.data.objects.get('MarkerB')\n"
            "rz=round(o.rotation_euler.z,4) if o else None\n"
            "wa=tuple(round(v,4) for v in a.matrix_world.translation) if a else None\n"
            "wb=tuple(round(v,4) for v in b.matrix_world.translation) if b else None\n"
            "print('PROBESTATE', repr((rz, wa, wb)))")
    r = subprocess.run([str(BLENDER), "-b", str(blend), "--python-expr", expr],
                       capture_output=True, text=True, timeout=90)
    for line in (r.stdout or "").splitlines():
        if "PROBESTATE" in line:
            part = line.split("PROBESTATE")[1].strip()
            try:
                return eval(part, {"__builtins__": {}}, {})
            except Exception:
                return None
    return None


def press_rz(deg):
    pyautogui.press("r")
    time.sleep(0.5)
    pyautogui.press("z")
    time.sleep(0.5)
    if deg < 0:
        pyautogui.press("-")
        time.sleep(0.35)
    for ch in str(abs(int(deg))):
        pyautogui.press(ch)
        time.sleep(0.4)
    pyautogui.press("enter")
    time.sleep(0.6)
    pyautogui.hotkey("ctrl", "s")
    time.sleep(1.4)


def rot_z(p, deg):
    th = math.radians(deg)
    return (p[0] * math.cos(th) - p[1] * math.sin(th), p[0] * math.sin(th) + p[1] * math.cos(th), p[2])


def main():
    t_all = time.time()
    PROBE_DIR.mkdir(parents=True, exist_ok=True)
    blend = PROBE_DIR / "m477_asym_probe.blend"
    gen_ok = gen_blend(blend)
    st0 = read_state(blend) if gen_ok else None
    row = {"gen_ok": gen_ok, "state0": st0, "state_after_plus30": None, "state_after_minus30": None,
           "expected_plus30": {"rot": round(math.radians(30), 4), "A": tuple(round(v, 4) for v in rot_z(INIT_A, 30)),
                               "B": tuple(round(v, 4) for v in rot_z(INIT_B, 30))},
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
                        press_rz(30)
                        st1 = read_state(blend)
                        row["state_after_plus30"] = st1
                        mag2, _ = wait_magenta(vx, vy, vw, vh, 8)
                        row["magenta_after_rot"] = mag2
                        # keep parent cube selected (do not re-click; clicking may hit blue child marker)
                        time.sleep(0.3)
                        press_rz(-30)
                        st2 = read_state(blend)
                        row["state_after_minus30"] = st2
                        exp = row["expected_plus30"]

                        def close(a, b, tol=0.02):
                            return a is not None and b is not None and all(abs(x - y) <= tol for x, y in zip(a, b))
                        ok1 = bool(st1 and abs(st1[0] - exp["rot"]) <= 0.01 and close(st1[1], exp["A"]) and close(st1[2], exp["B"]))
                        ok2 = bool(st2 and abs(st2[0]) <= 0.01 and close(st2[1], INIT_A) and close(st2[2], INIT_B))
                        ok0 = bool(st0 and abs(st0[0]) <= 0.01 and close(st0[1], INIT_A) and close(st0[2], INIT_B))
                        row["success"] = bool(ok0 and ok1 and ok2)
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
    elif row.get("state_after_plus30") is not None or row.get("magenta"):
        verdict = "partial"
    else:
        verdict = "fail"
    res = {"status": "ok",
           "meta": {"note": "M477 Blender rotation symmetry-breaking probe: magenta ProbeCube (0,0,0) + blue child "
                            "markers A(0.9,-0.9,0.9) and B(0.9,0.9,-0.9); GUI click + R Z 30 -> headless rotation_euler.z "
                            "and marker world positions per cos/sin; R Z -30 -> back 0; 0 train/0 collect (no saved "
                            "dataset screenshots)",
                    "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                    "qgis_restored": qg_restored, "qgis_ok": qg_ok},
           "summary": {"gen_ok": gen_ok, "state0": st0, "state_after_plus30": row["state_after_plus30"],
                       "state_after_minus30": row["state_after_minus30"], "success": row["success"],
                       "remaining_pids": sorted(leftover), "qgis_ok": qg_ok, "verdict": verdict},
           "probe": row}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
