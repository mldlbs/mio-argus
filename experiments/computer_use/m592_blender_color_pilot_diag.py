"""M592: Blender color-diverse viewport-crop detector diagnostic 2-task pilot (blocking-instrument; seed63 tasks 1-2) capturing 5 frame types:
pre.png, target_template.png, stepXX_post.png, noop_01.png, undo.png. Prereg: results/paper/M592_PREREG.md.
Protocol adapted from m411/m457. 1 collection session, 0 training.
"""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows  # noqa: E402
from m409_blender_third_category_probe import (  # noqa: E402
    BLENDER, focus_fixed, read_blend_x, kill_own,
)
from m544_phase1_collect_prep import APPS, gen_tasks  # noqa: E402

pyautogui.FAILSAFE = False
PALETTE = ["#d33a3a", "#3366cc", "#2e8b57", "#e07b00", "#8e44ad"]  # red, blue, green, orange, purple
GEN_PY = ROOT / "artifacts/computer_use/m5v/blender_scratch/m592_diag_gen_blends.py"


def color_for_task(tid):
    return PALETTE[(int(tid) - 1) % len(PALETTE)]


def hex_to_rgb01(h):
    vals = [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]

    def lin(c):
        return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92
    return [round(lin(c), 4) for c in vals]


CROP_X0F, CROP_X1F = 0.15, 0.85
CROP_Y0F, CROP_Y1F = 0.15, 0.85
DIAG_LOG = []


def detect_saturated(shot_rgb):
    """Hue-agnostic saturated component detector restricted to central viewport crop (exclude UI/toolbars)."""
    a = np.asarray(shot_rgb).astype(np.uint8)
    H, W = a.shape[:2]
    x0, x1 = int(W * CROP_X0F), int(W * CROP_X1F)
    y0, y1 = int(H * CROP_Y0F), int(H * CROP_Y1F)
    sub = a[y0:y1, x0:x1]
    hsv = cv2.cvtColor(sub, cv2.COLOR_RGB2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
    comps = []
    for i in range(1, n):
        x, y, w, h, area = [int(v) for v in stats[i]]
        if area < 500:
            continue
        comps.append({"x": x + x0, "y": y + y0, "w": w, "h": h, "area": area,
                      "cx": round(float(centroids[i][0] + x0), 1), "cy": round(float(centroids[i][1] + y0), 1)})
    comps.sort(key=lambda c: -c["area"])
    return (comps[0] if comps else None), comps[:5]


def generate_all_blends(tasks, blend_dir):
    blend_dir.mkdir(parents=True, exist_ok=True)
    specs = []
    for t in tasks:
        cr, cg, cb = hex_to_rgb01(color_for_task(t["task"]))
        specs.append((t["task"], t["start_x"], cr, cg, cb, str(blend_dir / f"task{t['task']:02d}.blend")))
    code = (
        "import bpy, math, sys\n"
        f"TASKS = {specs!r}\n"
        "for tid, sx, cr, cg, cb, dst in TASKS:\n"
        "    try:\n"
        "        bpy.ops.wm.read_factory_settings(use_empty=True)\n"
        "        bpy.ops.mesh.primitive_cube_add(size=2.0, location=(float(sx), 0.0, 0.0))\n"
        "        cube = bpy.context.active_object\n"
        "        cube.name = 'ProbeCube'\n"
        "        mat = bpy.data.materials.new('ProbeColorMat')\n"
        "        mat.use_nodes = True\n"
        "        mat.diffuse_color = (cr, cg, cb, 1.0)\n"
        "        bsdf = mat.node_tree.nodes.get('Principled BSDF')\n"
        "        if bsdf is not None:\n"
        "            for key in ('Base Color', 'Emission Color', 'Emission'):\n"
        "                if key in bsdf.inputs:\n"
        "                    try: bsdf.inputs[key].default_value = (cr, cg, cb, 1.0)\n"
        "                    except Exception: pass\n"
        "            if 'Emission Strength' in bsdf.inputs:\n"
        "                try: bsdf.inputs['Emission Strength'].default_value = 1.0\n"
        "                except Exception: pass\n"
        "        cube.data.materials.append(mat)\n"
        "        cam_data = bpy.data.cameras.new('ProbeCam')\n"
        "        cam_data.type = 'ORTHO'\n"
        "        cam_data.ortho_scale = 4.0\n"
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
    GEN_PY.parent.mkdir(parents=True, exist_ok=True)
    GEN_PY.write_text(code, encoding="utf-8")
    r = subprocess.run([str(BLENDER), "-b", "-P", str(GEN_PY)], capture_output=True, text=True, timeout=180)
    missing = [p for *_, p in specs if not Path(p).exists()]
    if r.returncode != 0 or missing:
        raise SystemExit(f"blend generation failed rc={r.returncode} missing={len(missing)} out={r.stdout[-300:]} err={r.stderr[-300:]}")
    return len(specs)


def wait_saturated(vx, vy, vw, vh, tries=10):
    mag = None
    for _ in range(tries):
        shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
        mag, comps = detect_saturated(shot)
        DIAG_LOG.append({"vw": vw, "vh": vh,
                         "top": [{"area": c["area"], "x": c["x"], "y": c["y"], "w": c["w"], "h": c["h"],
                                  "cx": c["cx"], "cy": c["cy"]} for c in comps[:3]]})
        if len(DIAG_LOG) > 60:
            del DIAG_LOG[:30]
        if mag and mag["area"] >= 3000:
            return mag, shot
        time.sleep(0.7)
    return mag, None


def press_gxd_retry(delta, vx, vy, vw, vh):
    pyautogui.press("g")
    time.sleep(0.5)
    pyautogui.press("x")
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


def move_delta_retry(blend, x_before, delta, vx, vy, vw, vh, max_attempts=5):
    attempts = []
    x_after = None
    for att in range(1, max_attempts + 1):
        try:
            pyautogui.press("esc")
            time.sleep(0.2)
            pyautogui.press("esc")
            time.sleep(0.2)
        except Exception:
            pass
        mag, _ = wait_saturated(vx, vy, vw, vh, 10)
        if not (mag and mag["area"] >= 3000):
            attempts.append({"attempt": att, "error": "saturated_not_detected"})
            continue
        cx = vx + mag["x"] + mag["w"] // 2
        cy = vy + mag["y"] + mag["h"] // 2
        pyautogui.moveTo(cx, cy, duration=0.25)
        time.sleep(0.3)
        pyautogui.click(cx, cy)
        time.sleep(0.6)
        press_gxd_retry(delta, vx, vy, vw, vh)
        x_after, _ = read_blend_x(blend)
        dx = round(x_after - x_before, 4) if (x_after is not None and x_before is not None) else None
        attempts.append({"attempt": att, "click": [cx, cy], "mag": mag, "x_after": x_after, "dx": dx})
        if dx is not None and abs(dx - delta) <= 0.01:
            return x_after, attempts
    return x_after, attempts




OUT = ROOT / "results/computer_use/m592_blender_color_pilot_diag.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/blender_v1_colordiverse_seed63_diag2"
PNG_DIR = DATA_DIR / "pngs"
BLEND_DIR = ROOT / "artifacts/computer_use/m5v/blender_scratch/m592_diag_blends"
TPL_BLEND_DIR = BLEND_DIR / "target"
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
MAX_STEPS = 8
MAX_UNITS = 8
TOL = 0.25
IMG_W, IMG_H = 392, 248
SEED = 63
N_TASKS = 2


def cap_png(path, win):
    vx, vy, vw, vh = visible_rect(win["rect"])
    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    shot.save(path)
    return path


def setup_blender(own_pid):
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
        return None, None, "no_main_window"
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
    rr = safe_rect(win["hwnd"]) or [120, 80, 1800, 1050]
    win["rect"] = rr
    focus_fixed(win["hwnd"], 4)
    time.sleep(0.4)
    try:
        pyautogui.click(rr[0] + 300, rr[1] + 300)
    except Exception:
        pass
    time.sleep(0.8)
    focus_fixed(win["hwnd"], 3)
    vx, vy, vw, vh = visible_rect(win["rect"])
    mag, _ = wait_saturated(vx, vy, vw, vh, 10)
    if not (mag and mag["area"] >= 3000):
        return win, None, "saturated_not_detected"
    return win, mag, None


def capture_target_template(task):
    tid = task["task"]
    blend = TPL_BLEND_DIR / f"task{tid:02d}.blend"
    path = PNG_DIR / f"task{tid:02d}_target_template.png"
    proc = subprocess.Popen([str(BLENDER), str(blend)])
    own_pid = proc.pid
    try:
        win, mag, err = setup_blender(own_pid)
        if err:
            return {"ok": False, "error": err, "path": None}
        cap_png(path, win)
        return {"ok": True, "error": None, "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                "magenta_area": mag.get("area") if mag else None}
    finally:
        _, rem = kill_own(own_pid)
        time.sleep(0.2)


def collect_task(task):
    tid = task["task"]
    start_x, target_x = float(task["start_x"]), float(task["target_x"])
    blend = BLEND_DIR / f"task{tid:02d}.blend"
    row = {"task": tid, "start_x": start_x, "target_x": target_x,
           "reset_x": None, "reset_ok": False, "selection": {"selected": False, "attempts": {}},
           "steps": [], "pre_png": None, "target_template_png": None,
           "noop_png": None, "undo_png": None, "last_post_png": None,
           "final_x": None, "undo_x": None, "success": False, "error": None, "remaining_pids": []}
    x0, _ = read_blend_x(blend)
    row["reset_x"] = x0
    row["reset_ok"] = bool(x0 is not None and abs(x0 - start_x) <= 0.01)
    proc = subprocess.Popen([str(BLENDER), str(blend)])
    own_pid = proc.pid
    try:
        win, mag, err = setup_blender(own_pid)
        if err:
            row["error"] = err
            return row
        vx, vy, vw, vh = visible_rect(win["rect"])
        x1, att1 = move_delta_retry(blend, start_x, 1, vx, vy, vw, vh, 5)
        ok1 = bool(x1 is not None and abs(x1 - (start_x + 1.0)) <= 0.01)
        x2, att2 = move_delta_retry(blend, x1 if x1 is not None else start_x, -1, vx, vy, vw, vh, 5)
        ok2 = bool(x2 is not None and abs(x2 - start_x) <= 0.01)
        row["selection"] = {"selected": bool(ok1 and ok2), "x_plus1": x1, "x_back": x2,
                            "attempts": {"plus1": len(att1), "back": len(att2)}}
        if not row["selection"]["selected"]:
            row["error"] = "selection_failed"
            return row
        x_cur = start_x
        pre = PNG_DIR / f"task{tid:02d}_pre.png"
        cap_png(pre, win)
        row["pre_png"] = str(pre.relative_to(ROOT)).replace("\\", "/")
        last_delta = 1
        last_post = None
        for st in range(1, MAX_STEPS + 1):
            if abs(target_x - x_cur) <= TOL:
                break
            delta = int(round(target_x - x_cur))
            delta = int(max(-MAX_UNITS, min(MAX_UNITS, delta)))
            if delta == 0:
                delta = 1 if target_x > x_cur else -1
            x_after, att = move_delta_retry(blend, x_cur, delta, vx, vy, vw, vh, 5)
            post = PNG_DIR / f"task{tid:02d}_step{st:02d}_post.png"
            cap_png(post, win)
            step_row = {"step": st, "post_png": str(post.relative_to(ROOT)).replace("\\", "/"),
                        "x_before": x_cur, "x_after": x_after, "dose": delta, "attempts_n": len(att)}
            row["steps"].append(step_row)
            last_delta = delta
            last_post = post
            if x_after is None:
                row["error"] = "parse_failed_after_step"
                break
            x_cur = x_after
            if abs(target_x - x_cur) <= TOL:
                break
        row["final_x"] = x_cur
        row["final_err"] = round(abs(target_x - x_cur), 4)
        # no-op control
        time.sleep(0.8)
        noop = PNG_DIR / f"task{tid:02d}_noop_01.png"
        cap_png(noop, win)
        row["noop_png"] = str(noop.relative_to(ROOT)).replace("\\", "/")
        # undo: opposite of last delta by 1 unit
        undo_delta = -1 if last_delta > 0 else 1
        x_undo, att_u = move_delta_retry(blend, x_cur, undo_delta, vx, vy, vw, vh, 5)
        row["undo_x"] = x_undo
        row["undo_dx"] = round(x_undo - x_cur, 4) if x_undo is not None else None
        undo = PNG_DIR / f"task{tid:02d}_undo.png"
        cap_png(undo, win)
        row["undo_png"] = str(undo.relative_to(ROOT)).replace("\\", "/")
        row["last_post_png"] = str(last_post.relative_to(ROOT)).replace("\\", "/") if last_post else None
        row["success"] = bool(row["final_err"] <= TOL and 1 <= len(row["steps"]) <= MAX_STEPS)
        if row["error"] is None and not row["success"]:
            row["error"] = "final_not_reached"
    except Exception as e:
        row["error"] = repr(e)
    finally:
        _, rem = kill_own(own_pid)
        row["remaining_pids"] = rem
    return row


def generic_center(path):
    img = cv2.imread(str(path))
    if img is None:
        return None
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None
    k = int(np.argmax(stats[1:, cv2.CC_STAT_AREA])) + 1
    if int(stats[k, cv2.CC_STAT_AREA]) < 20:
        return None
    return float(cents[k][0] / img.shape[1])


def gdiff(a, b):
    ia = cv2.imread(str(a))
    ib = cv2.imread(str(b))
    if ia is None or ib is None or ia.shape != ib.shape:
        return None
    return round(float(np.abs(ia.astype(np.float32) - ib.astype(np.float32)).mean()), 3)


def main():
    t_all = time.time()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    app = [a for a in APPS if a["name"] == "blender_v1"][0]
    tasks = gen_tasks(app, SEED, N_TASKS)
    n_start = generate_all_blends(tasks, BLEND_DIR)
    tpl_tasks = [{**t, "start_x": t["target_x"]} for t in tasks]
    n_tpl = generate_all_blends(tpl_tasks, TPL_BLEND_DIR)
    print(f"[gen] tasks={len(tasks)} blends={n_start} tpl_blends={n_tpl}", flush=True)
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
    qg_restored = False
    try:
        for task in tasks:
            r = collect_task(task)
            tpl = capture_target_template(task)
            r["target_template"] = tpl
            r["target_template_png"] = tpl.get("path")
            rows.append(r)
            leftover_all.update(r.get("remaining_pids", []))
            print(f"[task {r['task']:02d}/{N_TASKS}] reset={r['reset_ok']} sel={r['selection']['selected']} "
                  f"steps={len(r['steps'])} final={r['final_x']} target={r['target_x']} undo_x={r['undo_x']} "
                  f"success={r['success']} tpl_ok={tpl['ok']} error={r['error']}", flush=True)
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
        time.sleep(0.6)
        qg_canvas = call({"op": "canvas"}, timeout=5)
    except Exception as e:
        qg_canvas = {"error": repr(e)}
    ext_ok = bool(isinstance(qg_canvas, dict) and isinstance(qg_canvas.get("extent"), list)
                  and all(abs(float(a) - float(b)) < 1e-4 for a, b in zip(qg_canvas["extent"], CANON_EXT)))
    qg_ok = bool(isinstance(qg_canvas, dict) and qg_canvas.get("ok")
                 and abs(float(qg_canvas.get("scale", 0)) - CANON_SCALE) < 0.01 and ext_ok
                 and (not qg_min or qg_restored))
    pngs = sorted(PNG_DIR.glob("task*.png"))
    hashes = {}
    bad_png = []
    for p in pngs:
        try:
            im = cv2.imread(str(p))
            if im is None or im.shape[1] != IMG_W or im.shape[0] != IMG_H or float(im.std()) < 1.0:
                bad_png.append(p.name)
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            hashes.setdefault(h, []).append(p.name)
        except Exception:
            bad_png.append(p.name)
    accidental_dup = []
    intentional_dup = 0
    for names in hashes.values():
        if len(names) <= 1:
            continue
        ok_identity = (len(names) == 2 and any("_noop_" in n for n in names)
                       and any("_post.png" in n for n in names))
        if ok_identity:
            intentional_dup += 1
        else:
            accidental_dup.append(names)
    success_tol = []
    fin, tpls = [], []
    noop_diffs, changed_diffs, undo_diffs = [], [], []
    for r in rows:
        if not r.get("success"):
            continue
        tplp = ROOT / r["target_template_png"] if r.get("target_template_png") else None
        lastp = ROOT / r["last_post_png"] if r.get("last_post_png") else None
        cfin = generic_center(lastp) if lastp and lastp.exists() else None
        ctpl = generic_center(tplp) if tplp and tplp.exists() else None
        if cfin is not None and ctpl is not None:
            fin.append(cfin)
            tpls.append(ctpl)
            success_tol.append({"task": r["task"], "c_final": round(cfin, 4), "c_target": round(ctpl, 4),
                                "abs_diff": round(abs(cfin - ctpl), 4),
                                "success_tol0004": bool(abs(cfin - ctpl) <= 0.004)})
        if r.get("noop_png") and lastp and lastp.exists():
            nd = gdiff(lastp, ROOT / r["noop_png"])
            if nd is not None:
                noop_diffs.append(nd)
        if r.get("undo_png") and lastp and lastp.exists():
            ud = gdiff(lastp, ROOT / r["undo_png"])
            if ud is not None:
                undo_diffs.append(ud)
        step_posts = [ROOT / s["post_png"] for s in r["steps"] if s.get("post_png")]
        for a, b in zip(step_posts, step_posts[1:]):
            d = gdiff(a, b)
            if d is not None:
                changed_diffs.append(d)
    n_ok = sum(1 for x in success_tol if x["success_tol0004"])
    wrong = [abs(fin[i] - tpls[j]) for i in range(len(fin)) for j in range(len(tpls)) if i != j]
    wrong_fp = sum(1 for x in wrong if x <= 0.004)
    n_valid = sum(1 for r in rows if r["reset_ok"] and r["selection"]["selected"] and r["success"]
                  and r["error"] is None and r.get("target_template") and r["target_template"]["ok"])
    cleanup_ok = len(leftover_all) == 0 and qg_ok
    frame_types_ok = all(
        (r.get("pre_png") and r.get("target_template_png") and r.get("noop_png") and r.get("undo_png")
         and len(r.get("steps", [])) >= 1) for r in rows if r.get("success"))
    if n_valid == N_TASKS and not bad_png and not accidental_dup and cleanup_ok and frame_types_ok:
        verdict = "collected-ok"
    elif n_valid >= 15 and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {
        "n_tasks": len(rows), "n_valid": n_valid, "n_steps": sum(len(r["steps"]) for r in rows),
        "n_pngs": len(pngs), "n_unique_pngs": len(hashes),
        "duplicate_groups_total": len([v for v in hashes.values() if len(v) > 1]),
        "intentional_noop_post_dups": intentional_dup, "accidental_dup_groups": len(accidental_dup),
        "bad_png": len(bad_png), "frame_types_ok": frame_types_ok,
        "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored,
        "generic_calibration": {
            "n_success_checked": len(success_tol),
            "success_tol0004_rate": round(n_ok / max(1, len(success_tol)), 4),
            "abs_center_diff_median": round(float(np.median([x["abs_diff"] for x in success_tol])), 4) if success_tol else None,
            "abs_center_diff_max": round(max([x["abs_diff"] for x in success_tol]), 4) if success_tol else None,
            "noop_diff_median": round(float(np.median(noop_diffs)), 3) if noop_diffs else None,
            "noop_diff_max": round(max(noop_diffs), 3) if noop_diffs else None,
            "changed_diff_median": round(float(np.median(changed_diffs)), 3) if changed_diffs else None,
            "undo_diff_median": round(float(np.median(undo_diffs)), 3) if undo_diffs else None,
            "wrong_template_n": len(wrong),
            "wrong_template_false_positive": wrong_fp,
            "wrong_template_fpr": round(wrong_fp / len(wrong), 4) if wrong else None,
        },
        "verdict": verdict,
    }
    manifest = {
        "meta": {"note": "M592 H' Phase-1 Blender v1 Task A dataset: 20 tasks seed63; frames pre/target_template/stepXX_post/noop_01/undo; "
                         "x/target in manifest for audit only; policy input/feedback must use pixels only; 1 collect session, 0 train",
                 "seed": SEED, "n_tasks": N_TASKS, "img_wh": [IMG_W, IMG_H], "step_unit": 1.0, "tol": TOL,
                 "max_steps": MAX_STEPS, "max_units": MAX_UNITS, "seconds": round(time.time() - t_all, 1)},
        "summary": summary, "tasks": rows,
    }
    (DATA_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok", "meta": {"note": "M592 Blender color-diverse viewport-crop diagnostic", "seconds": round(time.time() - t_all, 1),
                                     "manifest": str((DATA_DIR / "manifest.json").relative_to(ROOT)).replace("\\", "/")},
           "summary": summary, "tasks": rows}
    res["diag_log"] = DIAG_LOG
    res["diag_crop_fracs"] = [CROP_X0F, CROP_X1F, CROP_Y0F, CROP_Y1F]
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[elapsed]", round(time.time() - t_all, 1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
