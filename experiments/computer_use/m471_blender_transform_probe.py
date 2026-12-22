"""M471: Blender non-translation transform (rotation) third task-type feasibility probe.

Prereg: results/paper/M471_PREREG.md
Generates magenta ProbeCube at (0,0,0) with ortho cam; GUI focus/click magenta; R Z 30 Enter + Ctrl+S -> headless
rotation_euler.z (expect 0.5236 rad); R Z -30 Enter + Ctrl+S -> back 0. 0 train, 0 collect.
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
from m463_blender_z_task_probe import gen_blend as gen_z_blend, read_xyz  # noqa: E402
from m464_blender_z_collection import CANON_EXT  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m471_blender_transform_probe.json"
PROBE_DIR = SCRATCH / "m471_probe"


def read_rot(blend):
    expr = ("import bpy; o=bpy.data.objects.get('ProbeCube'); "
            "print('PROBEROT', (round(o.rotation_euler.z,4) if o else None))")
    r = subprocess.run([str(BLENDER), "-b", str(blend), "--python-expr", expr],
                       capture_output=True, text=True, timeout=90)
    for line in (r.stdout or "").splitlines():
        if "PROBEROT" in line:
            try:
                return float(line.split("PROBEROT")[1].strip()), r.returncode
            except Exception:
                return None, r.returncode
    return None, r.returncode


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


def main():
    t_all = time.time()
    PROBE_DIR.mkdir(parents=True, exist_ok=True)
    blend = PROBE_DIR / "m471_rot_probe.blend"
    gen_ok = gen_z_blend(blend)
    xyz0, _ = read_xyz(blend) if gen_ok else (None, None)
    rot0, _ = read_rot(blend) if gen_ok else (None, None)
    row = {"gen_ok": gen_ok, "xyz0": xyz0, "rot0": rot0, "rot_after_plus30": None,
           "rot_after_minus30": None, "success": False, "error": None, "remaining_pids": []}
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
                        rot1, _ = read_rot(blend)
                        row["rot_after_plus30"] = rot1
                        mag2, _ = wait_magenta(vx, vy, vw, vh, 8)
                        row["magenta_after_rot"] = mag2
                        if mag2 and mag2["area"] >= 3000:
                            cx2 = vx + mag2["x"] + mag2["w"] // 2
                            cy2 = vy + mag2["y"] + mag2["h"] // 2
                            pyautogui.moveTo(cx2, cy2, duration=0.25)
                            time.sleep(0.3)
                            pyautogui.click(cx2, cy2)
                            time.sleep(0.6)
                        press_rz(-30)
                        rot2, _ = read_rot(blend)
                        row["rot_after_minus30"] = rot2
                        ok1 = bool(rot1 is not None and abs(rot1 - 0.5236) <= 0.01)
                        ok2 = bool(rot2 is not None and abs(rot2 - 0.0) <= 0.01)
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
    elif row.get("rot_after_plus30") is not None or row.get("magenta"):
        verdict = "partial"
    else:
        verdict = "fail"
    res = {"status": "ok",
           "meta": {"note": "M471 Blender non-translation transform (rotation) third task-type probe: magenta "
                            "ProbeCube (0,0,0) ortho_scale 8.0; click + R Z 30 Enter + Ctrl+S -> headless "
                            "rotation_euler.z; R Z -30 -> back 0; 0 train/0 collect (no saved dataset screenshots)",
                    "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                    "qgis_restored": qg_restored, "qgis_ok": qg_ok},
           "summary": {"gen_ok": gen_ok, "rot0": rot0, "rot_after_plus30": row["rot_after_plus30"],
                       "rot_after_minus30": row["rot_after_minus30"], "success": row["success"],
                       "remaining_pids": sorted(leftover), "qgis_ok": qg_ok, "verdict": verdict},
           "probe": row}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
