"""M670: cross-spec live validation of frozen learned vision five_12345 flip-TTA ensemble
(68.5M<1e8) + M660 generic online-LS closed loop on GIMP seed61 and seed62 fresh-XCF task
specs (20+20 tasks), eval-only, 0 training, 0 collection, no tuning.
Prereg: results/paper/M670_PREREG.md.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m617_gimp_five_seed_ensemble_live as B  # noqa: E402
from m669_learned_vision_m660_online_live import (  # noqa: E402
    EnsemblePredictor, CANON_SCALE, CANON_EXT,
)

OUT = ROOT / "results/computer_use/m670_cross_spec_live.json"
SHOT_ROOT = B.SCRATCH / "m670_shots"
XCF_ROOT = B.SCRATCH / "m670_xcf"
SPECS = [
    ("seed61", ROOT / "results/computer_use/m623_gimp_seed61_eval_collection.json"),
    ("seed62", ROOT / "results/computer_use/m632_gimp_seed62_eval_collection.json"),
]


def run_spec_set(spec_name, coll_path, predictor, spec_rows):
    d = json.loads(coll_path.read_text(encoding="utf-8"))
    tasks = [{"task": int(r["task"]), "start_x": float(r["start_x"]), "target_x": float(r["target_x"]),
              "target_template_png": r["target_template_png"]} for r in d["tasks"] if r.get("success")]
    xcf_dir = XCF_ROOT / spec_name
    shot_dir = SHOT_ROOT / spec_name
    xcf_dir.mkdir(parents=True, exist_ok=True)
    shot_dir.mkdir(parents=True, exist_ok=True)
    n_gen = B.generate_all_xcfs(tasks, xcf_dir)
    print(f"[gen {spec_name}] fresh live xcfs={n_gen} tasks={len(tasks)}", flush=True)
    for spec in tasks:
        tid = spec["task"]
        tpl_abs = ROOT / spec["target_template_png"]
        xcf = xcf_dir / f"task{tid:02d}.xcf"
        read_py = B.SCRATCH / f"m670_{spec_name}_read_{tid:02d}.py"
        read_py.write_text(B.READ_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
        row = {"spec": spec_name, "task": tid, "start_x": spec["start_x"], "target_x": spec["target_x"],
               "probe": None, "px_per_key": None, "moves": [],
               "d_final_px": None, "final_keys": None, "success_le1key": False, "success_halfkey": False,
               "audit_final_x": None, "audit_final_err": None, "total_keys": 0,
               "error": None, "remaining_pids": []}
        proc = subprocess.Popen([str(B.GIMP_GUI), str(xcf)])
        own_pid = proc.pid
        try:
            win, red, dialogs, err = B.setup_gimp(own_pid)
            if err:
                row["error"] = err
                spec_rows.append(row)
                print(f"[{spec_name} task {tid:02d}/{len(tasks)}] ERROR {err}", flush=True)
                continue
            shot0 = shot_dir / f"task{tid:02d}_init.png"
            B.cap_png(shot0, win)
            d0, mem0 = predictor.predict_px(shot0, tpl_abs)
            direction = 1 if d0 > 0 else -1
            res = B.press_keys(win, direction * 5)
            if not res.get("ok"):
                row["error"] = res.get("error")
                spec_rows.append(row)
                continue
            shot1 = shot_dir / f"task{tid:02d}_probe5.png"
            B.cap_png(shot1, win)
            d1, mem1 = predictor.predict_px(shot1, tpl_abs)
            delta1 = d0 - d1
            probe_keys = 5
            total_keys = 5
            obs = [(direction * 5, delta1)]
            d_cur = d1
            if abs(delta1) < 0.6:
                res2 = B.press_keys(win, direction * 5)
                if not res2.get("ok"):
                    row["error"] = res2.get("error")
                    spec_rows.append(row)
                    continue
                shot2 = shot_dir / f"task{tid:02d}_probe10.png"
                B.cap_png(shot2, win)
                d2, mem2 = predictor.predict_px(shot2, tpl_abs)
                delta2 = d1 - d2
                obs.append((direction * 5, delta2))
                probe_keys = 10
                total_keys = 10
                d_cur = d2
            num = sum(k * dv for k, dv in obs)
            den = sum(k * k for k, dv in obs)
            g_hat = num / den if den > 0 and num > 1e-4 else None
            if g_hat is None or g_hat <= 1e-3:
                row["error"] = f"gain_estimate_failed obs={obs}"
                row["probe"] = {"direction": direction, "d0_px": round(d0, 4), "d1_px": round(d1, 4),
                                "obs": [(k, round(v, 4)) for k, v in obs]}
                spec_rows.append(row)
                continue
            row["probe"] = {"direction": direction, "probe_keys": probe_keys,
                            "d0_px": round(d0, 4), "d1_after_px": round(d1, 4),
                            "obs": [(k, round(v, 4)) for k, v in obs],
                            "members0_px": mem0, "members1_px": mem1}
            for rnd in range(3):
                if abs(d_cur) <= g_hat * 1.0:
                    break
                keys = int(round(d_cur / g_hat))
                keys = max(-30, min(30, keys))
                if keys == 0:
                    keys = 1 if d_cur > 0 else -1
                resA = B.press_keys(win, keys)
                mv = {"round": rnd + 1, "d_before_px": round(d_cur, 4), "keys": int(keys),
                      "action": resA, "g_hat_before": round(g_hat, 5)}
                if not resA.get("ok"):
                    mv["error"] = resA.get("error")
                    row["moves"].append(mv)
                    row["error"] = resA.get("error")
                    break
                total_keys += abs(int(keys))
                shotN = shot_dir / f"task{tid:02d}_after_r{rnd+1}.png"
                B.cap_png(shotN, win)
                d_new, memN = predictor.predict_px(shotN, tpl_abs)
                delta = d_cur - d_new
                obs.append((keys, delta))
                num = sum(k * dv for k, dv in obs)
                den = sum(k * k for k, dv in obs)
                if den > 0 and num > 1e-4:
                    g_hat = max(1e-3, num / den)
                mv["d_after_px"] = round(d_new, 4)
                mv["delta_center_px"] = round(delta, 4)
                mv["g_hat_after"] = round(g_hat, 5)
                mv["members_px"] = memN
                row["moves"].append(mv)
                d_cur = d_new
            row["px_per_key"] = round(g_hat, 5)
            row["d_final_px"] = round(d_cur, 4)
            row["final_keys"] = round(d_cur / g_hat, 3)
            if row["error"] is None and abs(d_cur) <= g_hat * 1.0:
                row["success_le1key"] = True
            if row["error"] is None and abs(d_cur) <= g_hat * 0.5:
                row["success_halfkey"] = True
            row["total_keys"] = total_keys
            ax, _, _ = B.read_offsets(read_py)
            row["audit_final_x"] = ax
            row["audit_final_err"] = None if ax is None else round(abs(ax - spec["target_x"]), 4)
        except Exception as e:
            row["error"] = repr(e)
        finally:
            _, rem = B.kill_own(own_pid)
            row["remaining_pids"] = rem
        spec_rows.append(row)
        print(f"[{spec_name} task {tid:02d}/{len(tasks)}] le1={row['success_le1key']} "
              f"half={row['success_halfkey']} g={row['px_per_key']} "
              f"moves={[(m['keys'], m.get('d_after_px')) for m in row['moves']]} keys={row['total_keys']} "
              f"audit_err={row['audit_final_err']} error={row['error']}", flush=True)
    return tasks


def summarize(rows):
    n = len(rows)
    n_le1 = sum(1 for r in rows if r["success_le1key"])
    n_half = sum(1 for r in rows if r["success_halfkey"])
    audit_errs = [r["audit_final_err"] for r in rows if r["audit_final_err"] is not None]
    pkks = [r["px_per_key"] for r in rows if r["px_per_key"] is not None]
    audit_med = None if not audit_errs else sorted(audit_errs)[len(audit_errs) // 2]
    return {
        "n": n, "success_le1key_n": n_le1,
        "success_le1key_rate": round(n_le1 / max(1, n), 4),
        "success_halfkey_n": n_half,
        "success_halfkey_rate": round(n_half / max(1, n), 4),
        "audit_error_px_median": audit_med,
        "audit_error_px_max": None if not audit_errs else max(audit_errs),
        "audit_le1px_n": sum(1 for e in audit_errs if e <= 1.0),
        "px_per_key_median": None if not pkks else sorted(pkks)[len(pkks) // 2],
        "px_per_key_min": None if not pkks else min(pkks),
        "px_per_key_max": None if not pkks else max(pkks),
        "total_keys_sum": sum(r["total_keys"] for r in rows),
        "remaining_pids": sorted({p for r in rows for p in r["remaining_pids"]}),
    }


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    predictor = EnsemblePredictor(dev)
    print(f"[model] five_12345 TTA loaded models={predictor.n_models} per={predictor.n_params} "
          f"total={predictor.total_params} dev={dev}", flush=True)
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
    per_spec_rows = {}
    qg_restored = False
    try:
        for spec_name, coll_path in SPECS:
            rs = []
            run_spec_set(spec_name, coll_path, predictor, rs)
            rows.extend(rs)
            per_spec_rows[spec_name] = rs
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
    overall = summarize(rows)
    overall["qgis_ok"] = qg_ok
    overall["qgis_minimized"] = qg_min
    overall["qgis_restored"] = qg_restored
    overall["remaining_pids"] = sorted({p for r in rows for p in r["remaining_pids"]})
    overall["seconds"] = round(time.time() - t_all, 1)
    per_spec = {k: summarize(v) for k, v in per_spec_rows.items()}
    m669_seed60_le1 = 20
    combined_le1 = m669_seed60_le1 + overall["success_le1key_n"]
    combined_n = 20 + overall["n"]
    robust_met = bool(combined_le1 >= 54 and
                      all(per_spec[k]["success_le1key_n"] >= 17 for k in per_spec) and
                      overall["audit_error_px_median"] is not None and
                      overall["audit_error_px_median"] <= 1.0)
    overall["combined_with_m669_seed60"] = {
        "n": combined_n, "success_le1key_n": combined_le1,
        "success_le1key_rate": round(combined_le1 / combined_n, 4),
        "robust_criterion_ge54of60_and_each_spec_ge17_and_audit_median_le1": robust_met,
    }
    overall["verdict"] = "670-live-ok" if overall["n"] == 40 else "partial"
    res = {"status": "ok",
           "meta": {"note": "M670 cross-spec live validation of frozen learned vision five_12345 flip-TTA ensemble "
                            "(seeds 1-5, 5x13.7M=68.5M<1e8, trained only on non-GIMP training-domain data) + M660 "
                            "generic online LS system-ID closed loop (probe k=5/10, LS gain update, up to 3 rounds, "
                            "clamp +-30) on GIMP seed61 and seed62 fresh-XCF task specs (20+20 tasks), eval-only live, "
                            "no tuning, 0 train/0 collect; headless XCF read audit only at end",
                    "n_tasks": len(rows), "n_models": predictor.n_models,
                    "params_per_model": predictor.n_params, "total_params": predictor.total_params,
                    "seconds": round(time.time() - t_all, 1)},
           "summary": overall, "per_spec": per_spec, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(overall, ensure_ascii=False), flush=True)
    print("[per_spec]", json.dumps(per_spec, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
