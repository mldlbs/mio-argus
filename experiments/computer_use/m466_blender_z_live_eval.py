"""M466: live pixel-only eval of Blender z-axis policy v1 (policy_blender_z_v1_m465.pt) on 10 new z tasks seed25.

Prereg: results/paper/M466_PREREG.md
Same z protocol as M464: generate 10 fresh .blend (magenta ProbeCube at (0,0,start_z), ortho_scale 16.0); per task
GUI focus/splash dismiss, magenta detect, selection verify G Z 1/-1 (Esc/fresh magenta/hover/max5), policy loop
<=8 steps: 392x248 screenshot (memory only) + target_z/20 -> pred_z -> dose=clamp(round(target_z-pred_z),-8,8) ->
G Z dose Enter -> Ctrl+S -> headless read location.z; success |z-target|<=0.25. 0 train, 0 collect.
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
from m464_blender_z_collection import (  # noqa: E402
    K_CHOICES, generate_all_blends, read_z, move_delta_z, CANON_EXT,
)

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m466_blender_z_live_eval.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint3_blender_z_v1"
MANIFEST = DATA_DIR / "manifest.json"
LIVE_DIR = DATA_DIR / "live_m466"
CKPT = DATA_DIR / "policy_blender_z_v1_m465.pt"

SEED = 25
N_TASKS = 10
MAX_STEPS = 8
MAX_UNITS = 8
TOL = 0.25
IMG_W, IMG_H = 392, 248


def gen_tasks(seed, n, exclude):
    rng = random.Random(seed)
    tasks, seen = [], set()
    attempts = 0
    while len(tasks) < n and attempts < 5000:
        attempts += 1
        start = rng.randint(-4, 4)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + k
        if not (-6 <= target <= 6):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in exclude:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_z": float(start), "target_z": float(target)})
    return tasks


def load_existing_pairs():
    pairs = set()
    if MANIFEST.exists():
        man = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for t in man.get("tasks", []):
            if t.get("start_z") is not None and t.get("target_z") is not None:
                pairs.add((float(t["start_z"]), float(t["target_z"])))
    return pairs


def load_policy():
    if not CKPT.exists():
        raise SystemExit(f"missing checkpoint: {CKPT}")
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    model = PixelPolicyInkscapeXOnly()
    model.load_state_dict(ck["state_dict"])
    model.eval()
    if torch.cuda.is_available():
        model = model.cuda()
    return model, ck, float(ck.get("x_norm", 20.0))


def shot_tensor(rect, dev):
    vx, vy, vw, vh = visible_rect(rect)
    im = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1).unsqueeze(0).to(dev)


def main():
    t_all = time.time()
    LIVE_DIR.mkdir(parents=True, exist_ok=True)
    model, ck, x_norm = load_policy()
    dev = next(model.parameters()).device
    existing = load_existing_pairs()
    tasks = gen_tasks(SEED, N_TASKS, existing)
    n_gen = generate_all_blends(tasks, LIVE_DIR)
    print(f"[policy] ckpt={CKPT.name} version={ck.get('version')} axis={ck.get('axis')} x_norm={x_norm} "
          f"existing_pairs={len(existing)} eval_tasks={len(tasks)} gen={n_gen}", flush=True)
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
    resets_ok = 0
    try:
        for spec in tasks:
            tid = spec["task"]
            start_z, target_z = float(spec["start_z"]), float(spec["target_z"])
            blend = LIVE_DIR / f"task{tid:02d}.blend"
            z0, _ = read_z(blend)
            reset_ok = bool(z0 is not None and abs(z0 - start_z) <= 0.01)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_z": start_z, "target_z": target_z, "reset_z": z0, "reset_ok": reset_ok,
                   "window": None, "focus": {}, "magenta": None,
                   "selection": {"selected": False, "attempts": {}},
                   "steps": [], "final_z": None, "final_err": None, "success": False, "error": None,
                   "remaining_pids": []}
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
                    rows.append(row)
                    continue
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
                    rows.append(row)
                    continue
                z1, att1 = move_delta_z(blend, start_z, 1, vx, vy, vw, vh, 5)
                ok1 = bool(z1 is not None and abs(z1 - (start_z + 1.0)) <= 0.01)
                z2, att2 = move_delta_z(blend, z1 if z1 is not None else start_z, -1, vx, vy, vw, vh, 5)
                ok2 = bool(z2 is not None and abs(z2 - start_z) <= 0.01)
                row["selection"] = {"selected": bool(ok1 and ok2), "z_plus1": z1, "z_back": z2,
                                    "attempts": {"plus1": att1, "back": att2}}
                if not (ok1 and ok2):
                    row["error"] = "selection_failed"
                    rows.append(row)
                    continue
                z_cur = start_z
                for st in range(1, MAX_STEPS + 1):
                    if abs(target_z - z_cur) <= TOL:
                        break
                    im = shot_tensor(win["rect"], dev)
                    tf = torch.tensor([[target_z / x_norm]], dtype=torch.float32, device=dev)
                    with torch.no_grad():
                        pz = model(im, tf)
                    pred_z = float(pz.item()) * x_norm
                    dose = int(max(-MAX_UNITS, min(MAX_UNITS, round(target_z - pred_z))))
                    z_after, att = move_delta_z(blend, z_cur, dose, vx, vy, vw, vh, 5)
                    step_row = {"step": st, "pred_z": round(pred_z, 4), "action_dose": dose,
                                "z_before": z_cur, "z_after": z_after,
                                "step_err_after": round(abs(target_z - z_after), 4) if z_after is not None else None,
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
                row["success"] = bool(row["final_err"] <= TOL and len(row["steps"]) <= MAX_STEPS)
            except Exception as e:
                row["error"] = repr(e)
            finally:
                kill_pids, remaining = kill_own(own_pid)
                row["remaining_pids"] = remaining
                leftover_all.update(remaining)
            rows.append(row)
            print(f"[task {tid:02d}/10] reset={row['reset_ok']} mag={bool(row['magenta'])} "
                  f"sel={row['selection']['selected']} steps={len(row['steps'])} final={row['final_z']} "
                  f"err={row['final_err']} success={row['success']} error={row['error']}", flush=True)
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
    n_success = sum(1 for r in rows if r["success"])
    selection_ok = sum(1 for r in rows if r["selection"]["selected"])
    restored_ok = bool(resets_ok == N_TASKS and selection_ok == N_TASKS and len(leftover_all) == 0 and qg_ok)
    if n_success >= 8 and restored_ok:
        verdict = "strong"
    elif n_success >= 6 and restored_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    total_steps = sum(len(r["steps"]) for r in rows)
    summary = {"n": len(rows), "success": n_success, "restored_ok": restored_ok,
               "resets_ok": resets_ok, "selection_ok": selection_ok,
               "remaining_pids": sorted(leftover_all), "total_steps": total_steps, "verdict": verdict}
    res = {"status": "ok",
           "meta": {"note": "M466 live pixel-only eval of Blender z-axis policy v1 (policy_blender_z_v1_m465.pt) on "
                            "10 new z tasks seed25 excluding M464 pairs; same z protocol; 0 train/0 collect (no saved "
                            "dataset screenshots)",
                    "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                    "qgis_restored": qg_restored, "qgis_ok": qg_ok, "ckpt": CKPT.name,
                    "ckpt_version": ck.get("version"), "axis": ck.get("axis"), "x_norm": x_norm,
                    "n_blends_generated": n_gen},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
