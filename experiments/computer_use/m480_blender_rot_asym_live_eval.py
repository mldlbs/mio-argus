"""M480: live eval of Blender rotation v2 asymmetric-object policy v1 (policy_blender_rot_asym_v1_m479.pt) on 10 tasks seed30.

Prereg: results/paper/M480_PREREG.md
Same rotation protocol as M478/M472 (15-deg grid, R Z <deg> Enter + Ctrl+S, headless rotation_euler deg verify,
hide_select child markers; selection fix Esc/fresh magenta/hover/max5); policy loop <=8 steps: 392x248 screenshot +
target_deg/180 -> pred_deg -> dose=clamp(round((target-pred_deg)/15), -8, 8) -> R Z (dose*15) Enter; stop when
|target-cur| <= 7.5 or dose==0; report success at half-key 7.5 deg and strict 1.0 deg. 0 train, 0 collect.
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
from m472_blender_rot_collection import (  # noqa: E402
    K_KEYS, ROT_STEP, norm_deg, generate_all_blends as gen_rot_blends, read_rot_deg, move_delta_deg,
)

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m480_blender_rot_asym_live_eval.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym"
MANIFEST = DATA_DIR / "manifest.json"
LIVE_DIR = DATA_DIR / "live_m480"
CKPT = DATA_DIR / "policy_blender_rot_asym_v1_m479.pt"
TMP_GEN = SCRATCH / "m480_gen_blends.py"

SEED = 30
N_TASKS = 10
MAX_STEPS = 8
MAX_KEYS = 8
HALFKEY_TOL = 7.5
STRICT_TOL = 1.0
IMG_W, IMG_H = 392, 248


def gen_tasks(seed, n, exclude):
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
        if pair in seen or pair in exclude:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_deg": float(start), "target_deg": float(target)})
    return tasks


def load_existing_pairs():
    pairs = set()
    if MANIFEST.exists():
        man = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for t in man.get("tasks", []):
            if t.get("start_deg") is not None and t.get("target_deg") is not None:
                pairs.add((float(t["start_deg"]), float(t["target_deg"])))
    return pairs


def gen_live_blends(tasks, out_dir):
    # reuse M478 asymmetric generator (ProbeCube + hide_select blue markers) redirecting GEN_PY
    import m478_blender_rot_asym_collection as m478
    old = m478.GEN_PY
    m478.GEN_PY = TMP_GEN
    try:
        return m478.generate_all_blends(tasks, out_dir)
    finally:
        m478.GEN_PY = old


def load_policy():
    if not CKPT.exists():
        raise SystemExit(f"missing checkpoint: {CKPT}")
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    model = PixelPolicyInkscapeXOnly()
    model.load_state_dict(ck["state_dict"])
    model.eval()
    if torch.cuda.is_available():
        model = model.cuda()
    return model, ck, float(ck.get("x_norm", 180.0))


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
    n_gen = gen_live_blends(tasks, LIVE_DIR)
    print(f"[policy] ckpt={CKPT.name} version={ck.get('version')} x_norm={x_norm} existing_pairs={len(existing)} "
          f"eval_tasks={len(tasks)} gen={n_gen}", flush=True)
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
            start_deg, target_deg = float(spec["start_deg"]), float(spec["target_deg"])
            blend = LIVE_DIR / f"task{tid:02d}.blend"
            d0, _ = read_rot_deg(blend)
            reset_ok = bool(d0 is not None and abs(norm_deg(d0 - start_deg)) <= 0.05)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_deg": start_deg, "target_deg": target_deg, "reset_deg": d0,
                   "reset_ok": reset_ok, "window": None, "focus": {}, "magenta": None,
                   "selection": {"selected": False, "attempts": {}}, "steps": [],
                   "final_deg": None, "final_err": None, "halfkey_ok": False, "strict_ok": False,
                   "success": False, "error": None, "remaining_pids": []}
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
                d1, att1 = move_delta_deg(blend, start_deg, ROT_STEP, vx, vy, vw, vh, 5)
                ok1 = bool(d1 is not None and abs(norm_deg(d1 - start_deg) - ROT_STEP) <= 0.05)
                d2, att2 = move_delta_deg(blend, d1 if d1 is not None else start_deg, -ROT_STEP, vx, vy, vw, vh, 5)
                ok2 = bool(d2 is not None and abs(norm_deg(d2 - start_deg)) <= 0.05)
                row["selection"] = {"selected": bool(ok1 and ok2), "deg_plus15": d1, "deg_back": d2,
                                    "attempts": {"plus15": att1, "back": att2}}
                if not (ok1 and ok2):
                    row["error"] = "selection_failed"
                    rows.append(row)
                    continue
                d_cur = d2 if d2 is not None else start_deg
                for st in range(1, MAX_STEPS + 1):
                    if abs(norm_deg(target_deg - d_cur)) <= HALFKEY_TOL:
                        break
                    im = shot_tensor(win["rect"], dev)
                    tf = torch.tensor([[target_deg / x_norm]], dtype=torch.float32, device=dev)
                    with torch.no_grad():
                        pd = model(im, tf)
                    pred_deg = float(pd.item()) * x_norm
                    dose = int(max(-MAX_KEYS, min(MAX_KEYS, round((target_deg - pred_deg) / ROT_STEP))))
                    if dose == 0:
                        break
                    d_after, att = move_delta_deg(blend, d_cur, dose * ROT_STEP, vx, vy, vw, vh, 5)
                    step_row = {"step": st, "pred_deg": round(pred_deg, 3), "action_dose": dose,
                                "before_deg": round(d_cur, 3), "after_deg": d_after,
                                "step_err_after": round(abs(norm_deg(target_deg - d_after)), 3) if d_after is not None else None,
                                "attempts": att}
                    row["steps"].append(step_row)
                    if d_after is None:
                        row["error"] = "parse_failed_after_step"
                        break
                    d_cur = d_after
                    if abs(norm_deg(target_deg - d_cur)) <= HALFKEY_TOL:
                        break
                row["final_deg"] = round(norm_deg(d_cur), 4) if d_cur is not None else None
                row["final_err"] = round(abs(norm_deg(target_deg - d_cur)), 4) if d_cur is not None else None
                row["halfkey_ok"] = bool(row["final_err"] is not None and row["final_err"] <= HALFKEY_TOL)
                row["strict_ok"] = bool(row["final_err"] is not None and row["final_err"] <= STRICT_TOL)
                row["success"] = bool(row["halfkey_ok"] and len(row["steps"]) <= MAX_STEPS)
            except Exception as e:
                row["error"] = repr(e)
            finally:
                kill_pids, remaining = kill_own(own_pid)
                row["remaining_pids"] = remaining
                leftover_all.update(remaining)
            rows.append(row)
            print(f"[task {tid:02d}/10] reset={row['reset_ok']} mag={bool(row['magenta'])} "
                  f"sel={row['selection']['selected']} steps={len(row['steps'])} final={row['final_deg']} "
                  f"err={row['final_err']} half={row['halfkey_ok']} strict={row['strict_ok']} error={row['error']}",
                  flush=True)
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
    n_strict = sum(1 for r in rows if r["strict_ok"])
    selection_ok = sum(1 for r in rows if r["selection"]["selected"])
    restored_ok = bool(resets_ok == N_TASKS and selection_ok == N_TASKS and len(leftover_all) == 0 and qg_ok)
    if n_success >= 8 and restored_ok:
        verdict = "strong"
    elif n_success >= 5:
        verdict = "partial"
    else:
        verdict = "fail"
    total_steps = sum(len(r["steps"]) for r in rows)
    summary = {"n": len(rows), "success_halfkey": n_success, "success_strict": n_strict,
               "restored_ok": restored_ok, "resets_ok": resets_ok, "selection_ok": selection_ok,
               "remaining_pids": sorted(leftover_all), "total_steps": total_steps, "verdict": verdict}
    res = {"status": "ok",
           "meta": {"note": "M480 live pixel-only eval of Blender rotation v2 asymmetric-object policy v1 "
                            "(policy_blender_rot_asym_v1_m479.pt) on 10 new asymmetric rotation tasks seed30 excluding "
                            "M478 pairs; same M478 protocol (hide_select markers); half-key tol 7.5 deg and strict tol "
                            "1.0 deg reported; 0 train/0 collect (no saved screenshots)",
                    "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                    "qgis_restored": qg_restored, "qgis_ok": qg_ok, "ckpt": CKPT.name,
                    "ckpt_version": ck.get("version"), "x_norm": x_norm, "n_blends_generated": n_gen},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
