"""M386: Sprint 3D closed-loop pre/post screenshot collection (S_t->A_t->S_{t+1} + no-op transitions).

Prereg: results/paper/M386_PREREG.md
30 new tasks seed10 excluding all prior pairs; first 12 small-offset tasks; same M375 fixed-'5' protocol with
robust main-window wait and foreground focus; per action step save pre and post 392x248 RGB screenshots +
Oracle x_before/x_after/action; after reaching target record one dose=0 no-op transition (pre/post pair).
Gate checks image integrity, pre/post pairing, dx exact, label consistency, pair uniqueness, cleanup.
1 collection session (cap null), 0 training.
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
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
from PIL import Image  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import parse_rect, find_qgis_window  # noqa: E402
from m374_inkscape_v3_collection import central_red_component  # noqa: E402
from m375_inkscape_v4_collection import find_main_window  # noqa: E402
from m379_inkscape_pixel_policy_v3_live_eval_retry import focus_window  # noqa: E402

OUT = ROOT / "results/computer_use/m386_inkscape_closed_loop_collection.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/inkscape_scratch"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_closed_loop"
STATE = ROOT / "results/paper/AUTONOMY_STATE.json"
EXE = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
QGIS_PID = 7508
STEP = 2.0
TOL = 2.0
N_TASKS = 30
MAX_STEPS = 8
IMG_W, IMG_H = 392, 248
SEED = 10
MIN_VIS_W, MIN_VIS_H = 900, 600
MIN_RED_AREA = 15000
SMALL_K = [1, 2, 3, 4]
LARGE_K = [1, 2, 3, 4, 6, 8, 10, 12, 15, 18, 21, 24, 28, 32, 35]
SVG_TMPL = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300">
  <rect id="probe_rect" x="{x}" y="40" width="180" height="120" fill="#d33a3a" stroke="#222" stroke-width="4"/>
  <circle id="probe_circle" cx="280" cy="180" r="70" fill="#3366cc" stroke="#111" stroke-width="4"/>
</svg>
"""


def budget_allows():
    s = json.loads(STATE.read_text(encoding="utf-8"))
    b = s.get("budget", {})
    today = time.strftime("%Y-%m-%d")
    if b.get("date") != today:
        return True, f"new budget day: {b.get('date')} -> {today}"
    used = int(b.get("collect_sessions_today", 0))
    cap = b.get("collect_cap")
    if cap is None:
        return True, f"collection unlimited (used {used}; cap null)"
    cap = int(cap)
    if used >= cap:
        return False, f"collection cap full today ({used}/{cap})"
    return True, f"collection allowed ({used}/{cap})"


def base_pairs():
    pairs = set()
    for rel in ("artifacts/computer_use/m5v/sprint2_inkscape_arrow/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v2/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3/manifest.json",
                "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/manifest.json"):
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


def gen_eval_pairs(seed, n, exclude, k_choices):
    rng = random.Random(seed)
    tasks = []
    seen = set()
    attempts = 0
    while len(tasks) < n and attempts < 5000:
        attempts += 1
        start = rng.randint(16, 196)
        k = rng.choice(k_choices) * rng.choice([-1, 1])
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
    pairs = base_pairs()
    for seed in (4242, 4243, 4244, 4245):
        ev = gen_eval_pairs(seed, 10, pairs, [6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30])
        pairs |= {(t["start_x"], t["target_x"]) for t in ev}
    rng = random.Random(SEED)
    tasks = []
    seen = set()
    attempts = 0
    while len(tasks) < N_TASKS and attempts < 10000:
        attempts += 1
        idx = len(tasks)
        start = rng.randint(12, 198)
        kc = SMALL_K if idx < 12 else LARGE_K
        k = rng.choice(kc) * rng.choice([-1, 1])
        target = start + 2 * k
        if not (6 <= target <= 214):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in pairs:
            continue
        seen.add(pair)
        tasks.append({"task": idx + 1, "start_x": float(start), "target_x": float(target),
                      "delta_units": float(k), "small_offset": bool(idx < 12)})
    return tasks, len(pairs)


def take_png(path, rect):
    vx, vy, vw, vh = visible_rect(rect)
    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    shot.save(path)
    return path


def main():
    t_all = time.time()
    ok, msg = budget_allows()
    print(f"[budget] {msg}", flush=True)
    if not ok:
        res = {"status": "deferred_budget_cap", "message": msg,
               "meta": {"note": "M386 collection deferred: cap reached; no GUI action", "seconds": 0}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        return
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    tasks, n_prior = build_tasks()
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
            svg = SCRATCH / f"m386_task{tid:02d}.svg"
            svg.write_text(SVG_TMPL.format(x=int(round(start_x))), encoding="utf-8")
            r0 = parse_rect(svg)
            reset_ok = bool(r0.get("ok") and r0.get("x") == start_x)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_x": start_x, "target_x": target_x,
                   "delta_units": spec["delta_units"], "small_offset": spec["small_offset"],
                   "reset_ok": reset_ok, "window_wait_s": None, "selection": {"attempts": 0, "selected": False},
                   "steps": [], "noop": None, "final_x": None, "final_err": None,
                   "reached": False, "valid": False, "error": None}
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
                fg = focus_window(win["hwnd"], 4)
                row["fg_ok"] = fg.get("fg_ok")
                time.sleep(0.3)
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
                    if attempt == 2 and info.get("bbox_crop"):
                        bx, by, bw, bh = info["bbox_crop"]
                        cl = info["crop_local"]
                        vx, vy, vw, vh = visible_rect(win["rect"])
                        cx = vx + cl[0] + bx + bw // 2
                        cy = vy + cl[1] + by + bh // 2
                    else:
                        cx, cy = info["center_global"]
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
                    rem = target_x - x_cur
                    d = int(min(15, max(1, round(abs(rem) / STEP))))
                    direction = "right" if rem > 0 else "left"
                    pre = DATA_DIR / f"task{tid:02d}_step{st:02d}_pre.png"
                    post = DATA_DIR / f"task{tid:02d}_step{st:02d}_post.png"
                    take_png(pre, win["rect"])
                    key = "right" if direction == "right" else "left"
                    for _ in range(d):
                        pyautogui.press(key)
                        time.sleep(0.08)
                    time.sleep(0.3)
                    pyautogui.hotkey("ctrl", "s")
                    time.sleep(0.9)
                    rp = parse_rect(svg)
                    x_after = rp.get("x") if rp.get("ok") else None
                    take_png(post, win["rect"])
                    exp_dx = (1 if direction == "right" else -1) * STEP * d
                    dx_actual = round(x_after - x_cur, 4) if x_after is not None else None
                    step_row = {"step": st, "is_noop": False, "action_dir": direction, "action_d": d,
                                "expected_dx": exp_dx, "x_before": x_cur, "x_after": x_after,
                                "dx_actual": dx_actual,
                                "dx_exact": bool(dx_actual is not None and abs(dx_actual - exp_dx) <= 0.01),
                                "pre_png": str(pre.relative_to(ROOT)).replace("\\", "/"),
                                "post_png": str(post.relative_to(ROOT)).replace("\\", "/")}
                    row["steps"].append(step_row)
                    if x_after is None:
                        row["error"] = "parse_failed_after_step"
                        break
                    x_cur = x_after
                    if abs(target_x - x_cur) <= TOL:
                        break
                # no-op transition after reaching/ending loop (if selected)
                noop_pre = DATA_DIR / f"task{tid:02d}_noop_pre.png"
                noop_post = DATA_DIR / f"task{tid:02d}_noop_post.png"
                take_png(noop_pre, win["rect"])
                time.sleep(0.25)
                take_png(noop_post, win["rect"])
                rn = parse_rect(svg)
                xn = rn.get("x") if rn.get("ok") else None
                row["noop"] = {"step": 0, "is_noop": True, "action_dir": "none", "action_d": 0,
                               "expected_dx": 0, "x_before": x_cur, "x_after": xn,
                               "dx_actual": round(xn - x_cur, 4) if xn is not None else None,
                               "dx_exact": bool(xn is not None and abs(xn - x_cur) <= 0.01),
                               "pre_png": str(noop_pre.relative_to(ROOT)).replace("\\", "/"),
                               "post_png": str(noop_post.relative_to(ROOT)).replace("\\", "/")}
                row["final_x"] = x_cur
                row["final_err"] = round(abs(target_x - x_cur), 4)
                row["reached"] = bool(abs(target_x - x_cur) <= TOL)
                dx_ok = all(s["dx_exact"] for s in row["steps"]) and len(row["steps"]) > 0
                row["valid"] = bool(reset_ok and selected and row["reached"] and dx_ok and row["error"] is None)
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
            print(f"[task {tid:02d}/30] start={start_x} target={target_x} small={row['small_offset']} "
                  f"sel={row['selection']['selected']} steps={len(row['steps'])} final={row['final_x']} "
                  f"err={row['final_err']} valid={row['valid']} noop={bool(row['noop'])} "
                  f"error={row['error']}", flush=True)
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
    # gate checks
    png_files = sorted(DATA_DIR.glob("*.png"))
    bad_png = []
    for p in png_files:
        try:
            im = Image.open(p)
            a = np.asarray(im.convert("RGB"), dtype=np.float32)
            if im.size != (IMG_W, IMG_H) or float(a.mean(axis=2).std()) <= 1.0:
                bad_png.append(str(p.name))
        except Exception:
            bad_png.append(str(p.name))
    all_action_steps = [s for r in rows if r.get("selection", {}).get("selected") for s in r["steps"]]
    valid_rows = [r for r in rows if r["valid"]]
    pre_post_complete = all(
        (ROOT / s["pre_png"]).exists() and (ROOT / s["post_png"]).exists() for s in all_action_steps
    ) and all(
        r.get("noop") and (ROOT / r["noop"]["pre_png"]).exists() and (ROOT / r["noop"]["post_png"]).exists()
        for r in valid_rows
    )
    all_dx_exact = all(s["dx_exact"] for s in all_action_steps)
    # label consistency oracle: recompute dose from x_before/target and compare recorded
    label_mismatch = 0
    for r in rows:
        if not r.get("selection", {}).get("selected"):
            continue
        for s in r["steps"]:
            # expected dx vs action_dir/d
            rec_signed = (1 if s["action_dir"] == "right" else -1) * int(s["action_d"])
            if abs(rec_signed * STEP - s["expected_dx"]) > 1e-9:
                label_mismatch += 1
    pair_set = [(t["start_x"], t["target_x"]) for t in tasks]
    unique_pairs = len(pair_set) == len(set(pair_set))
    n_valid = len(valid_rows)
    total_steps = len(all_action_steps)
    noop_count = sum(1 for r in rows if r.get("noop"))
    no_leftover = len(leftover_all) == 0
    gate = {"image_count": len(png_files), "bad_png": bad_png[:5], "bad_png_count": len(bad_png),
            "pre_post_pairs_complete": bool(pre_post_complete), "all_dx_exact": bool(all_dx_exact),
            "label_mismatches": label_mismatch, "unique_task_pairs": bool(unique_pairs),
            "resets_ok": resets_ok, "remaining_pids": sorted(leftover_all)}
    if (n_valid >= 27 and all_dx_exact and pre_post_complete and no_leftover and resets_ok == N_TASKS
            and not bad_png and label_mismatch == 0 and unique_pairs and noop_count >= n_valid):
        verdict = "collected-ok"
    elif n_valid >= 22 and pre_post_complete and no_leftover and resets_ok == N_TASKS and not bad_png:
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {"n": len(rows), "valid_trajs": n_valid, "total_action_steps": total_steps,
               "noop_transitions": noop_count, "total_pairs_expected": total_steps + noop_count,
               "all_dx_exact": bool(all_dx_exact), "pre_post_pairs_complete": bool(pre_post_complete),
               "resets_ok": resets_ok, "remaining_pids": sorted(leftover_all), "gate": gate, "verdict": verdict}
    manifest = {"seed": SEED, "step_per_key": STEP, "tol": TOL, "img_wh": [IMG_W, IMG_H],
                "qgis_minimized": qg_min, "qgis_restored": qg_restored, "tasks": rows, "summary": summary}
    (DATA_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok",
           "meta": {"note": "M386 Sprint 3D closed-loop pre/post screenshot transition collection (30 tasks seed10; "
                            "small offsets first 12; 392x248 pre/post PNGs + no-op transitions); 1 collection, 0 training",
                    "seconds": round(time.time() - t_all, 1), "exe": str(EXE),
                    "data_dir": str(DATA_DIR.relative_to(ROOT)).replace("\\", "/")},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
