"""M371: Sprint 2 Inkscape pixel policy v1 live pixel-only closed-loop eval (10 new tasks).

Prereg: results/paper/M371_PREREG.md
Requires M369 dataset manifest + M370 checkpoint policy_inkscape_v1.pt (verdict learnable/partial);
exits without GUI action otherwise. Policy observes only 196x124 window screenshot + target_x/400.
Per task fresh temp SVG rect x=start_x; locate largest red comp, click select (privileged reset);
<=8 steps: screenshot -> model x_hat -> dose=clamp(round((target_x-x_hat)/2),-15,15) -> arrow keys
-> Ctrl+S -> evaluator parses SVG rect@x; success |x-target_x|<=2.0. 0 training, 0 collection,
screenshots not saved. QGIS minimized during eval and restored after; own Inkscape pid cleanup.
"""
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
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import find_window_for_pids, descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import parse_rect, find_qgis_window, largest_red_component  # noqa: E402
from m370_train_inkscape_pixel_policy import PixelPolicyInkscapeV1, signed_dose, IMG_W, IMG_H, STEP, TOL  # noqa: E402

OUT = ROOT / "results/computer_use/m371_inkscape_pixel_policy_live_eval.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow"
CKPT = DATA_DIR / "policy_inkscape_v1.pt"
TRAIN_RES = ROOT / "results/computer_use/m370_inkscape_pixel_policy_v1.json"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
QGIS_PID = 7508
SEED = 4242
N_TASKS = 10
MAX_STEPS = 8
K_CHOICES = [6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]
SVG_TMPL = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300">
  <rect id="probe_rect" x="{x}" y="40" width="180" height="120" fill="#d33a3a" stroke="#222" stroke-width="4"/>
  <circle id="probe_circle" cx="280" cy="180" r="70" fill="#3366cc" stroke="#111" stroke-width="4"/>
</svg>
"""


def build_tasks():
    existing = set()
    man_path = DATA_DIR / "manifest.json"
    if man_path.exists():
        man = json.loads(man_path.read_text(encoding="utf-8"))
        for t in man.get("tasks", []):
            existing.add((float(t["start_x"]), float(t["target_x"])))
    rng = random.Random(SEED)
    tasks = []
    seen = set()
    attempts = 0
    while len(tasks) < N_TASKS and attempts < 5000:
        attempts += 1
        start = rng.randint(16, 196)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + 2 * k
        if not (10 <= target <= 210):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in existing:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks, len(existing)


def load_validated_policy():
    if not CKPT.exists():
        raise SystemExit(f"missing policy checkpoint (M370 not trained yet): {CKPT}")
    if not TRAIN_RES.exists():
        raise SystemExit(f"missing M370 result: {TRAIN_RES}")
    tr = json.loads(TRAIN_RES.read_text(encoding="utf-8"))
    if tr.get("verdict") not in ("learnable", "partial"):
        raise SystemExit(f"M370 verdict not usable for live eval: {tr.get('verdict')}")
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    model = PixelPolicyInkscapeV1()
    model.load_state_dict(ck["state_dict"])
    model.eval()
    if torch.cuda.is_available():
        model = model.cuda()
    return model, tr


def shot_tensor(rect):
    vx, vy, vw, vh = visible_rect(rect)
    im = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1)


def main():
    t_all = time.time()
    model, tr = load_validated_policy()
    tasks, n_existing = build_tasks()
    dev = next(model.parameters()).device
    print(f"[policy] M370 verdict={tr.get('verdict')} params={tr.get('meta',{}).get('params')} "
          f"existing_M369_tasks={n_existing} eval_tasks={len(tasks)}", flush=True)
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
    try:
        for spec in tasks:
            tid = spec["task"]
            start_x, target_x = float(spec["start_x"]), float(spec["target_x"])
            svg = SCRATCH / f"m371_live_task{tid:02d}.svg"
            svg.write_text(SVG_TMPL.format(x=int(round(start_x))), encoding="utf-8")
            r0 = parse_rect(svg)
            reset_ok = bool(r0.get("ok") and r0.get("x") == start_x)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_x": start_x, "target_x": target_x, "reset_ok": reset_ok,
                   "steps": [], "final_x": None, "final_err": None, "success": False, "error": None}
            proc = subprocess.Popen([str(EXE), str(svg)])
            own_pid = proc.pid
            win = None
            x_cur = start_x
            try:
                time.sleep(1.3)
                pids = {own_pid} | descendants(own_pid)
                win = find_window_for_pids(pids, timeout=8.0)
                time.sleep(0.6)
                pids = {own_pid} | descendants(own_pid)
                live = find_window_for_pids(pids, timeout=2.0)
                if live is not None:
                    win = live
                if not win:
                    row["error"] = "no_window"
                    rows.append(row)
                    continue
                rr = safe_rect(win["hwnd"])
                if rr:
                    win["rect"] = rr
                try:
                    win32gui.ShowWindow(win["hwnd"], win32con.SW_RESTORE)
                    win32gui.SetWindowPos(win["hwnd"], win32con.HWND_TOP, 0, 0, 0, 0,
                                          win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW)
                except Exception:
                    pass
                wx, wy, ww, wh = win["rect"]
                for _ in range(4):
                    if win32gui.GetForegroundWindow() == win["hwnd"]:
                        break
                    try:
                        win32gui.SetForegroundWindow(win["hwnd"])
                    except Exception:
                        pass
                    pyautogui.click(wx + ww // 2, max(6, min(wy + 14, 20)))
                    time.sleep(0.3)
                time.sleep(0.4)
                red = {}
                for attempt in range(3):
                    info, _ = largest_red_component(win["rect"])
                    if info is not None:
                        red = info
                        break
                    time.sleep(0.9)
                if not red or "center_global" not in red:
                    row["error"] = "red_component_not_found"
                    rows.append(row)
                    continue
                cx, cy = red["center_global"]
                pyautogui.click(cx, cy)
                time.sleep(0.35)
                pyautogui.moveTo(wx + 30, wy + wh - 60)
                time.sleep(0.25)
                for st in range(1, MAX_STEPS + 1):
                    if abs(target_x - x_cur) <= TOL:
                        break
                    im = shot_tensor(win["rect"]).unsqueeze(0).to(dev)
                    tf = torch.tensor([[target_x / 400.0]], dtype=torch.float32, device=dev)
                    with torch.no_grad():
                        px, pd = model(im, tf)
                    pred_x = float(px.item())
                    dose = signed_dose(target_x, pred_x)
                    cls_dose = int(pd.argmax(dim=1).item()) - 15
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
                                "cls_dose": cls_dose, "x_before": x_cur, "x_after": x_after,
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
            print(f"[task {tid:02d}/10] start={start_x} target={target_x} steps={len(row['steps'])} "
                  f"final={row['final_x']} err={row['final_err']} success={row['success']} "
                  f"err={row['error']}", flush=True)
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
               "total_steps": total_steps, "mean_steps_success": round(
                   float(np.mean([len(r["steps"]) for r in rows if r["success"]])), 2) if n_success else None,
               "verdict": verdict}
    res = {"status": "ok",
           "meta": {"note": "M371 live pixel-only closed-loop eval of Inkscape pixel policy v1; 10 new tasks seed "
                            "4242; policy sees only 196x124 screenshot + target_x/400; evaluator parses SVG rect@x; "
                            "0 training, 0 collection (screenshots not saved)",
                    "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                    "qgis_restored": qg_restored, "m370_verdict": tr.get("verdict"),
                    "policy_params": tr.get("meta", {}).get("params")},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
