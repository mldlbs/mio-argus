"""M478: Blender rotation v2 asymmetric-object (ProbeCube + 2 blue child markers, hide_select) dataset v1 (30 tasks seed29).

Prereg: results/paper/M478_PREREG.md
Rotation template: magenta ProbeCube (0,0,0) + blue child markers A(0.9,-0.9,0.9)/B(0.9,0.9,-0.9) with
hide_select=True (breaks 90-deg cube symmetry; markers unclickable), ortho_scale 8.0; angle control R Z <deg> Enter
with 15-deg grid; start_deg in [-120,120] step 15, target_deg = start_deg +- k*15 (k in 2..8, target in [-150,150]);
30 tasks seed29. Per task: headless gen .blend, GUI focus/splash dismiss, magenta detect, selection verify R Z 15/-15
(back exact), per step 392x248 PNG + oracle dose=clamp(round((target-cur)/15),-8,8) keys -> R Z (dose*15) Enter +
Ctrl+S -> headless rotation_euler deg verify. 1 collection session, 0 training.
"""
import hashlib
import json
import math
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
from m464_blender_z_collection import CANON_EXT  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m478_blender_rot_asym_collection.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym"
BLEND_DIR = DATA_DIR / "blends"
PNG_DIR = DATA_DIR / "pngs"
MANIFEST = DATA_DIR / "manifest.json"
GEN_PY = SCRATCH / "m478_gen_blends.py"

SEED = 29
N_TASKS = 30
K_KEYS = [2, 3, 4, 5, 6, 7, 8]
ROT_STEP = 15.0
MAX_STEPS = 8
MAX_KEYS_PER_STEP = 8
TOL = 1.0
DEG_TOL = 0.05
IMG_W, IMG_H = 392, 248


def norm_deg(d):
    return ((d + 180.0) % 360.0) - 180.0


def gen_tasks(seed, n, exclude=None):
    rng = random.Random(seed)
    tasks, seen = [], set()
    attempts = 0
    while len(tasks) < n and attempts < 5000:
        attempts += 1
        start = rng.choice(range(-120, 121, 15))
        k = rng.choice(K_KEYS) * rng.choice([-1, 1])
        target = start + 15 * k
        if not (-150 <= target <= 150):
            continue
        pair = (float(start), float(target))
        if pair in seen or (exclude is not None and pair in exclude):
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_deg": float(start), "target_deg": float(target)})
    return tasks


def load_m472_pairs():
    pairs = set()
    old_man = ROOT / "artifacts/computer_use/m5v/sprint3_blender_rot_v1/manifest.json"
    if old_man.exists():
        man = json.loads(old_man.read_text(encoding="utf-8"))
        for t in man.get("tasks", []):
            if t.get("start_deg") is not None and t.get("target_deg") is not None:
                pairs.add((float(t["start_deg"]), float(t["target_deg"])))
    return pairs


def generate_all_blends(tasks, blend_dir):
    blend_dir.mkdir(parents=True, exist_ok=True)
    specs = [(t["task"], float(t["start_deg"]), str(blend_dir / f"task{t['task']:02d}.blend")) for t in tasks]
    code = (
        "import bpy, math, sys\n"
        f"TASKS = {specs!r}\n"
        "for tid, sdeg, dst in TASKS:\n"
        "    try:\n"
        "        bpy.ops.wm.read_factory_settings(use_empty=True)\n"
        "        bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.0, 0.0, 0.0))\n"
        "        cube = bpy.context.active_object\n"
        "        cube.name = 'ProbeCube'\n"
        "        cube.rotation_euler.z = math.radians(float(sdeg))\n"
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
        "        bmat = bpy.data.materials.new('MarkerBlueMat'); bmat.use_nodes = True\n"
        "        bmat.diffuse_color = (0.1, 0.2, 0.9, 1.0)\n"
        "        bbsdf = bmat.node_tree.nodes.get('Principled BSDF')\n"
        "        if bbsdf is not None:\n"
        "            for key in ('Base Color', 'Emission Color', 'Emission'):\n"
        "                if key in bbsdf.inputs:\n"
        "                    try: bbsdf.inputs[key].default_value = (0.1, 0.2, 0.9, 1.0)\n"
        "                    except Exception: pass\n"
        "            if 'Emission Strength' in bbsdf.inputs:\n"
        "                try: bbsdf.inputs['Emission Strength'].default_value = 1.0\n"
        "                except Exception: pass\n"
        "        for nm, mloc in (('MarkerA', (0.9, -0.9, 0.9)), ('MarkerB', (0.9, 0.9, -0.9))):\n"
        "            bpy.ops.mesh.primitive_cube_add(size=0.5, location=mloc)\n"
        "            mk = bpy.context.active_object; mk.name = nm\n"
        "            mk.data.materials.append(bmat)\n"
        "            mk.parent = cube\n"
        "            mk.location = mloc\n"
        "            mk.hide_select = True\n"
        "        cam_data = bpy.data.cameras.new('ProbeCam'); cam_data.type = 'ORTHO'\n"
        "        cam_data.ortho_scale = 8.0\n"
        "        cam = bpy.data.objects.new('ProbeCam', cam_data)\n"
        "        bpy.context.collection.objects.link(cam)\n"
        "        cam.location = (0.0, -6.0, 0.0); cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)\n"
        "        bpy.context.scene.camera = cam\n"
        "        world = bpy.data.worlds.new('ProbeWorld'); world.use_nodes = True\n"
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
        raise SystemExit(f"blend generation failed rc={r.returncode} missing={len(missing)}")
    return len(specs)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_rot_deg(blend):
    expr = ("import bpy, math; o=bpy.data.objects.get('ProbeCube'); "
            "print('PROBEROT', (round(math.degrees(o.rotation_euler.z),4) if o else None))")
    r = subprocess.run([str(BLENDER), "-b", str(blend), "--python-expr", expr],
                       capture_output=True, text=True, timeout=90)
    for line in (r.stdout or "").splitlines():
        if "PROBEROT" in line:
            try:
                return float(line.split("PROBEROT")[1].strip()), r.returncode
            except Exception:
                return None, r.returncode
    return None, r.returncode


def press_rz_deg(deg):
    pyautogui.press("r")
    time.sleep(0.45)
    pyautogui.press("z")
    time.sleep(0.45)
    if deg < 0:
        pyautogui.press("-")
        time.sleep(0.3)
    for ch in str(int(abs(deg))):
        pyautogui.press(ch)
        time.sleep(0.4)
    pyautogui.press("enter")
    time.sleep(0.55)
    pyautogui.hotkey("ctrl", "s")
    time.sleep(1.3)


def move_delta_deg(blend, cur_deg, delta_deg, vx, vy, vw, vh, max_attempts=5):
    attempts = []
    after = None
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
        press_rz_deg(delta_deg)
        after, _ = read_rot_deg(blend)
        diff = norm_deg(after - cur_deg) if (after is not None and cur_deg is not None) else None
        attempts.append({"attempt": att, "click": [cx, cy], "mag": mag, "after_deg": after, "diff": diff})
        if diff is not None and abs(diff - delta_deg) <= DEG_TOL:
            return after, attempts
    return after, attempts


def run_task(spec):
    tid = spec["task"]
    start_deg, target_deg = float(spec["start_deg"]), float(spec["target_deg"])
    blend = BLEND_DIR / f"task{tid:02d}.blend"
    row = {"task": tid, "start_deg": start_deg, "target_deg": target_deg,
           "blend": str(blend.relative_to(ROOT)).replace("\\", "/"),
           "reset_deg": None, "reset_ok": False, "window": None, "focus": {}, "magenta": None,
           "selection": {"attempts": {}, "selected": False}, "steps": [],
           "final_deg": None, "final_err": None, "success": False, "error": None, "remaining_pids": []}
    d0, _ = read_rot_deg(blend)
    row["reset_deg"] = d0
    row["reset_ok"] = bool(d0 is not None and abs(norm_deg(d0 - start_deg)) <= DEG_TOL)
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
        mag, _ = wait_magenta(vx, vy, vw, vh, 10)
        row["magenta"] = mag
        if not (mag and mag["area"] >= 3000):
            row["error"] = "magenta_not_detected"
            return row
        d1, att1 = move_delta_deg(blend, start_deg, ROT_STEP, vx, vy, vw, vh, 5)
        ok1 = bool(d1 is not None and abs(norm_deg(d1 - start_deg) - ROT_STEP) <= DEG_TOL)
        d2, att2 = move_delta_deg(blend, d1 if d1 is not None else start_deg, -ROT_STEP, vx, vy, vw, vh, 5)
        ok2 = bool(d2 is not None and abs(norm_deg(d2 - start_deg)) <= DEG_TOL)
        row["selection"] = {"selected": bool(ok1 and ok2), "deg_plus15": d1, "deg_back": d2,
                            "attempts": {"plus15": att1, "back": att2}}
        if not (ok1 and ok2):
            row["error"] = "selection_failed"
            return row
        d_cur = d2 if d2 is not None else start_deg
        for st in range(1, MAX_STEPS + 1):
            if abs(norm_deg(target_deg - d_cur)) <= TOL:
                break
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
            png = PNG_DIR / f"task{tid:02d}_step{st:02d}.png"
            shot.save(png)
            dose_keys = int(max(-MAX_KEYS_PER_STEP, min(MAX_KEYS_PER_STEP, round((target_deg - d_cur) / ROT_STEP))))
            if dose_keys == 0:
                dose_keys = 1 if target_deg > d_cur else -1
            delta_deg = dose_keys * ROT_STEP
            d_after, att = move_delta_deg(blend, d_cur, delta_deg, vx, vy, vw, vh, 5)
            diff = norm_deg(d_after - d_cur) if d_after is not None else None
            step_row = {"step": st, "png": str(png.relative_to(ROOT)).replace("\\", "/"),
                        "deg_before": d_cur, "target_deg": target_deg, "dose": dose_keys,
                        "deg_after": d_after, "delta_deg": round(diff, 4) if diff is not None else None,
                        "delta_expected": float(delta_deg),
                        "deg_ok": bool(diff is not None and abs(diff - delta_deg) <= DEG_TOL),
                        "err_after": round(abs(norm_deg(target_deg - d_after)), 4) if d_after is not None else None,
                        "attempts": att}
            row["steps"].append(step_row)
            if d_after is None:
                row["error"] = "parse_failed_after_step"
                break
            d_cur = d_after
            if abs(norm_deg(target_deg - d_cur)) <= TOL:
                break
        row["final_deg"] = round(norm_deg(d_cur), 4) if d_cur is not None else None
        row["final_err"] = round(abs(norm_deg(target_deg - d_cur)), 4) if d_cur is not None else None
        row["success"] = bool(row["final_err"] is not None and row["final_err"] <= TOL and 1 <= len(row["steps"]) <= MAX_STEPS)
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
    for old_png in PNG_DIR.glob("task*_step*.png"):
        try:
            old_png.unlink()
        except Exception:
            pass
    old_pairs = load_m472_pairs()
    tasks = gen_tasks(SEED, N_TASKS, old_pairs)
    print(f"[tasks] n={len(tasks)} excluded_m472_pairs={len(old_pairs)}", flush=True)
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
                  f"sel={r['selection']['selected']} steps={len(r['steps'])} final={r['final_deg']} "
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
    deg_bad = [{"task": r["task"], **s} for r in rows for s in r["steps"] if not s["deg_ok"]]
    n_valid = sum(1 for r in rows if r["reset_ok"] and r["magenta"] and r["selection"]["selected"]
                  and r["success"] and r["error"] is None)
    cleanup_ok = len(leftover_all) == 0 and qg_ok
    if n_valid == N_TASKS and not deg_bad and not bad_png and not dup_groups and cleanup_ok:
        verdict = "collected-ok"
    elif n_valid >= 24 and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {"n_tasks": len(rows), "n_valid": n_valid, "n_steps": len(all_steps),
               "n_pngs": len(pngs), "n_unique_pngs": len(hashes), "dup_groups": len(dup_groups),
               "bad_png": len(bad_png), "deg_bad": len(deg_bad),
               "resets_ok": sum(1 for r in rows if r["reset_ok"]),
               "selection_ok": sum(1 for r in rows if r["selection"]["selected"]),
               "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
               "qgis_minimized": qg_min, "qgis_restored": qg_restored, "verdict": verdict}
    manifest = {
        "meta": {"note": "M478 Blender 3D rotation v2 (asymmetric object: magenta ProbeCube + blue child markers A/B "
                         "with hide_select=True) pixel task dataset: 30 tasks seed29; 392x248 observations + numeric "
                         "target_deg; R Z <deg> Enter (15 deg/grid key); headless rotation_euler.z deg verifier; "
                         "oracle dose clamp +-8 keys; ortho_scale 8.0; 1 collection session, 0 training",
                 "axis": "rotation_z_deg_asym", "asymmetric": True, "step_deg": ROT_STEP, "seed": SEED, "n_tasks": N_TASKS,
                 "img_wh": [IMG_W, IMG_H], "tol_deg": TOL, "max_steps": MAX_STEPS,
                 "max_keys_per_step": MAX_KEYS_PER_STEP, "k_keys": K_KEYS, "seconds": round(time.time() - t_all, 1)},
        "summary": summary, "tasks": rows,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok",
           "meta": {"note": "M478 Blender 3D rotation v2 asymmetric-object data collection (30 tasks seed29; 392x248 "
                            "PNGs + numeric target_deg; headless rotation_euler.z verifier; 1 collection session, "
                            "0 train)",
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
