"""M628: live pure learned 3-pass iterative closed loop (five_12345 TTA) on GIMP holdout 20 tasks.
Per task: probe k=5/10 px_per_key; PASS1 five_12345 flip TTA (seeds1-5) predicts d1 and applies
clamp(round(d1*392/pkk), +/-30) keys; recapture; if not within scale-invariant <=1 key criterion,
PASS2 same five_12345 TTA re-predicts residual d2 from new screenshot + target template and applies
clamp(round(d2*392/pkk), +/-15) keys; recapture; PASS3 same policy clamp +/-5 keys -> recapture. Max 3 learned passes; no handcrafted generic
feedback round rule, no headless oracle in loop; headless XCF read audit ONLY at end.
Prereg: results/paper/M628_PREREG.md. 0 train, 0 collect.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m617_gimp_five_seed_ensemble_live as B  # noqa: E402

CKPT1 = B.ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m609_seed1.pt"
CKPT2 = B.ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m609_seed2.pt"
CKPT3 = B.ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m615_seed3.pt"
CKPT4 = B.ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m615_seed4.pt"
CKPT5 = B.ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_pixelshift_flip_m621_seed5.pt"
M628_CKPTS = [CKPT1, CKPT2, CKPT3, CKPT4, CKPT5]

OUT = ROOT / "results/computer_use/m628_gimp_five12345_three_pass_live.json"
LIVE_XCF_DIR = B.SCRATCH / "m628_live_xcf"
SHOT_DIR = B.SCRATCH / "m628_shots"
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
W = 392


def main():
    t_all = time.time()
    LIVE_XCF_DIR.mkdir(parents=True, exist_ok=True)
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    models = []
    tm = time.time()
    for ck in M628_CKPTS:
        model, n_params = B.build_model()
        state = torch.load(str(ck), map_location="cpu", weights_only=False)
        model.load_state_dict(state["state_dict"])
        model.to(dev).eval()
        models.append(model)
    print(f"[models] loaded {len(models)} x {n_params} dev={dev} in {round(time.time()-tm,2)}s", flush=True)
    d = json.loads(B.GIMP_JSON.read_text(encoding="utf-8"))
    tasks = [{"task": int(r["task"]), "start_x": float(r["start_x"]), "target_x": float(r["target_x"])}
             for r in d["tasks"] if r.get("success")]
    n_gen = B.generate_all_xcfs(tasks, LIVE_XCF_DIR)
    print(f"[gen] fresh live xcfs={n_gen} tasks={len(tasks)}", flush=True)
    qg_hwnd = B.find_qgis_window()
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
            c_tgt = B.generic_center(tpl_abs)
            xcf = LIVE_XCF_DIR / f"task{tid:02d}.xcf"
            read_py = B.SCRATCH / f"m628_read_{tid:02d}.py"
            read_py.write_text(B.READ_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
            row = {"task": tid, "start_x": spec["start_x"], "target_x": spec["target_x"],
                   "c_target": None if c_tgt is None else round(c_tgt, 4),
                   "probe": None, "px_per_key": None, "passes": [],
                   "tol_le1key": None, "final_c": None, "final_err_norm": None,
                   "success_le1key": False, "success_halfkey": False, "total_keys": 0,
                   "audit_final_x": None, "audit_final_err": None, "error": None, "remaining_pids": []}
            proc = subprocess.Popen([str(B.GIMP_GUI), str(xcf)])
            own_pid = proc.pid
            try:
                win, red, dialogs, err = B.setup_gimp(own_pid)
                if err:
                    row["error"] = err
                    rows.append(row)
                    print(f"[task {tid:02d}/{len(tasks)}] ERROR {err}", flush=True)
                    continue
                shot0 = SHOT_DIR / f"task{tid:02d}_init.png"
                c_cur = B.observe(win, shot0)
                if c_cur is None or c_tgt is None:
                    row["error"] = "detector_undecidable_initial"
                    rows.append(row)
                    continue
                direction = 1 if c_tgt > c_cur else -1
                c0 = c_cur
                res = B.press_keys(win, direction * 5)
                if not res.get("ok"):
                    row["error"] = res.get("error")
                    rows.append(row)
                    continue
                probe_shot = SHOT_DIR / f"task{tid:02d}_probe5.png"
                c1 = B.observe(win, probe_shot)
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
                    res2 = B.press_keys(win, direction * 5)
                    if not res2.get("ok"):
                        row["error"] = res2.get("error")
                        rows.append(row)
                        continue
                    cur_shot = SHOT_DIR / f"task{tid:02d}_probe10.png"
                    c2 = B.observe(win, cur_shot)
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
                                "probe_keys": probe_keys, "px_per_key": round(pkk, 5)}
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
                # up to 3 learned passes (same five_12345 TTA policy)
                for ps in range(1, 4):
                    if abs(c_tgt - c_cur) <= tol1:
                        break
                    d_pred, member_preds = B.predict_ensemble_tta(models, dev, cur_shot, tpl_abs)
                    cap_k = 30 if ps == 1 else (15 if ps == 2 else 5)
                    keys = int(max(-cap_k, min(cap_k, round(d_pred * W / pkk))))
                    pr = {"pass": ps, "d_pred": round(d_pred, 6), "member_preds": member_preds,
                          "keys": keys, "c_before": round(c_cur, 4)}
                    if keys != 0:
                        resA = B.press_keys(win, keys)
                        pr["action"] = resA
                        if resA.get("ok"):
                            row["total_keys"] += abs(keys)
                            next_shot = SHOT_DIR / f"task{tid:02d}_after_p{ps}.png"
                            c_after = B.observe(win, next_shot)
                            if c_after is None:
                                row["error"] = f"detector_undecidable_after_pass{ps}"
                                row["passes"].append(pr)
                                break
                            c_cur = c_after
                            cur_shot = next_shot
                        else:
                            row["error"] = resA.get("error")
                            row["passes"].append(pr)
                            break
                    else:
                        pr["action"] = {"ok": True, "keys": 0, "note": "predicted zero keys"}
                    pr["c_after"] = round(c_cur, 4)
                    pr["err_after"] = round(abs(c_tgt - c_cur), 5)
                    row["passes"].append(pr)
                if row["error"] is None and abs(c_tgt - c_cur) <= tol1:
                    row["success_le1key"] = True
                if row["error"] is None and abs(c_tgt - c_cur) <= tol05:
                    row["success_halfkey"] = True
                row["final_c"] = None if c_cur is None else round(c_cur, 4)
                row["final_err_norm"] = None if (c_cur is None or c_tgt is None) else round(abs(c_tgt - c_cur), 5)
                ax, _, _ = B.read_offsets(read_py)
                row["audit_final_x"] = ax
                row["audit_final_err"] = None if ax is None else round(abs(ax - spec["target_x"]), 4)
            except Exception as e:
                row["error"] = repr(e)
            finally:
                _, rem = B.kill_own(own_pid)
                row["remaining_pids"] = rem
                leftover_all.update(rem)
            rows.append(row)
            print(f"[task {tid:02d}/{len(tasks)}] le1={row['success_le1key']} half={row['success_halfkey']} "
                  f"pkk={row['px_per_key']} passes={[(p['keys'], p['c_after']) for p in row['passes']]} "
                  f"totalkeys={row['total_keys']} audit_err={row['audit_final_err']} error={row['error']}", flush=True)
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
    n_pass2 = sum(1 for r in rows if len(r["passes"]) >= 2)
    summary = {"n": n, "success_le1key_n": n_le1, "success_le1key_rate": round(n_le1 / max(1, n), 4),
               "success_halfkey_n": n_half, "success_halfkey_rate": round(n_half / max(1, n), 4),
               "audit_error_px_median": None if not audit_errs else sorted(audit_errs)[len(audit_errs) // 2],
               "audit_error_px_max": None if not audit_errs else max(audit_errs),
               "audit_le1px_n": sum(1 for e in audit_errs if e <= 1.0),
               "px_per_key_median": None if not pks else sorted(pks)[len(pks) // 2],
               "px_per_key_min": None if not pks else min(pks), "px_per_key_max": None if not pks else max(pks),
               "pass2_used_n": n_pass2, "pass3_used_n": sum(1 for r in rows if len(r["passes"]) >= 3), "passes_total": sum(len(r["passes"]) for r in rows),
               "total_keys_sum": sum(r["total_keys"] for r in rows),
               "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
               "qgis_minimized": qg_min, "qgis_restored": qg_restored,
               "seconds": round(time.time() - t_all, 1),
               "verdict": "628-live-ok" if n == 20 else "partial"}
    res = {"status": "ok",
           "meta": {"note": "M628 live pure learned 3-pass iterative closed loop on GIMP holdout 20 tasks (fresh XCF; "
                            "five_12345 flip TTA (seeds1-5), 5x13.7M=68.5M): PASS1 clamp +/-30 -> recapture; PASS2 +/-15 -> recapture; PASS3 +/-5 -> recapture; "
                            "if not <=1 key, same learned policy re-predicts residual from new screenshot each pass and "
                            "applies clamp +/-15 (pass2) / +/-5 (pass3) keys; no handcrafted generic feedback round rule, no headless oracle "
                            "in loop; headless XCF read audit only at end; 0 train/0 collect; eval-only no tuning",
                    "checkpoints": [str(p.relative_to(ROOT)).replace("\\", "/") for p in M628_CKPTS],
                    "n_models": len(models), "params_per_model": n_params, "ensemble_params": n_params * 5,
                    "device": str(dev)},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
