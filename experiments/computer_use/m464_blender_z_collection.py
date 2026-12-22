"""M464: Blender z-axis pixel task v1 data collection (30 tasks seed24; 392x248 observations + numeric target z).

Prereg: results/paper/M464_PREREG.md
Generates 30 fresh .blend files via single headless Blender run (magenta ProbeCube size2.0 at (0,0,start_z), ortho
cam ortho_scale 16.0), then per task launches Blender GUI, focuses, dismisses splash, detects magenta cube, selects
(Esc/fresh magenta/hover/click, max 5 attempts), verifies selection (G Z 1 Enter -> +1, G Z -1 Enter -> back), runs
oracle dose=clamp(round(target_z - z), -8, 8) via G Z <signed int> Enter <=8 steps, saves 392x248 window screenshots
per step, and verifies ProbeCube.location.z via headless Blender after each Ctrl+S. 1 collection session, 0 training.
"""
import hashlib
import json
import random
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
from PIL import Image  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows  # noqa: E402
from m409_blender_third_category_probe import BLENDER, SCRATCH, focus_fixed, kill_own  # noqa: E402
from m411_blender_v1_collection import wait_magenta  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m464_blender_z_collection.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint3_blender_z_v1"
BLEND_DIR = DATA_DIR / "blends"
PNG_DIR = DATA_DIR / "pngs"
MANIFEST = DATA_DIR / "manifest.json"
GEN_PY = SCRATCH / "m464_gen_blends.py"
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]

SEED = 24
N_TASKS = 30
K_CHOICES = [2, 3, 4, 5, 6, 7, 8, 10, 12]
MAX_STEPS = 8
MAX_UNITS_PER_STEP = 8
TOL = 0.25
IMG_W, IMG_H = 392, 248


def gen_tasks(seed, n):
    rng = random.Random(seed)
    tasks, seen = [], set()
    while len(tasks) < n:
        start = rng.randint(-4, 4)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + k
        if not (-6 <= target <= 6):
            continue
        pair = (start, target)
        if pair in seen:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_z": float(start), "target_z": float(target)})
    return tasks


def generate_all_blends(tasks, blend_dir):
    blend_dir.mkdir(parents=True, exist_ok=True)
    specs = [(t["task"], t["start_z"], str(blend_dir / f"task{t['task']:02d}.blend")) for t in tasks]
    code = (
        "import bpy, math, sys\n"
        f"TASKS = {specs!r}\n"
        "for tid, sz, dst in TASKS:\n"
        "    try:\n"
        "        bpy.ops.wm.read_factory_settings(use_empty=True)\n"
        "        bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.0, 0.0, float(sz)))\n"
        "        cube = bpy.context.active_object\n"
        "        cube.name = 'ProbeCube'\n"
        "        mat = bpy.data.materials.new('ProbeMagentaMat')\n"
        "        mat.use_nodes = True\n"
        "        mat.diffuse_color = (0.9, 0.1, 0.9, 1.0)\n"
        "        bsdf = mat.node_tree.nodes.get('Principled BSDF')\n"
        "        if bsdf is not None:\n"
        "            for key in ('Base Color', 'Emission Color', 'Emission'):\n"
        "                if key in bsdf.inputs:\n"
        "                    try: bsdf.inputs[key].default_value = (0.9, 0.1, 0.9, 1.0)\n"
        "                    except Exception: pass\n"
        "            if 'Emission Strength' in bsdf.inputs:\n"
        "                try: bsdf.inputs['Emission Strength'].default_value = 1.0\n"
        "                except Exception: pass\n"
        "        cube.data.materials.append(mat)\n"
        "        cam_data = bpy.data.cameras.new('ProbeCam')\n"
        "        cam_data.type = 'ORTHO'\n"
        "        cam_data.ortho_scale = 16.0\n"
        "        cam = bpy.data.objects.new('ProbeCam', cam_data)\n"
        "        bpy.context.collection.objects.link(cam)\n"
        "        cam.location = (0.0, -6.0, 0.0)\n"
        "        cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)\n"
        "        bpy.context.scene.camera = cam\n"
        "        world = bpy.data.worlds.new('ProbeWorld')\n"
        "        world.use_nodes = True\n"
        "        try:\n"
        "            bg = world.node_tree.nodes.get('Background')\n"
        "            if bg is not None: bg.inputs[0].default_value = (0.85, 0.85, 0.85, 1.0)\n"
        "        except Exception: pass\n"
        "        bpy.context.scene.world = world\n"
        "        bpy.ops.wm.save_as_mainfile(filepath=dst)\n"
        "    except Exception as e:\n"
        "        print('GEN_ERR', tid, repr(e)); sys.exit(1)\n"
        "print('GEN_ALL_OK')\n"
    )
    GEN_PY.write_text(code, encoding="utf-8")
    r = subprocess.run([str(BLENDER), "-b", "-P", str(GEN_PY)], capture_output=True, text=True, timeout=180)
    missing = [p for _, _, p in specs if not Path(p).exists()]
    if r.returncode != 0 or missing:
        raise SystemExit(f"blend generation failed rc={r.returncode} missing={len(missing)} out={r.stdout[-300:]} err={r.stderr[-300:]}")
    return len(specs)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_z(blend):
    expr = "import bpy; o=bpy.data.objects.get('ProbeCube'); print('PROBEZ', (round(o.location.z,4) if o else None))"
    r = subprocess.run([str(BLENDER), "-b", str(blend), "--python-expr", expr],
                       capture_output=True, text=True, timeout=90)
    for line in (r.stdout or "").splitlines():
        if "PROBEZ" in line:
            try:
                return float(line.split("PROBEZ")[1].strip()), r.returncode
            except Exception:
                return None, r.returncode
    return None, r.returncode


def press_gzd(delta, vx, vy, vw, vh):
    pyautogui.press("g")
    time.sleep(0.5)
    pyautogui.press("z")
    time.sleep(0.5)
    if delta < 0:
        pyautogui.press("-")
        time.sleep(0.35)
    for ch in str(abs(int(delta))):
        pyautogui.press(ch)
        time.sleep(0.45)
    pyautogui.press("enter")
    time.sleep(0.6)
    pyautogui.hotkey("ctrl", "s")
    time.sleep(1.4)


def move_delta_z(blend, z_before, delta, vx, vy, vw, vh, max_attempts=5):
    attempts = []
    z_after = None
    for att in range(1, max_attempts + 1):
        try:
            pyautogui.press("esc")
            time.sleep(0.2)
            pyautogui.press("esc")
            time.sleep(0.2)
        except Exception:
            pass
        mag, _ = wait_magenta(vx, vy, vw, vh, 10)
        if not (mag and mag["area"] >= 3000):
            attempts.append({"attempt": att, "error": "magenta_not_detected"})
            continue
        cx = vx + mag["x"] + mag["w"] // 2
        cy = vy + mag["y"] + mag["h"] // 2
        pyautogui.moveTo(cx, cy, duration=0.25)
        time.sleep(0.3)
        pyautogui.click(cx, cy)
        time.sleep(0.6)
        press_gzd(delta, vx, vy, vw, vh)
        z_after, _ = read_z(blend)
        dz = round(z_after - z_before, 4) if (z_after is not None and z_before is not None) else None
        attempts.append({"attempt": att, "click": [cx, cy], "mag": mag, "z_after": z_after, "dz": dz})
        if dz is not None and abs(dz - delta) <= 0.01:
            return z_after, attempts
    return z_after, attempts


def run_task(spec):
    tid = spec["task"]
    start_z, target_z = float(spec["start_z"]), float(spec["target_z"])
    blend = BLEND_DIR / f"task{tid:02d}.blend"
    row = {"task": tid, "start_z": start_z, "target_z": target_z,
           "blend": str(blend.relative_to(ROOT)).replace("\\", "/"),
           "reset_z": None, "reset_ok": False, "window": None, "focus": {}, "magenta": None,
           "selection": {"attempts": {}, "selected": False}, "steps": [],
           "final_z": None, "final_err": None, "success": False, "error": None, "remaining_pids": []}
    z0, _ = read_z(blend)
    row["reset_z"] = z0
    row["reset_ok"] = bool(z0 is not None and abs(z0 - start_z) <= 0.01)
    sha_before = sha(blend)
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
            return row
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
                    win["moved"] = True
        row["window"] = win
        focus = focus_fixed(win["hwnd"], 4)
        time.sleep(0.4)
        rr = safe_rect(win["hwnd"]) or [0, 0, 1200, 800]
        pyautogui.click(rr[0] + 300, rr[1] + 300)
        time.sleep(0.8)
        focus = focus_fixed(win["hwnd"], 3)
        row["focus"] = focus
        vx, vy, vw, vh = visible_rect(win["rect"])
        mag, shot = wait_magenta(vx, vy, vw, vh, 10)
        row["magenta"] = mag
        if not (mag and mag["area"] >= 3000):
            row["error"] = "magenta_not_detected"
            return row
        z1, att1 = move_delta_z(blend, start_z, 1, vx, vy, vw, vh, 5)
        ok1 = bool(z1 is not None and abs(z1 - (start_z + 1.0)) <= 0.01)
        z2, att2 = move_delta_z(blend, z1 if z1 is not None else start_z, -1, vx, vy, vw, vh, 5)
        ok2 = bool(z2 is not None and abs(z2 - start_z) <= 0.01)
        row["selection"] = {"selected": bool(ok1 and ok2), "z_plus1": z1, "z_back": z2,
                            "attempts": {"plus1": att1, "back": att2}}
        if not (ok1 and ok2):
            row["error"] = "selection_failed"
            return row
        z_cur = start_z
        for st in range(1, MAX_STEPS + 1):
            if abs(target_z - z_cur) <= TOL:
                break
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
            png = PNG_DIR / f"task{tid:02d}_step{st:02d}.png"
            shot.save(png)
            dose = int(max(-MAX_UNITS_PER_STEP, min(MAX_UNITS_PER_STEP, round(target_z - z_cur))))
            if dose == 0:
                dose = 1 if target_z > z_cur else -1
            z_after, att = move_delta_z(blend, z_cur, dose, vx, vy, vw, vh, 5)
            dz = round(z_after - z_cur, 4) if (z_after is not None and z_cur is not None) else None
            step_row = {"step": st, "png": str(png.relative_to(ROOT)).replace("\\", "/"),
                        "z_before": z_cur, "target_z": target_z, "dose": dose,
                        "z_after": z_after, "dz": dz, "dz_expected": float(dose),
                        "dz_ok": bool(dz is not None and abs(dz - dose) <= 0.01),
                        "err_after": round(abs(target_z - z_after), 4) if z_after is not None else None,
                        "attempts": att}
            row["steps"].append(step_row)
            if z_after is None:
                row["error"] = "parse_failed_after_step"
                break
            z_cur = z_after
            if abs(target_z - z_cur) <= TOL:
                break
        row["final_z"] = z_cur
        row["final_err"] = round(abs(target_z - z_cur), 4)
        row["success"] = bool(row["final_err"] <= TOL and 1 <= len(row["steps"]) <= MAX_STEPS)
        row["sha_before"] = sha_before[:16]
        row["sha_after"] = sha(blend)[:16]
    except Exception as e:
        row["error"] = repr(e)
    finally:
        kill_pids, remaining = kill_own(own_pid)
        row["remaining_pids"] = remaining
    return row


def main():
    t_all = time.time()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    tasks = gen_tasks(SEED, N_TASKS)
    n_gen = generate_all_blends(tasks, BLEND_DIR)
    print(f"[gen] {n_gen} blends generated under {BLEND_DIR}", flush=True)
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    rows = []
    leftover_all = set()
    try:
        for spec in tasks:
            r = run_task(spec)
            rows.append(r)
            leftover_all.update(r["remaining_pids"])
            print(f"[task {r['task']:02d}/30] reset={r['reset_ok']} mag={bool(r['magenta'])} "
                  f"sel={r['selection']['selected']} steps={len(r['steps'])} final={r['final_z']} "
                  f"err={r['final_err']} success={r['success']} error={r['error']}", flush=True)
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
    pngs = sorted(PNG_DIR.glob("task*_step*.png"))
    hashes = {}
    bad_png = []
    for p in pngs:
        try:
            im = Image.open(p).convert("RGB")
            a = np.asarray(im, dtype=np.float32)
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            hashes.setdefault(h, []).append(p.name)
            if im.size != (IMG_W, IMG_H) or float(a.std()) < 1.0:
                bad_png.append(p.name)
        except Exception:
            bad_png.append(p.name)
    dup_groups = [v for v in hashes.values() if len(v) > 1]
    all_steps = [s for r in rows for s in r["steps"]]
    dz_bad = [{"task": r["task"], **s} for r in rows for s in r["steps"] if not s["dz_ok"]]
    n_valid = sum(1 for r in rows if r["reset_ok"] and r["magenta"] and r["selection"]["selected"]
                  and r["success"] and r["error"] is None)
    cleanup_ok = len(leftover_all) == 0 and qg_ok
    if n_valid == N_TASKS and not dz_bad and not bad_png and not dup_groups and cleanup_ok:
        verdict = "collected-ok"
    elif n_valid >= 24 and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {"n_tasks": len(rows), "n_valid": n_valid, "n_steps": len(all_steps),
               "n_pngs": len(pngs), "n_unique_pngs": len(hashes), "dup_groups": len(dup_groups),
               "bad_png": len(bad_png), "dz_bad": len(dz_bad),
               "resets_ok": sum(1 for r in rows if r["reset_ok"]),
               "selection_ok": sum(1 for r in rows if r["selection"]["selected"]),
               "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
               "qgis_minimized": qg_min, "qgis_restored": qg_restored, "verdict": verdict}
    manifest = {
        "meta": {"note": "M464 Blender 3D z-axis pixel task v1 dataset (second task template): 30 tasks seed24; "
                         "392x248 observations + numeric target_z; magenta cube z control via G Z <int> Enter "
                         "(1 unit/digit); headless .blend location.z verifier; oracle dose clamp +-8; ortho_scale "
                         "16.0; 1 collection session, 0 training",
                 "axis": "z", "seed": SEED, "n_tasks": N_TASKS, "img_wh": [IMG_W, IMG_H], "tol": TOL,
                 "max_steps": MAX_STEPS, "max_units_per_step": MAX_UNITS_PER_STEP,
                 "k_choices": K_CHOICES, "seconds": round(time.time() - t_all, 1)},
        "summary": summary, "tasks": rows,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok",
           "meta": {"note": "M464 Blender 3D z-axis pixel task v1 data collection (30 tasks seed24; 392x248 PNGs + "
                            "numeric target_z; headless .blend location.z verifier; 1 collection session, 0 train)",
                    "seconds": round(time.time() - t_all, 1),
                    "manifest": str(MANIFEST.relative_to(ROOT)).replace("\\", "/"),
                    "n_blends_generated": n_gen},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
