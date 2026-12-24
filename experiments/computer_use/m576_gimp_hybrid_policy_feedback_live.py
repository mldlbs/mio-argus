"""M576: live eval of hybrid controller on held-out GIMP 20 tasks: frozen M574 pixel-shift policy
(policy_phase1_pixelshift_seed62_m574.pt, 13.7M) predicts initial target-center displacement d_c_norm
from screenshot + target template; generic robust k=5/10 probe gives px_per_key; learned initial keys
are applied, then M565 generic visual feedback loop (scale-invariant <=1 key criterion) closes residual.
Feedback loop uses ONLY 392x248 screenshots + frozen M550 border-ignore detector; no headless XCF read
in feedback (audit only at end). Prereg: results/paper/M576_PREREG.md. 0 train, 0 collect.
"""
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
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m418_gimp_fourth_category_probe import GIMP_GUI, SCRATCH, kill_own  # noqa: E402
from m419_gimp_task_calibration import read_offsets, wait_red, READ_CODE  # noqa: E402
from m420_gimp_v1_collection import generate_all_xcfs  # noqa: E402
from m551_phase1_gimp_collect import setup_gimp, generic_center, cap_png  # noqa: E402
from m552_phase1_train_prep import build_model  # noqa: E402

pyautogui.FAILSAFE = False
GIMP_JSON = ROOT / "results/computer_use/m551_phase1_gimp_collection.json"
OUT = ROOT / "results/computer_use/m576_gimp_hybrid_policy_feedback_live.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_seed62_m574.pt"
LIVE_XCF_DIR = SCRATCH / "m576_live_xcf"
SHOT_DIR = SCRATCH / "m576_shots"
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
MAX_ROUNDS = 8
W = 392


def load_pair_abs(cur_path, tpl_path):
    a = cv2.imread(str(cur_path))
    b = cv2.imread(str(tpl_path))
    if a is None or b is None:
        raise RuntimeError(f"missing image {cur_path} or {tpl_path}")
    a = cv2.cvtColor(a, cv2.COLOR_BGR2RGB)
    b = cv2.cvtColor(b, cv2.COLOR_BGR2RGB)
    if a.shape[:2] != (248, W):
        a = cv2.resize(a, (W, 248))
    if b.shape[:2] != (248, W):
        b = cv2.resize(b, (W, 248))
    x = np.concatenate([a, b], axis=2).astype(np.float32) / 255.0
    return torch.from_numpy(np.transpose(x, (2, 0, 1)))


def predict_d_norm(model, dev, cur_path, tpl_path):
    model.eval()
    with torch.no_grad():
        x = load_pair_abs(cur_path, tpl_path).unsqueeze(0).to(dev)
        raw = float(model(x).item())
    return raw / 100.0


def press_keys(win, delta):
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
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tm = time.time()
    model, n_params = build_model()
    ckpt = torch.load(str(CKPT), map_location="cpu", weights_only=False)
    model.load_state_dict(ckpt["state_dict"])
    model.to(dev).eval()
    print(f"[model] loaded {CKPT.name} params={n_params} dev={dev} in {round(time.time()-tm,2)}s", flush=True)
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
            tpl_abs = ROOT / r_src["target_template_png"]
            c_tgt = generic_center(tpl_abs)
            xcf = LIVE_XCF_DIR / f"task{tid:02d}.xcf"
            read_py = SCRATCH / f"m576_read_{tid:02d}.py"
            read_py.write_text(READ_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
            row = {"task": tid, "start_x": spec["start_x"], "target_x": spec["target_x"],
                   "c_target": None if c_tgt is None else round(c_tgt, 4),
                   "probe": None, "px_per_key": None, "learned": None,
                   "rounds": [], "initial_success_before_learn": False,
                   "success_le1key": False, "success_halfkey": False,
                   "final_c": None, "final_err_norm": None, "tol_le1key": None,
                   "total_keys": 0, "n_total_moves": 0,
                   "audit_final_x": None, "audit_final_err": None, "error": None, "remaining_pids": []}
            proc = subprocess.Popen([str(GIMP_GUI), str(xcf)])
            own_pid = proc.pid
            try:
                win, red, dialogs, err = setup_gimp(own_pid)
                if err:
                    row["error"] = err
                    rows.append(row)
                    print(f"[task {tid:02d}/{len(tasks)}] ERROR {err}", flush=True)
                    continue
                shot0 = SHOT_DIR / f"task{tid:02d}_init.png"
                c_cur = observe(win, shot0)
                if c_cur is None or c_tgt is None:
                    row["error"] = "detector_undecidable_initial"
                    rows.append(row)
                    print(f"[task {tid:02d}/{len(tasks)}] ERROR detector_undecidable_initial", flush=True)
                    continue
                # generic robust k=5/10 probe (M565 protocol)
                direction = 1 if c_tgt > c_cur else -1
                c0 = c_cur
                res = press_keys(win, direction * 5)
                if not res.get("ok"):
                    row["error"] = res.get("error")
                    rows.append(row)
                    print(f"[task {tid:02d}/{len(tasks)}] ERROR {row['error']}", flush=True)
                    continue
                probe_shot = SHOT_DIR / f"task{tid:02d}_probe5.png"
                c1 = observe(win, probe_shot)
                if c1 is None:
                    row["error"] = "detector_undecidable_probe5"
                    rows.append(row)
                    continue
                d5 = abs(c1 - c0) * W
                probe_keys = 5
                cur_shot = probe_shot
                pkk = d5 / 5.0
                d10 = None
                if d5 < 0.6:
                    res2 = press_keys(win, direction * 5)
                    if not res2.get("ok"):
                        row["error"] = res2.get("error")
                        rows.append(row)
                        continue
                    cur_shot = SHOT_DIR / f"task{tid:02d}_probe10.png"
                    c2 = observe(win, cur_shot)
                    if c2 is None:
                        row["error"] = "detector_undecidable_probe10"
                        rows.append(row)
                        continue
                    d10 = abs(c2 - c0) * W
                    probe_keys = 10
                    pkk = d10 / 10.0
                    c1 = c2
                row["probe"] = {"direction": direction, "d5": round(d5, 4),
                                "d10": None if d10 is None else round(d10, 4),
                                "probe_keys": probe_keys, "px_per_key": round(pkk, 5),
                                "stable": bool(pkk > 1e-4)}
                row["px_per_key"] = round(pkk, 5)
                row["total_keys"] += probe_keys
                row["n_total_moves"] += probe_keys
                c_cur = c1
                if pkk <= 1e-4:
                    row["error"] = "px_per_key_zero"
                    rows.append(row)
                    print(f"[task {tid:02d}/{len(tasks)}] ERROR px_per_key_zero", flush=True)
                    continue
                tol1 = 1.0 * pkk / W
                tol05 = 0.5 * pkk / W
                row["tol_le1key"] = round(tol1, 6)
                # learned initial displacement from current post-probe screenshot + target template
                d_pred = predict_d_norm(model, dev, cur_shot, tpl_abs)
                init_keys = int(max(-15, min(15, round(d_pred * W / pkk))))
                row["learned"] = {"d_pred": round(d_pred, 6), "initial_keys": init_keys,
                                  "c_before": round(c_cur, 4)}
                if abs(c_tgt - c_cur) <= tol1:
                    row["initial_success_before_learn"] = True
                    row["success_le1key"] = True
                    if abs(c_tgt - c_cur) <= tol05:
                        row["success_halfkey"] = True
                else:
                    if init_keys != 0:
                        resL = press_keys(win, init_keys)
                        if not resL.get("ok"):
                            row["error"] = resL.get("error")
                        else:
                            row["total_keys"] += abs(init_keys)
                            row["n_total_moves"] += abs(init_keys)
                            cL = observe(win, SHOT_DIR / f"task{tid:02d}_learned.png")
                            row["learned"]["c_after"] = None if cL is None else round(cL, 4)
                            row["learned"]["err_after"] = None if cL is None else round(abs(c_tgt - cL), 5)
                            if cL is not None:
                                c_cur = cL
                            else:
                                row["error"] = "detector_undecidable_after_learned"
                    # generic feedback loop
                    if row["error"] is None:
                        for rnd in range(1, MAX_ROUNDS + 1):
                            err_norm = c_tgt - c_cur
                            if abs(err_norm) <= tol1:
                                break
                            remaining = int(round((c_tgt - c_cur) * W / pkk))
                            if remaining == 0:
                                remaining = 1 if err_norm > 0 else -1
                            remaining = int(max(-15, min(15, remaining)))
                            resR = press_keys(win, remaining)
                            if not resR.get("ok"):
                                row["error"] = resR.get("error")
                                break
                            c_after = observe(win, SHOT_DIR / f"task{tid:02d}_r{rnd:02d}.png")
                            row["rounds"].append({"round": rnd, "keys": abs(remaining),
                                                  "dir": "right" if remaining > 0 else "left",
                                                  "c_before": round(c_cur, 4),
                                                  "c_after": None if c_after is None else round(c_after, 4),
                                                  "err_after": None if c_after is None else round(abs(c_tgt - c_after), 5)})
                            row["total_keys"] += abs(remaining)
                            row["n_total_moves"] += abs(remaining)
                            if c_after is None:
                                row["error"] = "detector_undecidable_step"
                                break
                            c_cur = c_after
                        if row["error"] is None and abs(c_tgt - c_cur) <= tol1:
                            row["success_le1key"] = True
                        if row["error"] is None and abs(c_tgt - c_cur) <= tol05:
                            row["success_halfkey"] = True
                row["final_c"] = None if c_cur is None else round(c_cur, 4)
                row["final_err_norm"] = None if (c_cur is None or c_tgt is None) else round(abs(c_tgt - c_cur), 5)
                if row["error"] is None:
                    if abs(c_tgt - c_cur) <= tol1:
                        row["success_le1key"] = True
                    if abs(c_tgt - c_cur) <= tol05:
                        row["success_halfkey"] = True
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
            print(f"[task {tid:02d}/{len(tasks)}] le1={row['success_le1key']} half={row['success_halfkey']} "
                  f"pkk={row['px_per_key']} init_keys={row['learned']['initial_keys'] if row['learned'] else None} "
                  f"rounds={len(row['rounds'])} totalkeys={row['total_keys']} audit_err={row['audit_final_err']} "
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
    n = len(rows)
    n_le1 = sum(1 for r in rows if r["success_le1key"])
    n_half = sum(1 for r in rows if r["success_halfkey"])
    audit_errs = [r["audit_final_err"] for r in rows if r["audit_final_err"] is not None]
    pks = [r["px_per_key"] for r in rows if r["px_per_key"] is not None]
    init_keys_list = [r["learned"]["initial_keys"] for r in rows if r.get("learned")]
    summary = {"n": n, "success_le1key_n": n_le1, "success_le1key_rate": round(n_le1 / max(1, n), 4),
               "success_halfkey_n": n_half, "success_halfkey_rate": round(n_half / max(1, n), 4),
               "audit_error_px_median": None if not audit_errs else sorted(audit_errs)[len(audit_errs) // 2],
               "audit_error_px_max": None if not audit_errs else max(audit_errs),
               "audit_le1px_n": sum(1 for e in audit_errs if e <= 1.0),
               "px_per_key_median": None if not pks else sorted(pks)[len(pks) // 2],
               "px_per_key_min": None if not pks else min(pks), "px_per_key_max": None if not pks else max(pks),
               "initial_keys_median": None if not init_keys_list else sorted(init_keys_list)[len(init_keys_list) // 2],
               "initial_keys_abs_sum": sum(abs(k) for k in init_keys_list),
               "total_keys_sum": sum(r["total_keys"] for r in rows),
               "rounds_sum": sum(len(r["rounds"]) for r in rows),
               "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
               "qgis_minimized": qg_min, "qgis_restored": qg_restored,
               "seconds": round(time.time() - t_all, 1),
               "verdict": "576-live-ok" if n == 20 else "partial"}
    res = {"status": "ok",
           "meta": {"note": "M576 hybrid live eval on GIMP holdout 20 tasks: frozen M574 pixel-shift policy "
                            "(policy_phase1_pixelshift_seed62_m574.pt) initial displacement + M565 generic k=5/10 "
                            "probe/scale-invariant visual feedback loop; feedback screenshots only; headless XCF "
                            "read audit only; 0 train/0 collect; evaluation-only no GIMP tuning",
                    "controller": "hybrid learned prior + generic visual feedback",
                    "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/"),
                    "params": n_params, "max_rounds": MAX_ROUNDS},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
