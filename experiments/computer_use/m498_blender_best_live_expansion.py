"""M498: expanded live eval (20 new tasks seed37) of Blender best-recipe checkpoint (blender_v1_dense_wd01_m447.pt) on 10 tasks seed17.

Prereg: results/paper/M457_PREREG.md
Selection-stage fix vs M456: per attempt press esc to clear modes, fresh magenta detect, hover 0.3s then click,
wait 0.6s, then G X delta Enter; max 5 attempts instead of 3. Policy loop unchanged.
Same protocol as M413/M411: single headless Blender generates 10 fresh .blend (magenta ProbeCube at start_x);
per task launch GUI, MoveWindow [120,80,1800,1050], focus, click empty to dismiss splash, magenta detect, click
center, selection verify G X 1 Enter / G X -1 Enter with retries max3, policy loop <=8 steps: 392x248 screenshot
(memory only) + target_x/20 -> pred_x -> dose=clamp(round(target_x-pred_x),-8,8) -> G X <signed int> Enter
(retry max3) -> Ctrl+S -> headless read location.x; success |x-target|<=0.25.
0 train, 0 collection (no saved dataset screenshots).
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
from m409_blender_third_category_probe import (  # noqa: E402
    BLENDER, SCRATCH, focus_fixed, detect_magenta, read_blend_x, kill_own,
)
from m411_blender_v1_collection import (  # noqa: E402
    K_CHOICES, generate_all_blends, wait_magenta, move_delta,
)

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m498_blender_best_live_expansion.json"
LIVE_DIR = SCRATCH / "m498_live"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint3_blender_v1"
MANIFEST = DATA_DIR / "manifest.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation/blender_v1_dense_wd01_m447.pt"
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]

SEED = 37
N_TASKS = 20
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
        start = rng.randint(-6, 6)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + k
        if not (-8 <= target <= 8):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in exclude:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks


def load_existing_pairs():
    pairs = set()
    if MANIFEST.exists():
        man = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for t in man.get("tasks", []):
            if t.get("start_x") is not None and t.get("target_x") is not None:
                pairs.add((float(t["start_x"]), float(t["target_x"])))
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
        press_gxd_retry(delta, vx, vy, vw, vh)
        x_after, _ = read_blend_x(blend)
        dx = round(x_after - x_before, 4) if (x_after is not None and x_before is not None) else None
        attempts.append({"attempt": att, "click": [cx, cy], "mag": mag, "x_after": x_after, "dx": dx})
        if dx is not None and abs(dx - delta) <= 0.01:
            return x_after, attempts
    return x_after, attempts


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


def shot_tensor(rect, dev):
    vx, vy, vw, vh = visible_rect(rect)
    im = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1).unsqueeze(0).to(dev)



def prior_live_pairs(patterns):
    pairs = set()
    for pat in patterns:
        for fp in (ROOT / "results/computer_use").glob(pat):
            try:
                d = json.loads(fp.read_text(encoding="utf-8"))
                for t in d.get("tasks", []):
                    if t.get("start_x") is not None and t.get("target_x") is not None:
                        pairs.add((float(t["start_x"]), float(t["target_x"])))
            except Exception:
                pass
    return pairs


def main():
    t_all = time.time()
    LIVE_DIR.mkdir(parents=True, exist_ok=True)
    model, ck, x_norm = load_policy()
    dev = next(model.parameters()).device
    existing = load_existing_pairs() | prior_live_pairs(['m413_blender_policy_v1_live_eval.json', 'm414_blender_policy_v1_live_replication.json', 'm456_blender_best_live_eval.json', 'm457_blender_best_live_retry.json'])
    tasks = gen_tasks(SEED, N_TASKS, existing)
    n_gen = generate_all_blends(tasks, LIVE_DIR)
    print(f"[policy] ckpt={CKPT.name} version={ck.get('version')} wd={ck.get('weight_decay')} x_norm={x_norm} "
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
            start_x, target_x = float(spec["start_x"]), float(spec["target_x"])
            blend = LIVE_DIR / f"task{tid:02d}.blend"
            x0, _ = read_blend_x(blend)
            reset_ok = bool(x0 is not None and abs(x0 - start_x) <= 0.01)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_x": start_x, "target_x": target_x, "reset_x": x0, "reset_ok": reset_ok,
                   "window": None, "focus": {}, "magenta": None,
                   "selection": {"selected": False, "attempts": {}},
                   "steps": [], "final_x": None, "final_err": None, "success": False, "error": None,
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
                x1, att1 = move_delta_retry(blend, start_x, 1, vx, vy, vw, vh, 5)
                ok1 = bool(x1 is not None and abs(x1 - (start_x + 1.0)) <= 0.01)
                x2, att2 = move_delta_retry(blend, x1 if x1 is not None else start_x, -1, vx, vy, vw, vh, 5)
                ok2 = bool(x2 is not None and abs(x2 - start_x) <= 0.01)
                row["selection"] = {"selected": bool(ok1 and ok2), "x_plus1": x1, "x_back": x2,
                                    "attempts": {"plus1": att1, "back": att2}}
                if not (ok1 and ok2):
                    row["error"] = "selection_failed"
                    rows.append(row)
                    continue
                x_cur = start_x
                for st in range(1, MAX_STEPS + 1):
                    if abs(target_x - x_cur) <= TOL:
                        break
                    im = shot_tensor(win["rect"], dev)
                    tf = torch.tensor([[target_x / x_norm]], dtype=torch.float32, device=dev)
                    with torch.no_grad():
                        px = model(im, tf)
                    pred_x = float(px.item()) * x_norm
                    dose = int(max(-MAX_UNITS, min(MAX_UNITS, round(target_x - pred_x))))
                    x_after, att = move_delta(blend, x_cur, dose, vx, vy, vw, vh, 3)
                    step_row = {"step": st, "pred_x": round(pred_x, 4), "action_dose": dose,
                                "x_before": x_cur, "x_after": x_after,
                                "step_err_after": round(abs(target_x - x_after), 4) if x_after is not None else None,
                                "attempts": att}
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
                kill_pids, remaining = kill_own(own_pid)
                row["remaining_pids"] = remaining
                leftover_all.update(remaining)
            rows.append(row)
            print(f"[task {tid:02d}/10] reset={row['reset_ok']} mag={bool(row['magenta'])} "
                  f"sel={row['selection']['selected']} steps={len(row['steps'])} final={row['final_x']} "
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
           "meta": {"note": "M457 live pixel-only eval retry of Blender best-recipe checkpoint "
                            "(blender_v1_dense_wd01_m447.pt: dense+wd0.1+lr3e-4 seed0) on 10 new tasks seed17 "
                            "excluding M411 seed16 pairs; same M413/M411 protocol; selection fix: per attempt esc, "
                            "fresh magenta detect, hover 0.3s, click, wait 0.6s, max 5 attempts; 0 train/0 collect "
                            "(no saved dataset screenshots)",
                   "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                   "qgis_restored": qg_restored, "ckpt": CKPT.name, "ckpt_version": ck.get("version"),
                   "ckpt_wd": ck.get("weight_decay"), "x_norm": x_norm, "n_blends_generated": n_gen},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
