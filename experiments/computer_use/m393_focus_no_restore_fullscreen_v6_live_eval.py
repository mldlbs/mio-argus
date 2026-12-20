"""M393: Sprint 3E live eval of M389 single-head v6 policy with focus_window_no_restore + fullscreen verify.

Prereg: results/paper/M393_PREREG.md
Same policy (policy_single_head_v6_m389.pt, PixelPolicyInkscapeXOnly 127,009 params), 392x248 input,
fixed '5' viewport, dose formula, reset relaunch fallback. Fixes M392 bug: focus no longer calls
ShowWindow(SW_RESTORE); ensure_fullscreen before/after '5' and AGAIN after selection verify before policy loop
(record policy_window_rect, require visible rect >=2500x1350 else window_geometry_failed).
10 new tasks seed4250 excluding all prior pairs (manifests v1-v4 + M386 + seeds4242-4249).
0 training, 0 collection (no saved screenshots).
"""
import json
import ctypes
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
from m379_inkscape_pixel_policy_v3_live_eval_retry import focus_window  # noqa: E402
from m376_train_inkscape_pixel_policy_v2 import signed_dose, IMG_W, IMG_H, STEP, TOL  # noqa: E402
from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m393_focus_no_restore_fullscreen_v6_live_eval.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4"
CKPT = DATA_DIR / "policy_single_head_v6_m389.pt"
TRAIN_RES = ROOT / "results/computer_use/m389_single_head_v6_joint.json"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
QGIS_PID = 7508
SEED = 4250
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
    for seed in (4242, 4243, 4244, 4245, 4246, 4247, 4248, 4249):
        ev = gen_tasks(seed, 10, pairs)
        pairs |= {(t["start_x"], t["target_x"]) for t in ev}
    tasks = gen_tasks(SEED, N_TASKS, pairs)
    return tasks, len(pairs)


def load_policy():
    if not CKPT.exists() or not TRAIN_RES.exists():
        raise SystemExit(f"missing checkpoint or M389 result: {CKPT} {TRAIN_RES}")
    tr = json.loads(TRAIN_RES.read_text(encoding="utf-8"))
    if tr.get("verdict") != "3d-ok" or not tr.get("comparison_to_m385_m388", {}).get("adopted_v6"):
        raise SystemExit(f"M389 not usable: {tr.get('verdict')} {tr.get('comparison_to_m385_m388')}")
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


def focus_window_no_restore(hwnd, max_attempts=4):
    info = {"fg_before": int(win32gui.GetForegroundWindow()), "attempts": 0}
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


def ensure_fullscreen(hwnd):
    try:
        win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
    except Exception:
        pass
    time.sleep(0.35)
    rr = safe_rect(hwnd)
    vr = visible_rect(rr) if rr else None
    if not (rr and vr and vr[2] >= 2500 and vr[3] >= 1350):
        try:
            win32gui.MoveWindow(hwnd, -8, -8, 2576, 1408, True)
        except Exception:
            pass
        time.sleep(0.35)
        rr = safe_rect(hwnd)
        vr = visible_rect(rr) if rr else None
    if rr and vr and vr[2] >= 2500 and vr[3] >= 1350:
        return rr
    return None


def launch_and_prepare(svg):
    proc = subprocess.Popen([str(EXE), str(svg)])
    own_pid = proc.pid
    try:
        pids = {own_pid} | descendants(own_pid)
        win = find_main_window(pids, timeout=12.0)
        if not win:
            return proc, own_pid, None, {"error": "main_window_not_found"}
        rr_full = ensure_fullscreen(win["hwnd"])
        if not rr_full:
            return proc, own_pid, None, {"geometry_failed": True, "rect": safe_rect(win["hwnd"])}
        win["rect"] = rr_full
        fg0 = focus_window_no_restore(win["hwnd"], 4)
        time.sleep(0.3)
        vx, vy, vw, vh = visible_rect(win["rect"])
        pyautogui.click(vx + 120, vy + vh // 2)
        time.sleep(0.25)
        pyautogui.press("5")
        time.sleep(0.65)
        rr_full2 = ensure_fullscreen(win["hwnd"])
        if not rr_full2:
            return proc, own_pid, None, {"geometry_failed": True, "rect": safe_rect(win["hwnd"])}
        win["rect"] = rr_full2
        return proc, own_pid, win, fg0
    except Exception:
        kill_own(own_pid)
        raise


def select_rect(win, svg, start_x, row):
    selected = False
    for attempt in range(1, 4):
        row["selection"]["attempts"] += 1
        fga = focus_window_no_restore(win["hwnd"], 4)
        row["fg_sel"] = fga.get("fg_ok")
        time.sleep(0.2)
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
        vx, vy, vw, vh = visible_rect(win["rect"])
        if attempt == 2 and info.get("bbox_crop"):
            bx, by, bw, bh = info["bbox_crop"]
            cl = info["crop_local"]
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
            else:
                row["selection"]["x_back"] = x_back
        else:
            row["selection"]["x_test"] = x_test
        if selected:
            break
    return selected


def kill_own(own_pid):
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
    return [pid for pid in kill_pids if psutil.pid_exists(pid)]


def main():
    t_all = time.time()
    model, tr, x_norm = load_policy()
    tasks, n_existing = build_tasks()
    dev = next(model.parameters()).device
    print(f"[policy] M389 verdict={tr.get('verdict')} adopted_v6={tr.get('comparison_to_m385_m388',{}).get('adopted_v6')} "
          f"params={tr.get('meta',{}).get('params')} x_norm={x_norm} existing_pairs={n_existing} eval_tasks={len(tasks)}",
          flush=True)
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
            svg = SCRATCH / f"m393_live_task{tid:02d}.svg"
            svg.write_text(SVG_TMPL.format(x=int(round(start_x))), encoding="utf-8")
            r0 = parse_rect(svg)
            reset_ok = bool(r0.get("ok") and r0.get("x") == start_x)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_x": start_x, "target_x": target_x, "reset_ok": reset_ok,
                   "relaunch_count": 0, "window_wait_s": None,
                   "selection": {"attempts": 0, "selected": False}, "fg": {},
                   "steps": [], "final_x": None, "final_err": None, "success": False, "error": None}
            own_pid = None
            win = None
            x_cur = start_x
            selected = False
            try:
                for launch_try in range(2):
                    proc, own_pid, win, fg0 = launch_and_prepare(svg)
                    if launch_try > 0:
                        row["relaunch_count"] += 1
                    if win is None:
                        if isinstance(fg0, dict) and fg0.get("geometry_failed"):
                            row["error"] = "window_geometry_failed"
                            row["window_rect"] = fg0.get("rect")
                        else:
                            row["error"] = "main_window_not_found"
                        break
                    row["window_wait_s"] = win.get("wait_s")
                    row["window_rect"] = win.get("rect")
                    row["fg"]["start"] = fg0
                    selected = select_rect(win, svg, start_x, row)
                    if selected:
                        break
                    rem = kill_own(own_pid)
                    leftover_all.update(rem)
                    own_pid = None
                    time.sleep(0.5)
                row["selection"]["selected"] = selected
                if not selected:
                    row["error"] = row["error"] or "selection_failed"
                    rows.append(row)
                    continue
                # re-verify fullscreen + foreground before policy loop (no SW_RESTORE)
                rr_pol = ensure_fullscreen(win["hwnd"])
                if not rr_pol:
                    row["error"] = "window_geometry_failed"
                    rows.append(row)
                    continue
                win["rect"] = rr_pol
                row["policy_window_rect"] = rr_pol
                row["fg"]["policy"] = focus_window_no_restore(win["hwnd"], 4)
                time.sleep(0.25)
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
                if own_pid is not None:
                    rem = kill_own(own_pid)
                    row["remaining_pids"] = rem
                    leftover_all.update(rem)
                else:
                    row["remaining_pids"] = []
            rows.append(row)
            print(f"[task {tid:02d}/10] relaunch={row['relaunch_count']} "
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
               "relaunches": sum(r["relaunch_count"] for r in rows),
               "total_steps": total_steps, "verdict": verdict}
    res = {"status": "ok",
           "meta": {"note": "M393 Sprint 3E live eval of M389 single-head v6 policy with focus_window_no_restore "
                            "(no SW_RESTORE) + ensure_fullscreen before/after '5' and after selection verify "
                            "(policy_window_rect>=2500x1350); 392x248 input, fixed '5' viewport, relaunch fallback; "
                            "10 new tasks seed4250 excluding all prior pairs; 0 training, 0 collection",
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
