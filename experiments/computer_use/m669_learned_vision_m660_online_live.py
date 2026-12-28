"""M669 (user-directed continue until goal achieved): frozen learned vision five_12345 flip-TTA
ensemble (5 x 13.7M = 68.5M params, trained only on non-GIMP training-domain data) swapped into
M660's generic online least-squares system-ID closed loop (probe k=5/10, LS gain update, up to 3
rounds, clamp +-30) on GIMP seed60 fresh-XCF 20 tasks, eval-only live. 0 training, 0 collection.
Prereg: results/paper/M669_PREREG.md.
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
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m617_gimp_five_seed_ensemble_live as B  # noqa: E402
from m552_phase1_train_prep import build_model  # noqa: E402

OUT = ROOT / "results/computer_use/m669_learned_vision_m660_online_live.json"
LIVE_XCF_DIR = B.SCRATCH / "m669_live_xcf"
SHOT_DIR = B.SCRATCH / "m669_shots"
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
W, H = 392, 248
SCALE = 100.0
D = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1"
CKPTS = [
    ("seed1", D / "policy_phase1_pixelshift_flip_m609_seed1.pt"),
    ("seed2", D / "policy_phase1_pixelshift_flip_m609_seed2.pt"),
    ("seed3", D / "policy_phase1_pixelshift_flip_m615_seed3.pt"),
    ("seed4", D / "policy_phase1_pixelshift_flip_m615_seed4.pt"),
    ("seed5", D / "policy_phase1_pixelshift_flip_m621_seed5.pt"),
]


def load_pair_abs(cur_path, tpl_path):
    a = cv2.imread(str(cur_path))
    b = cv2.imread(str(tpl_path))
    if a is None or b is None:
        raise RuntimeError(f"missing image {cur_path} or {tpl_path}")
    a = cv2.cvtColor(a, cv2.COLOR_BGR2RGB)
    b = cv2.cvtColor(b, cv2.COLOR_BGR2RGB)
    if a.shape[:2] != (H, W):
        a = cv2.resize(a, (W, H))
    if b.shape[:2] != (H, W):
        b = cv2.resize(b, (W, H))
    x = np.concatenate([a, b], axis=2).astype(np.float32) / 255.0
    return torch.from_numpy(np.transpose(x, (2, 0, 1)))


class EnsemblePredictor:
    def __init__(self, dev):
        self.dev = dev
        self.models = []
        self.n_params = None
        for nm, ck in CKPTS:
            m, n_params = build_model()
            st = torch.load(str(ck), map_location="cpu", weights_only=False)
            m.load_state_dict(st["state_dict"])
            m.to(dev).eval()
            self.models.append(m)
            self.n_params = n_params
        self.n_models = len(self.models)
        self.total_params = int(self.n_params) * self.n_models

    def predict_px(self, cur_path, tpl_path):
        x = load_pair_abs(cur_path, tpl_path).unsqueeze(0).to(self.dev)
        xf = torch.flip(x, dims=[-1])
        vals = []
        with torch.no_grad():
            for m in self.models:
                out = 0.5 * (float(m(x).item()) - float(m(xf).item()))
                vals.append(out / SCALE)  # d_norm
        d_norm = float(np.mean(vals))
        return d_norm * W, [round(v * W, 4) for v in vals]


def main():
    t_all = time.time()
    LIVE_XCF_DIR.mkdir(parents=True, exist_ok=True)
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    predictor = EnsemblePredictor(dev)
    print(f"[model] five_12345 TTA loaded models={predictor.n_models} per={predictor.n_params} "
          f"total={predictor.total_params} dev={dev}", flush=True)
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
            read_py = B.SCRATCH / f"m669_read_{tid:02d}.py"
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
                d0, mem0 = predictor.predict_px(shot0, tpl_abs)
                direction = 1 if d0 > 0 else -1
                res = B.press_keys(win, direction * 5)
                if not res.get("ok"):
                    row["error"] = res.get("error")
                    rows.append(row)
                    continue
                shot1 = SHOT_DIR / f"task{tid:02d}_probe5.png"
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
                        rows.append(row)
                        continue
                    shot2 = SHOT_DIR / f"task{tid:02d}_probe10.png"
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
                    rows.append(row)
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
                    shotN = SHOT_DIR / f"task{tid:02d}_after_r{rnd+1}.png"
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
    audit_med = None if not audit_errs else sorted(audit_errs)[len(audit_errs) // 2]
    audit_le1 = sum(1 for e in audit_errs if e <= 1.0)
    c1_met = bool(n_le1 >= 18 and audit_med is not None and audit_med <= 1.0)
    summary = {
        "n": n, "success_le1key_n": n_le1, "success_le1key_rate": round(n_le1 / max(1, n), 4),
        "success_halfkey_n": n_half, "success_halfkey_rate": round(n_half / max(1, n), 4),
        "audit_error_px_median": audit_med,
        "audit_error_px_max": None if not audit_errs else max(audit_errs),
        "audit_le1px_n": audit_le1,
        "px_per_key_median": None if not pkks else sorted(pkks)[len(pkks) // 2],
        "px_per_key_min": None if not pkks else min(pkks), "px_per_key_max": None if not pkks else max(pkks),
        "total_keys_sum": sum(r["total_keys"] for r in rows),
        "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored,
        "seconds": round(time.time() - t_all, 1),
        "c1_met_success_le1key_ge18_and_audit_median_le1": c1_met,
        "verdict": "669-live-ok" if n == 20 else "partial",
    }
    res = {"status": "ok",
           "meta": {"note": "M669 frozen learned vision five_12345 flip-TTA ensemble (seeds 1-5, 5x13.7M=68.5M<1e8, "
                            "trained only on non-GIMP training-domain data) + M660 generic online LS system-ID closed "
                            "loop (probe k=5/10, LS gain update, up to 3 rounds, clamp +-30) on GIMP seed60 fresh-XCF "
                            "20 tasks, eval-only live, no tuning, 0 train/0 collect; headless XCF read audit only at "
                            "end",
                    "n_tasks": len(tasks), "n_models": predictor.n_models,
                    "params_per_model": predictor.n_params, "total_params": predictor.total_params,
                    "seconds": round(time.time() - t_all, 1)},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
