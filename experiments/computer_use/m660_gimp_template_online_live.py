"""M660 Part B: GIMP live holdout (eval-only, no tuning) traditional template-match vision +
online least-squares system identification closed loop (probe k=5/10, up to 3 rounds).
0 training, 0 collection. Prereg: results/paper/M660_PREREG.md.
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
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m617_gimp_five_seed_ensemble_live as B  # noqa: E402

OUT = ROOT / "results/computer_use/m660_gimp_template_online_live.json"
LIVE_XCF_DIR = B.SCRATCH / "m660_live_xcf"
SHOT_DIR = B.SCRATCH / "m660_shots"
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
W, H = 392, 248


def bbox_center_bgr(img):
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None, None
    cands = []
    for k in range(1, n):
        area = int(stats[k, cv2.CC_STAT_AREA])
        if area < 20:
            continue
        x, y, ww, hh = [int(stats[k, i]) for i in range(4)]
        touches = bool(x <= 0 or y <= 0 or x + ww >= w or y + hh >= h)
        cands.append((k, area, touches))
    if not cands:
        return None, None
    interior = [c for c in cands if not c[2]]
    pool = interior if interior else cands
    k = max(pool, key=lambda c: c[1])[0]
    x, y, ww, hh = [int(stats[k, i]) for i in range(4)]
    return float(cents[k][0]), (x, y, ww, hh)


def template_measure_px(cur_path, tpl_path):
    """Return (d_px = target_center - current_center in 392-wide image px, meta)."""
    cur = cv2.imread(str(cur_path))
    tpl = cv2.imread(str(tpl_path))
    if cur is None or tpl is None:
        return None, "missing"
    if cur.shape[:2] != (H, W):
        cur = cv2.resize(cur, (W, H))
    if tpl.shape[:2] != (H, W):
        tpl = cv2.resize(tpl, (W, H))
    c_tpl, bbox = bbox_center_bgr(tpl)
    if bbox is not None:
        x, y, ww, hh = bbox
        m = 3
        x0, y0 = max(0, x - m), max(0, y - m)
        x1, y1 = min(W, x + ww + m), min(H, y + hh + m)
        tg = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1]
        cg = cv2.cvtColor(cur, cv2.COLOR_BGR2GRAY)
        res = cv2.matchTemplate(cg, tg, cv2.TM_CCOEFF_NORMED)
        _, maxv, _, maxloc = cv2.minMaxLoc(res)
        if maxv >= 0.15:
            mx, my = maxloc
            center_cur_px = mx + (x - x0) + ww / 2.0
            center_tpl_px = x + ww / 2.0
            return float(center_tpl_px - center_cur_px), {"method": "tm", "score": round(float(maxv), 4)}
    # fallback phase correlation (sign +1 fixed from M658 synthetic base convention)
    a = cv2.cvtColor(cur, cv2.COLOR_BGR2GRAY).astype(np.float32)
    b = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY).astype(np.float32)
    win = cv2.createHanningWindow((W, H), cv2.CV_32F)
    try:
        (dx, dy), resp = cv2.phaseCorrelate(a, b, win)
        if np.isfinite(dx):
            return float(dx), {"method": "phase", "resp": round(float(resp), 4)}
    except Exception:
        pass
    c_cur, _ = bbox_center_bgr(cur)
    if c_tpl is not None and c_cur is not None:
        return float((c_tpl - c_cur) * W), {"method": "centroid"}
    return None, "vision_failed"


def main():
    t_all = time.time()
    LIVE_XCF_DIR.mkdir(parents=True, exist_ok=True)
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    d = json.loads(B.GIMP_JSON.read_text(encoding="utf-8"))
    tasks = [{"task": int(r["task"]), "start_x": float(r["start_x"]), "target_x": float(r["target_x"]),
              "target_template_png": r["target_template_png"]} for r in d["tasks"] if r.get("success")]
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
            tpl_abs = ROOT / spec["target_template_png"]
            xcf = LIVE_XCF_DIR / f"task{tid:02d}.xcf"
            read_py = B.SCRATCH / f"m660_read_{tid:02d}.py"
            read_py.write_text(B.READ_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
            row = {"task": tid, "start_x": spec["start_x"], "target_x": spec["target_x"],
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
                    rows.append(row)
                    print(f"[task {tid:02d}/{len(tasks)}] ERROR {err}", flush=True)
                    continue
                shot0 = SHOT_DIR / f"task{tid:02d}_init.png"
                B.cap_png(shot0, win)
                d0, m0 = template_measure_px(shot0, tpl_abs)
                if d0 is None:
                    row["error"] = "vision_failed_initial"
                    rows.append(row)
                    print(f"[task {tid:02d}/{len(tasks)}] ERROR vision_failed_initial meta={m0}", flush=True)
                    continue
                direction = 1 if d0 > 0 else -1
                # probe k=5
                res = B.press_keys(win, direction * 5)
                if not res.get("ok"):
                    row["error"] = res.get("error")
                    rows.append(row)
                    continue
                shot1 = SHOT_DIR / f"task{tid:02d}_probe5.png"
                B.cap_png(shot1, win)
                d1, m1 = template_measure_px(shot1, tpl_abs)
                if d1 is None:
                    row["error"] = "vision_failed_probe5"
                    rows.append(row)
                    continue
                delta1 = d0 - d1  # observed center increase in image px (signed along direction)
                probe_keys = 5
                total_keys = 5
                obs = [(direction * 5, delta1)]
                d_cur, cur_meta = d1, m1
                if abs(delta1) < 0.6:
                    res2 = B.press_keys(win, direction * 5)
                    if not res2.get("ok"):
                        row["error"] = res2.get("error")
                        rows.append(row)
                        continue
                    shot2 = SHOT_DIR / f"task{tid:02d}_probe10.png"
                    B.cap_png(shot2, win)
                    d2, m2 = template_measure_px(shot2, tpl_abs)
                    if d2 is None:
                        row["error"] = "vision_failed_probe10"
                        rows.append(row)
                        continue
                    delta2 = d1 - d2
                    obs.append((direction * 5, delta2))
                    probe_keys = 10
                    total_keys = 10
                    d_cur, cur_meta = d2, m2
                num = sum(k * dv for k, dv in obs)
                den = sum(k * k for k, dv in obs)
                g_hat = num / den if den > 0 and num > 1e-4 else None
                if g_hat is None or g_hat <= 1e-3:
                    row["error"] = f"gain_estimate_failed obs={obs}"
                    row["probe"] = {"direction": direction, "d0_px": round(d0, 4), "d1_px": round(d1, 4),
                                    "obs": obs, "meta0": m0, "meta1": m1}
                    rows.append(row)
                    continue
                row["probe"] = {"direction": direction, "probe_keys": probe_keys,
                                "d0_px": round(d0, 4), "d1_after_px": round(d1, 4),
                                "obs": [(k, round(v, 4)) for k, v in obs], "meta0": m0, "meta1": m1}
                timeout_flag = False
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
                    shotN = SHOT_DIR / f"task{tid:02d}_after_r{rnd+1}.png"
                    B.cap_png(shotN, win)
                    d_new, m_new = template_measure_px(shotN, tpl_abs)
                    if d_new is None:
                        mv["error"] = "vision_failed_after_move"
                        row["moves"].append(mv)
                        row["error"] = "vision_failed_after_move"
                        break
                    delta = d_cur - d_new
                    obs.append((keys, delta))
                    num = sum(k * dv for k, dv in obs)
                    den = sum(k * k for k, dv in obs)
                    if den > 0 and num > 1e-4:
                        g_hat = max(1e-3, num / den)
                    mv["d_after_px"] = round(d_new, 4)
                    mv["delta_center_px"] = round(delta, 4)
                    mv["g_hat_after"] = round(g_hat, 5)
                    mv["meta"] = m_new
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
                leftover_all.update(rem)
            rows.append(row)
            print(f"[task {tid:02d}/{len(tasks)}] le1={row['success_le1key']} half={row['success_halfkey']} "
                  f"g={row['px_per_key']} moves={[(m['keys'], m.get('d_after_px')) for m in row['moves']]} "
                  f"keys={row['total_keys']} audit_err={row['audit_final_err']} error={row['error']}", flush=True)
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
    pkks = [r["px_per_key"] for r in rows if r["px_per_key"] is not None]
    summary = {
        "n": n, "success_le1key_n": n_le1, "success_le1key_rate": round(n_le1 / max(1, n), 4),
        "success_halfkey_n": n_half, "success_halfkey_rate": round(n_half / max(1, n), 4),
        "audit_error_px_median": None if not audit_errs else sorted(audit_errs)[len(audit_errs) // 2],
        "audit_error_px_max": None if not audit_errs else max(audit_errs),
        "audit_le1px_n": sum(1 for e in audit_errs if e <= 1.0),
        "px_per_key_median": None if not pkks else sorted(pkks)[len(pkks) // 2],
        "px_per_key_min": None if not pkks else min(pkks), "px_per_key_max": None if not pkks else max(pkks),
        "total_keys_sum": sum(r["total_keys"] for r in rows),
        "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored,
        "seconds": round(time.time() - t_all, 1),
        "verdict": "660-live-ok" if n == 20 else "partial",
    }
    res = {"status": "ok",
           "meta": {"note": "M660 traditional template-match vision (frozen M550 bbox template from target_template; "
                            "fallback phase correlation; fixed score threshold 0.15) + online least-squares system "
                            "identification closed loop, GIMP holdout 20 tasks fresh XCF eval-only no tuning; probe "
                            "k=5/10; up to 3 rounds; headless XCF read audit only at end; 0 train/0 collect",
                    "n_tasks": len(tasks), "seconds": round(time.time() - t_all, 1)},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
