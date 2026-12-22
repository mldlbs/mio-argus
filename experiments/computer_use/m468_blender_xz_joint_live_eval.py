"""M468: live eval of joint Blender x+z policy (policy_blender_xz_joint_m467.pt) on 10 x + 10 z tasks seed26.

Prereg: results/paper/M468_PREREG.md
x template: ortho_scale 4.0, G X dose; z template: ortho_scale 16.0, G Z dose; selection fix (Esc/fresh magenta/
hover/max5); policy loop <=8 steps: 392x248 screenshot + target/20 -> pred -> dose clamp +-8 -> G <axis> dose Enter
+ Ctrl+S -> headless location verify; success |final-target|<=0.25. 0 train, 0 collect.
"""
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
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows  # noqa: E402
from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly  # noqa: E402
from m409_blender_third_category_probe import BLENDER, SCRATCH, focus_fixed, kill_own  # noqa: E402
from m411_blender_v1_collection import wait_magenta  # noqa: E402
from m464_blender_z_collection import CANON_EXT  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m468_blender_xz_joint_live_eval.json"
X_MAN = ROOT / "artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json"
Z_MAN = ROOT / "artifacts/computer_use/m5v/sprint3_blender_z_v1/manifest.json"
X_DIR = SCRATCH / "m468_live_x"
Z_DIR = ROOT / "artifacts/computer_use/m5v/sprint3_blender_z_v1/live_m468"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint3_blender_v1/policy_blender_xz_joint_m467.pt"

SEED_X = 26
SEED_Z = 26
N_PER = 10
MAX_STEPS = 8
MAX_UNITS = 8
TOL = 0.25
IMG_W, IMG_H = 392, 248
K_CHOICES = [2, 3, 4, 5, 6, 7, 8, 10, 12]


def gen_tasks_axis(seed, n, axis, exclude):
    rng = random.Random(seed)
    tasks, seen = [], set()
    attempts = 0
    lo_s, hi_s = (-6, 6) if axis == "x" else (-4, 4)
    lo_t, hi_t = (-8, 8) if axis == "x" else (-6, 6)
    while len(tasks) < n and attempts < 5000:
        attempts += 1
        start = rng.randint(lo_s, hi_s)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + k
        if not (lo_t <= target <= hi_t):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in exclude:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start": float(start), "target": float(target)})
    return tasks


def exclude_pairs(man_path, skey, tkey):
    pairs = set()
    if man_path.exists():
        man = json.loads(man_path.read_text(encoding="utf-8"))
        for t in man.get("tasks", []):
            if t.get(skey) is not None and t.get(tkey) is not None:
                pairs.add((float(t[skey]), float(t[tkey])))
    return pairs


def generate_blends(tasks, axis, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    specs = [(t["task"], t["start"], str(out_dir / f"task{t['task']:02d}.blend")) for t in tasks]
    if axis == "x":
        loc = "(float(sv), 0.0, 0.0)"
        ortho = 4.0
    else:
        loc = "(0.0, 0.0, float(sv))"
        ortho = 16.0
    code = (
        "import bpy, math, sys\n"
        f"TASKS = {specs!r}\n"
        "for tid, sv, dst in TASKS:\n"
        "    try:\n"
        "        bpy.ops.wm.read_factory_settings(use_empty=True)\n"
        f"        bpy.ops.mesh.primitive_cube_add(size=2.0, location={loc})\n"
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
        "        cam_data = bpy.data.cameras.new('ProbeCam'); cam_data.type = 'ORTHO'\n"
        f"        cam_data.ortho_scale = {ortho}\n"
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
    gen_py = out_dir / "gen_blends.py"
    gen_py.write_text(code, encoding="utf-8")
    r = subprocess.run([str(BLENDER), "-b", "-P", str(gen_py)], capture_output=True, text=True, timeout=180)
    missing = [p for _, _, p in specs if not Path(p).exists()]
    if r.returncode != 0 or missing:
        raise SystemExit(f"blend generation failed axis={axis} rc={r.returncode} missing={len(missing)}")
    return len(specs)


def read_axis(blend, axis):
    attr = "location.x" if axis == "x" else "location.z"
    expr = f"import bpy; o=bpy.data.objects.get('ProbeCube'); print('PROBEVAL', (round(o.{attr},4) if o else None))"
    r = subprocess.run([str(BLENDER), "-b", str(blend), "--python-expr", expr],
                       capture_output=True, text=True, timeout=90)
    for line in (r.stdout or "").splitlines():
        if "PROBEVAL" in line:
            try:
                return float(line.split("PROBEVAL")[1].strip()), r.returncode
            except Exception:
                return None, r.returncode
    return None, r.returncode


def press_g_axis(delta, axis):
    pyautogui.press("g")
    time.sleep(0.5)
    pyautogui.press(axis)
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


def move_delta_axis(blend, axis, cur_before, delta, vx, vy, vw, vh, max_attempts=5):
    attempts = []
    cur_after = None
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
        press_g_axis(delta, axis)
        cur_after, _ = read_axis(blend, axis)
        d = round(cur_after - cur_before, 4) if (cur_after is not None and cur_before is not None) else None
        attempts.append({"attempt": att, "click": [cx, cy], "mag": mag, "after": cur_after, "delta": d})
        if d is not None and abs(d - delta) <= 0.01:
            return cur_after, attempts
    return cur_after, attempts


def shot_tensor(rect, dev):
    vx, vy, vw, vh = visible_rect(rect)
    im = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1).unsqueeze(0).to(dev)


def run_task(spec, axis, out_dir, model, x_norm, dev):
    tid = spec["task"]
    start_v, target_v = float(spec["start"]), float(spec["target"])
    blend = out_dir / f"task{tid:02d}.blend"
    v0, _ = read_axis(blend, axis)
    reset_ok = bool(v0 is not None and abs(v0 - start_v) <= 0.01)
    row = {"axis": axis, "task": tid, "start": start_v, "target": target_v, "reset": v0, "reset_ok": reset_ok,
           "window": None, "focus": {}, "magenta": None, "selection": {"selected": False, "attempts": {}},
           "steps": [], "final": None, "final_err": None, "success": False, "error": None, "remaining_pids": []}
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
        v1, att1 = move_delta_axis(blend, axis, start_v, 1, vx, vy, vw, vh, 5)
        ok1 = bool(v1 is not None and abs(v1 - (start_v + 1.0)) <= 0.01)
        v2, att2 = move_delta_axis(blend, axis, v1 if v1 is not None else start_v, -1, vx, vy, vw, vh, 5)
        ok2 = bool(v2 is not None and abs(v2 - start_v) <= 0.01)
        row["selection"] = {"selected": bool(ok1 and ok2), "plus1": v1, "back": v2,
                            "attempts": {"plus1": att1, "back": att2}}
        if not (ok1 and ok2):
            row["error"] = "selection_failed"
            return row
        v_cur = start_v
        for st in range(1, MAX_STEPS + 1):
            if abs(target_v - v_cur) <= TOL:
                break
            im = shot_tensor(win["rect"], dev)
            tf = torch.tensor([[target_v / x_norm]], dtype=torch.float32, device=dev)
            with torch.no_grad():
                pv = model(im, tf)
            pred = float(pv.item()) * x_norm
            dose = int(max(-MAX_UNITS, min(MAX_UNITS, round(target_v - pred))))
            v_after, att = move_delta_axis(blend, axis, v_cur, dose, vx, vy, vw, vh, 5)
            step_row = {"step": st, "pred": round(pred, 4), "action_dose": dose,
                        "before": v_cur, "after": v_after,
                        "step_err_after": round(abs(target_v - v_after), 4) if v_after is not None else None,
                        "attempts": att}
            row["steps"].append(step_row)
            if v_after is None:
                row["error"] = "parse_failed_after_step"
                break
            v_cur = v_after
            if abs(target_v - v_cur) <= TOL:
                break
        row["final"] = v_cur
        row["final_err"] = round(abs(target_v - v_cur), 4)
        row["success"] = bool(row["final_err"] <= TOL and len(row["steps"]) <= MAX_STEPS)
    except Exception as e:
        row["error"] = repr(e)
    finally:
        kill_pids, remaining = kill_own(own_pid)
        row["remaining_pids"] = remaining
    return row


def main():
    t_all = time.time()
    X_DIR.mkdir(parents=True, exist_ok=True)
    Z_DIR.mkdir(parents=True, exist_ok=True)
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    model = PixelPolicyInkscapeXOnly()
    model.load_state_dict(ck["state_dict"])
    model.eval()
    if torch.cuda.is_available():
        model = model.cuda()
    dev = next(model.parameters()).device
    x_norm = float(ck.get("x_norm", 20.0))
    x_tasks = gen_tasks_axis(SEED_X, N_PER, "x", exclude_pairs(X_MAN, "start_x", "target_x"))
    z_tasks = gen_tasks_axis(SEED_Z, N_PER, "z", exclude_pairs(Z_MAN, "start_z", "target_z"))
    print(f"[policy] ckpt={CKPT.name} templates={ck.get('templates')} x_norm={x_norm} x_tasks={len(x_tasks)} z_tasks={len(z_tasks)}",
          flush=True)
    print(f"[gen] x blends={generate_blends(x_tasks, 'x', X_DIR)} z blends={generate_blends(z_tasks, 'z', Z_DIR)}", flush=True)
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
        for axis, tasks, out_dir in (("x", x_tasks, X_DIR), ("z", z_tasks, Z_DIR)):
            for spec in tasks:
                r = run_task(spec, axis, out_dir, model, x_norm, dev)
                rows.append(r)
                leftover_all.update(r["remaining_pids"])
                print(f"[{axis} task {r['task']:02d}/10] reset={r['reset_ok']} mag={bool(r['magenta'])} "
                      f"sel={r['selection']['selected']} steps={len(r['steps'])} final={r['final']} "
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
    summ = {}
    overall_ok = True
    for axis in ("x", "z"):
        ar = [r for r in rows if r["axis"] == axis]
        n_success = sum(1 for r in ar if r["success"])
        resets = sum(1 for r in ar if r["reset_ok"])
        sels = sum(1 for r in ar if r["selection"]["selected"])
        steps = sum(len(r["steps"]) for r in ar)
        ok_axis = bool(n_success >= 8 and resets == N_PER and sels == N_PER)
        overall_ok = overall_ok and ok_axis
        v = "strong" if (n_success >= 8 and resets == N_PER and sels == N_PER and len(leftover_all) == 0 and qg_ok) \
            else ("partial" if n_success >= 6 else "fail")
        summ[axis] = {"n": len(ar), "success": n_success, "resets_ok": resets, "selection_ok": sels,
                      "total_steps": steps, "verdict": v}
    restored_ok = bool(len(leftover_all) == 0 and qg_ok)
    if summ["x"]["verdict"] == "strong" and summ["z"]["verdict"] == "strong" and restored_ok:
        verdict = "strong"
    elif overall_ok and restored_ok:
        verdict = "strong"
    elif (summ["x"]["success"] >= 6 and summ["z"]["success"] >= 6):
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {"n": len(rows), "x": summ["x"], "z": summ["z"], "restored_ok": restored_ok,
               "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok, "verdict": verdict}
    res = {"status": "ok",
           "meta": {"note": "M468 live pixel-only eval of joint Blender x+z policy policy_blender_xz_joint_m467.pt "
                            "on 10 x tasks seed26 + 10 z tasks seed26 (excluding M411/M464 pairs); same M411/M464 "
                            "protocols with selection fix; 0 train/0 collect (no saved screenshots)",
                    "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                    "qgis_restored": qg_restored, "ckpt": CKPT.name, "templates": ck.get("templates"),
                    "x_norm": x_norm},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
