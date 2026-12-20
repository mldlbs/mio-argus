"""M390: Sprint 3E live pixel-only eval of M389 single-head v6 policy (seed 4247).

Prereg: results/paper/M390_PREREG.md
Same protocol as M387 (392x248 input, fixed '5' viewport, strengthened foreground focus, same dose formula)
but uses policy_single_head_v6_m389.pt (PixelPolicyInkscapeXOnly, 127,009 params, trained on M375 expanded
near-target pairs + M386 closed-loop pre/post images). 10 new tasks seed4247 excluding all prior pairs
(manifests v1-v4 + M386 closed-loop + seeds 4242-4246). 0 training, 0 collection.
"""
import ctypes
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import parse_rect, find_qgis_window  # noqa: E402
from m374_inkscape_v3_collection import central_red_component  # noqa: E402
from m375_inkscape_v4_collection import find_main_window  # noqa: E402
from m376_train_inkscape_pixel_policy_v2 import signed_dose, IMG_W, IMG_H, STEP, TOL, X_MIN, X_MAX  # noqa: E402
from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly  # noqa: E402

OUT = ROOT / "results/computer_use/m390_sprint3e_live_single_head_v6_eval.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4"
CKPT = DATA_DIR / "policy_single_head_v6_m389.pt"
TRAIN_RES = ROOT / "results/computer_use/m389_single_head_v6_joint.json"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
QGIS_PID = 7508
SEED = 4247
N_TASKS = 10
MAX_STEPS = 8
MIN_VIS_W, MIN_VIS_H = 900, 600
MIN_RED_AREA = 15000
K_CHOICES = [6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]
SVG_TMPL = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300">
  <rect id="probe_rect" x="{x}" y="40" width="180" height="120" fill="#d33a3a" stroke="#222" stroke-width="4"/>
  <circle id="probe_circle" cx="280" cy="180" r="70" fill="#3366cc" stroke="#111" stroke-width="4"/>
</svg>
"""


def base_manifest_pairs():
    pairs = set()
    for rel in ("artifacts/computer_use/m5v/sprint2_inkscape_arrow/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v2/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_closed_loop/manifest.json"):
        mp = ROOT / rel
        if mp.exists():
            try:
                man = json.loads(mp.read_text(encoding="utf-8"))
                for t in man.get("tasks", []):
                    if t.get("start_x") is not None and t.get("target_x") is not None:
                        pairs.add((float(t["start_x"]), float(t["target_x"])))
            except Exception:
                pass
    return pairs


def gen_tasks(seed, n, exclude):
    rng = random.Random(seed)
    tasks = []
    seen = set()
    attempts = 0
    while len(tasks) < n and attempts < 5000:
        attempts += 1
        start = rng.randint(16, 196)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + 2 * k
        if not (10 <= target <= 210):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in exclude:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks


def build_tasks():
    pairs = base_manifest_pairs()
    for seed in (4242, 4243, 4244, 4245, 4246):
        ev = gen_tasks(seed, 10, pairs)
        pairs |= {(t["start_x"], t["target_x"]) for t in ev}
    tasks = gen_tasks(SEED, N_TASKS, pairs)
    return tasks, len(pairs)


def load_policy():
    if not CKPT.exists():
        raise SystemExit(f"missing policy checkpoint: {CKPT}")
    if not TRAIN_RES.exists():
        raise SystemExit(f"missing M377 result: {TRAIN_RES}")
    tr = json.loads(TRAIN_RES.read_text(encoding="utf-8"))
    if tr.get("verdict") != "3d-ok":
        raise SystemExit(f"M389 verdict not usable for live eval: {tr.get('verdict')}")
    if not tr.get("comparison_to_m385_m388", {}).get("adopted_v6"):
        raise SystemExit(f"M389 v6 not adopted: {tr.get('comparison_to_m385_m388')}")
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    model = PixelPolicyInkscapeXOnly()
    model.load_state_dict(ck["state_dict"])
    model.eval()
    if torch.cuda.is_available():
        model = model.cuda()
    return model, tr, float(ck.get("x_norm", 400.0))


def shot_tensor(rect):
    vx, vy, vw, vh = visible_rect(rect)
    im = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1)


def focus_window(hwnd, max_attempts=4):
    info = {"fg_before": int(win32gui.GetForegroundWindow()), "attempts": 0}
    try:
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    except Exception:
        pass
    try:
        win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0,
                              win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW)
    except Exception:
        pass
    r = safe_rect(hwnd) or [0, 0, 1200, 800]
    wx, wy, ww, wh = r
    for attempt in range(1, max_attempts + 1):
        info["attempts"] = attempt
        if win32gui.GetForegroundWindow() == hwnd:
            break
        try:
            win32gui.SetForegroundWindow(hwnd)
        except Exception:
            pass
        try:
            ctypes.windll.user32.SwitchToThisWindow(hwnd, True)
        except Exception:
            pass
        time.sleep(0.25)
        if win32gui.GetForegroundWindow() == hwnd:
            break
        try:
            pyautogui.click(wx + ww // 2, max(6, min(wy + 14, 20)))
        except Exception:
            pass
        time.sleep(0.3)
    fg = int(win32gui.GetForegroundWindow())
    info["fg_after"] = fg
    info["fg_ok"] = bool(fg == hwnd)
    return info


def main():
    t_all = time.time()
    model, tr, x_norm = load_policy()
    tasks, n_existing = build_tasks()
    dev = next(model.parameters()).device
    print(f"[policy] M389 verdict={tr.get('verdict')} adopted_v6={tr.get('comparison_to_m385_m388',{}).get('adopted_v6')} "
          f"params={tr.get('meta',{}).get('params')} x_norm={x_norm} "
          f"existing_pairs={n_existing} eval_tasks={len(tasks)}", flush=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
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
    qg_restored = False
    try:
        for spec in tasks:
            tid = spec["task"]
            start_x, target_x = float(spec["start_x"]), float(spec["target_x"])
            svg = SCRATCH / f"m390_live_task{tid:02d}.svg"
            svg.write_text(SVG_TMPL.format(x=int(round(start_x))), encoding="utf-8")
            r0 = parse_rect(svg)
            reset_ok = bool(r0.get("ok") and r0.get("x") == start_x)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_x": start_x, "target_x": target_x, "reset_ok": reset_ok,
                   "window_wait_s": None, "fg": {}, "selection": {"attempts": 0, "selected": False, "back_ok": False},
                   "steps": [], "final_x": None, "final_err": None, "success": False, "error": None}
            proc = subprocess.Popen([str(EXE), str(svg)])
            own_pid = proc.pid
            win = None
            x_cur = start_x
            try:
                pids = {own_pid} | descendants(own_pid)
                win = find_main_window(pids, timeout=12.0)
                if not win:
                    row["error"] = "main_window_not_found"
                    rows.append(row)
                    continue
                row["window_wait_s"] = win.get("wait_s")
                row["window_rect"] = win.get("rect")
                fg0 = focus_window(win["hwnd"], 4)
                row["fg"]["start"] = fg0
                time.sleep(0.3)
                wx, wy, ww, wh = win["rect"]
                vx, vy, vw, vh = visible_rect(win["rect"])
                pyautogui.click(vx + 120, vy + vh // 2)
                time.sleep(0.25)
                pyautogui.press("5")
                time.sleep(0.65)
                rr = safe_rect(win["hwnd"])
                if rr:
                    vr2 = visible_rect(rr)
                    if vr2[2] >= MIN_VIS_W and vr2[3] >= MIN_VIS_H:
                        win["rect"] = rr
                    else:
                        pids = {own_pid} | descendants(own_pid)
                        w2 = find_main_window(pids, timeout=4.0)
                        if w2:
                            win = w2
                vx, vy, vw, vh = visible_rect(win["rect"])
                selected = False
                for attempt in range(1, 4):
                    row["selection"]["attempts"] = attempt
                    fga = focus_window(win["hwnd"], 4)
                    row["fg"][f"sel_attempt{attempt}"] = fga
                    time.sleep(0.25)
                    info = None
                    for _ in range(4):
                        cand, _ = central_red_component(win["rect"])
                        if cand is not None and cand.get("largest_area", 0) >= MIN_RED_AREA:
                            info = cand
                            break
                        time.sleep(0.6)
                    if info is None:
                        time.sleep(0.6)
                        continue
                    if attempt == 2 and info.get("bbox_crop"):
                        bx, by, bw, bh = info["bbox_crop"]
                        cl = info["crop_local"]
                        vx, vy, vw, vh = visible_rect(win["rect"])
                        cx = vx + cl[0] + bx + bw // 2
                        cy = vy + cl[1] + by + bh // 2
                        row["selection"]["click_mode"] = "bbox_center"
                    else:
                        cx, cy = info["center_global"]
                        row["selection"]["click_mode"] = "centroid"
                    row["selection"]["red_area"] = info.get("largest_area")
                    row["selection"]["click_pos"] = [cx, cy]
                    pyautogui.click(cx, cy)
                    time.sleep(0.3)
                    pyautogui.moveTo(vx + 30, vy + vh - 60)
                    time.sleep(0.2)
                    pyautogui.press("right")
                    time.sleep(0.25)
                    pyautogui.hotkey("ctrl", "s")
                    time.sleep(0.9)
                    rp = parse_rect(svg)
                    x_test = rp.get("x") if rp.get("ok") else None
                    if x_test is not None and abs((x_test - start_x) - STEP) <= 0.01:
                        pyautogui.press("left")
                        time.sleep(0.25)
                        pyautogui.hotkey("ctrl", "s")
                        time.sleep(0.9)
                        rb = parse_rect(svg)
                        x_back = rb.get("x") if rb.get("ok") else None
                        if x_back is not None and abs(x_back - start_x) <= 0.01:
                            selected = True
                            row["selection"]["back_ok"] = True
                        else:
                            row["selection"]["x_back"] = x_back
                    else:
                        row["selection"]["x_test"] = x_test
                    if selected:
                        break
                row["selection"]["selected"] = selected
                if not selected:
                    row["error"] = "selection_failed"
                    rows.append(row)
                    continue
                x_cur = start_x
                for st in range(1, MAX_STEPS + 1):
                    if abs(target_x - x_cur) <= TOL:
                        break
                    im = shot_tensor(win["rect"]).unsqueeze(0).to(dev)
                    tf = torch.tensor([[target_x / 400.0]], dtype=torch.float32, device=dev)
                    with torch.no_grad():
                        px = model(im, tf)
                    pred_x = float(px.item()) * x_norm
                    dose = signed_dose(target_x, pred_x)
                    key = "right" if dose > 0 else "left"
                    for _ in range(abs(dose)):
                        pyautogui.press(key)
                        time.sleep(0.08)
                    time.sleep(0.3)
                    pyautogui.hotkey("ctrl", "s")
                    time.sleep(0.9)
                    rp = parse_rect(svg)
                    x_after = rp.get("x") if rp.get("ok") else None
                    step_row = {"step": st, "pred_x": round(pred_x, 3), "action_dose": dose,
                                "x_before": x_cur, "x_after": x_after,
                                "step_err_after": round(abs(target_x - x_after), 4) if x_after is not None else None}
                    row["steps"].append(step_row)
                    if x_after is None:
                        row["error"] = "parse_failed_after_step"
                        break
                    x_cur = x_after
                    if abs(target_x - x_cur) <= TOL:
                        break
                row["final_x"] = x_cur
                row["final_err"] = round(abs(target_x - x_cur), 4)
                row["success"] = bool(row["final_err"] <= TOL and len(row["steps"]) <= MAX_STEPS)
            except Exception as e:
                row["error"] = repr(e)
            finally:
                kill_pids = {own_pid} | descendants(own_pid)
                for pid in sorted(kill_pids, reverse=True):
                    try:
                        psutil.Process(pid).terminate()
                    except Exception:
                        pass
                time.sleep(0.5)
                for pid in sorted(kill_pids, reverse=True):
                    try:
                        if psutil.pid_exists(pid):
                            psutil.Process(pid).kill()
                    except Exception:
                        pass
                time.sleep(0.35)
                row["remaining_pids"] = [pid for pid in kill_pids if psutil.pid_exists(pid)]
                leftover_all.update(row["remaining_pids"])
            rows.append(row)
            print(f"[task {tid:02d}/10] fg={row['fg'].get('start',{}).get('fg_ok')} "
                  f"sel_att={row['selection']['attempts']} sel={row['selection']['selected']} "
                  f"steps={len(row['steps'])} final={row['final_x']} err={row['final_err']} "
                  f"success={row['success']} error={row['error']}", flush=True)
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
    n_success = sum(1 for r in rows if r["success"])
    restored_ok = (resets_ok == N_TASKS and len(leftover_all) == 0)
    if n_success >= 8 and restored_ok and qg_restored == qg_min:
        verdict = "strong"
    elif n_success >= 6 and restored_ok and qg_restored == qg_min:
        verdict = "partial"
    else:
        verdict = "fail"
    total_steps = sum(len(r["steps"]) for r in rows)
    summary = {"n": len(rows), "success": n_success, "restored_ok": restored_ok,
               "resets_ok": resets_ok, "remaining_pids": sorted(leftover_all),
               "total_steps": total_steps, "verdict": verdict}
    res = {"status": "ok",
           "meta": {"note": "M390 Sprint 3E live pixel-only eval of M389 single-head v6 policy; 392x248 input, fixed "
                            "'5' viewport, strengthened foreground focus; 10 new tasks seed4247 excluding all prior "
                            "pairs; 0 training, 0 collection (no saved screenshots)",
                    "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                    "qgis_restored": qg_restored, "m389_verdict": tr.get("verdict"),
                    "m389_adopted_v6": tr.get("comparison_to_m385_m388", {}).get("adopted_v6"),
                    "policy_params": tr.get("meta", {}).get("params"), "x_norm": x_norm},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
