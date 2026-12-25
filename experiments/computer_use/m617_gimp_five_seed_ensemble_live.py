"""M617: live feedforward evaluation of pre-registered M615 five-seed flip-equivariant ensemble+TTA on held-out GIMP 20 tasks.
Per task: screenshot + target_template -> frozen M550 detector centers; generic k=5/10 probe gives
px_per_key; 3 checkpoints (M574 seed0 + M609 seed1/2) predict d_norm with flip TTA averaged; apply
clamp(round(d_pred*392/px_per_key), +/-30) keys ONCE (no multi-round feedback correction); recapture;
success = scale-invariant |c_cur-c_tgt| <= 1.0*px_per_key/392 (<=1 key, also <=0.5 key); headless XCF
read audit ONLY at end. Prereg: results/paper/M617_PREREG.md. 0 train, 0 collect.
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
OUT = ROOT / "results/computer_use/m617_gimp_five_seed_ensemble_live.json"
CKPTS = [
    ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_seed62_m574.pt",
    ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m609_seed1.pt",
    ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m609_seed2.pt",
    ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m615_seed3.pt",
    ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m615_seed4.pt",
]
LIVE_XCF_DIR = SCRATCH / "m617_live_xcf"
SHOT_DIR = SCRATCH / "m617_shots"
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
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


def predict_ensemble_tta(models, dev, cur_path, tpl_path):
    x = load_pair_abs(cur_path, tpl_path).unsqueeze(0).to(dev)
    xf = torch.flip(x, dims=[-1])
    vals = []
    with torch.no_grad():
        for m in models:
            out = 0.5 * (float(m(x).item()) - float(m(xf).item()))
            vals.append(out / 100.0)
    return float(np.mean(vals)), [round(v, 6) for v in vals]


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
    models = []
    tm = time.time()
    for ck in CKPTS:
        model, n_params = build_model()
        state = torch.load(str(ck), map_location="cpu", weights_only=False)
        model.load_state_dict(state["state_dict"])
        model.to(dev).eval()
        models.append(model)
    print(f"[models] loaded {len(models)} x {n_params} dev={dev} in {round(time.time()-tm,2)}s", flush=True)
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
            read_py = SCRATCH / f"m617_read_{tid:02d}.py"
            read_py.write_text(READ_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
            row = {"task": tid, "start_x": spec["start_x"], "target_x": spec["target_x"],
                   "c_target": None if c_tgt is None else round(c_tgt, 4),
                   "probe": None, "px_per_key": None, "d_pred": None, "member_preds": None,
                   "pred_keys": None, "action": None,
                   "tol_le1key": None, "final_c": None, "final_err_norm": None,
                   "success_le1key": False, "success_halfkey": False, "total_keys": 0,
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
                    continue
                # generic robust k=5/10 probe (M565 protocol)
                direction = 1 if c_tgt > c_cur else -1
                c0 = c_cur
                res = press_keys(win, direction * 5)
                if not res.get("ok"):
                    row["error"] = res.get("error")
                    rows.append(row)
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
                                "c_before_probe": round(c0, 4), "c_after_probe": round(c1, 4)}
                row["px_per_key"] = round(pkk, 5)
                row["total_keys"] += probe_keys
                c_cur = c1
                if pkk <= 1e-4:
                    row["error"] = "px_per_key_zero"
                    rows.append(row)
                    continue
                tol1 = 1.0 * pkk / W
                tol05 = 0.5 * pkk / W
                row["tol_le1key"] = round(tol1, 6)
                # learned ensemble + flip TTA prediction from post-probe current screenshot + target template
                d_pred, member_preds = predict_ensemble_tta(models, dev, cur_shot, tpl_abs)
                keys = int(max(-30, min(30, round(d_pred * W / pkk))))
                row["d_pred"] = round(d_pred, 6)
                row["member_preds"] = member_preds
                row["pred_keys"] = keys
                if keys != 0:
                    resA = press_keys(win, keys)
                    row["action"] = resA
                    if resA.get("ok"):
                        row["total_keys"] += abs(keys)
                        c_after = observe(win, SHOT_DIR / f"task{tid:02d}_after.png")
                        if c_after is None:
                            row["error"] = "detector_undecidable_after"
                        else:
                            c_cur = c_after
                    else:
                        row["error"] = resA.get("error")
                else:
                    row["action"] = {"ok": True, "keys": 0, "note": "predicted zero keys"}
                if row["error"] is None and abs(c_tgt - c_cur) <= tol1:
                    row["success_le1key"] = True
                if row["error"] is None and abs(c_tgt - c_cur) <= tol05:
                    row["success_halfkey"] = True
                row["final_c"] = None if c_cur is None else round(c_cur, 4)
                row["final_err_norm"] = None if (c_cur is None or c_tgt is None) else round(abs(c_tgt - c_cur), 5)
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
                  f"pkk={row['px_per_key']} d_pred={row['d_pred']} keys={row['pred_keys']} "
                  f"audit_err={row['audit_final_err']} error={row['error']}", flush=True)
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
    summary = {"n": n, "success_le1key_n": n_le1, "success_le1key_rate": round(n_le1 / max(1, n), 4),
               "success_halfkey_n": n_half, "success_halfkey_rate": round(n_half / max(1, n), 4),
               "audit_error_px_median": None if not audit_errs else sorted(audit_errs)[len(audit_errs) // 2],
               "audit_error_px_max": None if not audit_errs else max(audit_errs),
               "audit_le1px_n": sum(1 for e in audit_errs if e <= 1.0),
               "audit_available_n": len(audit_errs),
               "px_per_key_median": None if not pks else sorted(pks)[len(pks) // 2],
               "px_per_key_min": None if not pks else min(pks),
               "px_per_key_max": None if not pks else max(pks),
               "total_keys_sum": sum(r["total_keys"] for r in rows),
               "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
               "qgis_minimized": qg_min, "qgis_restored": qg_restored,
               "seconds": round(time.time() - t_all, 1),
               "verdict": "617-live-ok" if n == 20 else "partial"}
    res = {"status": "ok",
           "meta": {"note": "M617 live feedforward eval of M609 triple-TTA learned ensemble (M574 seed0 + m609 "
                            "seed1/2, 3x13.7M) on GIMP holdout 20 tasks: screenshot+target template -> frozen M550 "
                            "detector centers; generic k=5/10 probe px_per_key; one-shot predicted keys "
                            "clamp(round(d_pred*392/pkk),+/-30); scale-invariant success <=1 key; headless XCF read "
                            "audit only at end; 0 train/0 collect; eval-only no GIMP tuning",
                    "checkpoints": [str(p.relative_to(ROOT)).replace("\\", "/") for p in CKPTS],
                    "n_models": len(models), "params_per_model": n_params, "ensemble_params": n_params * 3,
                    "device": str(dev)},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
