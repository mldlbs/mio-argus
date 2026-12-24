"""M562: live evaluation of generic visual feedback controller on held-out GIMP 20 tasks.
Feedback loop uses ONLY 392x248 screenshots + frozen M550 border-ignore detector + tol 0.004; no headless XCF
read in feedback (audit only at end). Prereg: results/paper/M562_PREREG.md. 0 train, 0 collect.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import cv2  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m418_gimp_fourth_category_probe import GIMP_GUI, SCRATCH, kill_own  # noqa: E402
from m419_gimp_task_calibration import read_offsets, wait_red, READ_CODE  # noqa: E402
from m420_gimp_v1_collection import generate_all_xcfs  # noqa: E402
from m551_phase1_gimp_collect import setup_gimp, generic_center, cap_png  # noqa: E402

pyautogui.FAILSAFE = False
GIMP_JSON = ROOT / "results/computer_use/m551_phase1_gimp_collection.json"
OUT = ROOT / "results/computer_use/m562_gimp_generic_visual_servoing_live.json"
LIVE_XCF_DIR = SCRATCH / "m562_live_xcf"
SHOT_DIR = SCRATCH / "m562_shots"
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
TOL = 0.004
MAX_ROUNDS = 8
W = 392


def press_keys(win, delta):
    """Select Move tool + click red center via pixels, press Right/Left abs(delta), Ctrl+S; no XCF read/oracle."""
    rr = safe_rect(win["hwnd"]) or [120, 80, 1800, 1050]
    vx, vy, vw, vh = visible_rect(rr)
    red = wait_red(vx, vy, vw, vh, 8)
    if not (red and red["area"] >= 5000):
        return {"ok": False, "error": "red_not_detected"}
    cx = vx + red["x"] + red["w"] // 2
    cy = vy + red["y"] + red["h"] // 2
    pyautogui.click(rr[0] + 32, rr[1] + 103)
    time.sleep(0.4)
    pyautogui.click(cx, cy)
    time.sleep(0.4)
    key = "right" if delta > 0 else "left"
    for _ in range(abs(int(delta))):
        pyautogui.press(key)
        time.sleep(0.15)
    time.sleep(0.4)
    pyautogui.hotkey("ctrl", "s")
    time.sleep(1.8)
    return {"ok": True, "keys": abs(int(delta)), "key": key}


def observe(win, path):
    cap_png(path, win)
    return generic_center(path)


def main():
    t_all = time.time()
    LIVE_XCF_DIR.mkdir(parents=True, exist_ok=True)
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    d = json.loads(GIMP_JSON.read_text(encoding="utf-8"))
    tasks = [{"task": int(r["task"]), "start_x": float(r["start_x"]), "target_x": float(r["target_x"])}
             for r in d["tasks"] if r.get("success")]
    n_gen = generate_all_xcfs(tasks, LIVE_XCF_DIR)
    print(f"[gen] fresh live xcfs={n_gen} tasks={len(tasks)}", flush=True)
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
        for spec in tasks:
            tid = spec["task"]
            r_src = [r for r in d["tasks"] if int(r["task"]) == tid][0]
            tpl_png = r_src["target_template_png"]
            c_tgt = generic_center(ROOT / tpl_png)
            xcf = LIVE_XCF_DIR / f"task{tid:02d}.xcf"
            read_py = SCRATCH / f"m562_read_{tid:02d}.py"
            read_py.write_text(READ_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
            row = {"task": tid, "start_x": spec["start_x"], "target_x": spec["target_x"],
                   "c_target": None if c_tgt is None else round(c_tgt, 4),
                   "rounds": [], "success": False, "error": None,
                   "final_c": None, "final_err_norm": None, "remaining_pids": [],
                   "audit_final_x": None, "audit_final_err": None}
            proc = subprocess.Popen([str(GIMP_GUI), str(xcf)])
            own_pid = proc.pid
            try:
                win, red, dialogs, err = setup_gimp(own_pid)
                if err:
                    row["error"] = err
                    rows.append(row)
                    print(f"[task {tid:02d}/{len(tasks)}] ERROR {err}", flush=True)
                    continue
                shot_path = SHOT_DIR / f"task{tid:02d}_r00.png"
                c_cur = observe(win, shot_path)
                if c_cur is None or c_tgt is None:
                    row["error"] = "detector_undecidable_initial"
                    rows.append(row)
                    print(f"[task {tid:02d}/{len(tasks)}] ERROR detector_undecidable_initial", flush=True)
                    continue
                px_per_key = None
                for rnd in range(1, MAX_ROUNDS + 1):
                    err_norm = c_tgt - c_cur
                    if abs(err_norm) <= TOL:
                        row["success"] = True
                        break
                    direction = 1 if err_norm > 0 else -1
                    # first round (or if px_per_key unknown): 1-key probe (retry with 2nd key if displacement ~0)
                    if px_per_key is None:
                        c0 = c_cur
                        res = press_keys(win, direction)
                        if not res.get("ok"):
                            row["error"] = res.get("error")
                            break
                        shot_path = SHOT_DIR / f"task{tid:02d}_probe1.png"
                        c1 = observe(win, shot_path)
                        if c1 is None:
                            row["error"] = "detector_undecidable_probe"
                            break
                        disp = abs(c1 - c0) * W
                        probe_keys = 1
                        if disp < 0.02:
                            res2 = press_keys(win, direction)
                            if not res2.get("ok"):
                                row["error"] = res2.get("error")
                                break
                            shot_path = SHOT_DIR / f"task{tid:02d}_probe2.png"
                            c2 = observe(win, shot_path)
                            if c2 is None:
                                row["error"] = "detector_undecidable_probe2"
                                break
                            disp = abs(c2 - c0) * W
                            probe_keys = 2
                            c1 = c2
                        c_cur = c1
                        px_per_key = disp / probe_keys if probe_keys else None
                        row["rounds"].append({"round": rnd, "type": "probe", "c_before": round(c0, 4),
                                              "c_after": round(c1, 4), "probe_keys": probe_keys,
                                              "px_per_key": None if px_per_key is None else round(px_per_key, 4)})
                        if not px_per_key or px_per_key < 1e-6:
                            row["error"] = "px_per_key_zero"
                            break
                        continue
                    # compute remaining keys after probe/current state
                    remaining = int(round((c_tgt - c_cur) * W / px_per_key))
                    if remaining == 0:
                        remaining = 1 if err_norm > 0 else -1
                    remaining = int(max(-15, min(15, remaining)))
                    c_before = c_cur
                    res = press_keys(win, remaining)
                    if not res.get("ok"):
                        row["error"] = res.get("error")
                        break
                    shot_path = SHOT_DIR / f"task{tid:02d}_r{rnd:02d}.png"
                    c_after = observe(win, shot_path)
                    row["rounds"].append({"round": rnd, "type": "servo", "keys": abs(remaining),
                                          "key_dir": "right" if remaining > 0 else "left",
                                          "c_before": round(c_before, 4),
                                          "c_after": None if c_after is None else round(c_after, 4),
                                          "err_after": None if c_after is None else round(abs(c_tgt - c_after), 4)})
                    if c_after is None:
                        row["error"] = "detector_undecidable_step"
                        break
                    c_cur = c_after
                    if abs(c_tgt - c_cur) <= TOL:
                        row["success"] = True
                        break
                row["final_c"] = None if c_cur is None else round(c_cur, 4)
                row["final_err_norm"] = None if (c_cur is None or c_tgt is None) else round(abs(c_tgt - c_cur), 4)
                # audit only after feedback loop
                ax, _, _ = read_offsets(read_py)
                row["audit_final_x"] = ax
                row["audit_final_err"] = None if ax is None else round(abs(ax - spec["target_x"]), 4)
            except Exception as e:
                row["error"] = repr(e)
            finally:
                _, rem = kill_own(own_pid)
                row["remaining_pids"] = rem
                leftover_all.update(rem)
            rows.append(row)
            print(f"[task {tid:02d}/{len(tasks)}] success={row['success']} rounds={len(row['rounds'])} "
                  f"final_err={row['final_err_norm']} audit_err={row['audit_final_err']} error={row['error']}",
                  flush=True)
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
    n_ok = sum(1 for r in rows if r["success"])
    summary = {"n": len(rows), "success": n_ok, "success_rate": round(n_ok / max(1, len(rows)), 4),
               "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
               "qgis_minimized": qg_min, "qgis_restored": qg_restored,
               "seconds": round(time.time() - t_all, 1), "verdict": "562-live-ok" if len(rows) == 20 else "partial"}
    res = {"status": "ok",
           "meta": {"note": "M562 live evaluation of generic visual feedback controller on GIMP holdout 20 tasks "
                            "(frozen M550 detector + tol 0.004 + 1-key probe px/key + multi-round servoing; feedback "
                            "loop uses screenshots only; headless XCF read audit only; 0 train/0 collect)",
                    "checkpoint_or_controller": "handcrafted generic visual servoing (no trained model)",
                    "tol": TOL, "max_rounds": MAX_ROUNDS},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
