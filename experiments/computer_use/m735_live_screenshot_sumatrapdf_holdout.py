"""M735: sixth-app live screenshot-only closed-loop on SumatraPDF (M687 explicit
holdout app; non-LO C++ PDF reader). Targets 打开/打印 x3 trials; frozen M687
197k full-screen sliding + generic new-window/float32 pixel feedback + Esc/
WM_CLOSE own windows. 0 training. Prereg: results/paper/M735_PREREG.md.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m691_fullscreen_sliding_eval as M691  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402
import m717_live_screenshot_only_vlc_help as M717  # noqa: E402
import m720_live_screenshot_float32_confirm as M720  # noqa: E402
import m724_live_screenshot_writer_crossover as M724  # noqa: E402

OUT = ROOT / "results/computer_use/m735_sumatrapdf_live_screenshot_holdout.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m735_scratch"
TARGETS = ["打开", "打印"]
GT_ROLES = {"Button", "MenuItem"}


def run_trial(model, vmap, target, ti_target, ti, dev):
    row = {"app": "sumatrapdf", "target": target, "trial": ti + 1,
           "task": "SumatraPDF live screenshot-only holdout: click->new-window/float32 pixel feedback->Esc/WM_CLOSE restore",
           "success": False, "operational_complete": False, "error": None}
    prof_pdf = SCRATCH / f"m735_probe_t{ti_target+1}_r{ti+1}.pdf"
    proc = None
    try:
        SCRATCH.mkdir(parents=True, exist_ok=True)
        prof_pdf.write_bytes(M.minimal_pdf(f"M735 probe {ti_target+1}-{ti+1}"))
        proc = subprocess.Popen([str(M.APPS["sumatrapdf"]), str(prof_pdf)])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SUMATRA_PDF_FRAME"}, timeout=20)
        if hwnd is None:
            for oh, ot, oc in M.hwnds_for(proc.pid):
                if "sumatra" in (ot or "").lower() or "m735" in (ot or "").lower():
                    hwnd = (oh, ot, oc)
                    break
        if hwnd is None:
            row["error"] = "window_not_found"
            return row
        h, title, cls = hwnd
        row["window_title"] = title
        row["window_class"] = cls
        try:
            win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
            time.sleep(0.6)
        except Exception:
            pass
        row["foreground_ok"] = M703.ensure_fg(h)
        if not row["foreground_ok"]:
            row["error"] = "window_not_foreground"
            return row
        time.sleep(1.2)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.3)
        base_shot = pyautogui.screenshot().convert("RGB")
        safe = target
        bp = SCRATCH / f"m735_{safe}_r{ti+1}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        base_f = np.asarray(base_shot, dtype=np.float32)
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        cands, _, _ = M247.capture_uia(M.wrap(h))
        gt = M.find_cand(cands, [target], GT_ROLES)
        row["uia_gt_rect"] = None if gt is None else gt.get("rect")
        row["uia_gt_role"] = None if gt is None else gt.get("control_type")
        row["uia_gt_text"] = None if gt is None else gt.get("text")
        px, py, nwin, infer, peak = M717.predict_word(model, img_t, vmap[target], dev)
        row.update({"pred_xy": [round(px, 1), round(py, 1)], "infer_seconds": infer, "n_windows": nwin})
        if row["uia_gt_rect"] is not None:
            gx, gy, gw, gh = row["uia_gt_rect"]
            row["pred_in_gt_rect"] = bool(gx <= px <= gx + gw and gy <= py <= gy + gh)
        else:
            row["pred_in_gt_rect"] = False
        pyautogui.click(int(round(px)), int(round(py)))
        time.sleep(1.2)
        after_shot = pyautogui.screenshot().convert("RGB")
        row["pd_after"] = M720.pixdiff_f32(after_shot, base_f)
        wins = M724.new_windows(proc.pid, h)
        row["new_windows"] = wins
        row["opened_feedback"] = bool(len(wins) > 0 or row["pd_after"] > 0.01)
        pyautogui.press("esc")
        time.sleep(0.5)
        wins_esc = M724.new_windows(proc.pid, h)
        row["wins_after_esc"] = len(wins_esc)
        closed = []
        for w in wins_esc:
            try:
                win32gui.PostMessage(w["hwnd"], win32con.WM_CLOSE, 0, 0)
                closed.append({"hwnd": w["hwnd"], "title": w.get("title"), "class": w.get("class")})
            except Exception:
                pass
        row["closed_windows"] = closed
        time.sleep(0.8)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.5)
        wins2 = M724.new_windows(proc.pid, h)
        restore_shot = pyautogui.screenshot().convert("RGB")
        rp = SCRATCH / f"m735_{safe}_r{ti+1}_restore.png"
        restore_shot.save(rp)
        row["screenshot_restore"] = str(rp.relative_to(ROOT)).replace("\\", "/")
        row["pd_restore"] = M720.pixdiff_f32(restore_shot, base_f)
        row["new_windows_after_close"] = len(wins2)
        row["restored"] = bool(len(wins2) == 0 and row["pd_restore"] < 0.05)
        row["operational_complete"] = bool(row["opened_feedback"] and row["restored"])
        row["success"] = bool(row["pred_in_gt_rect"] and row["operational_complete"])
    except Exception as e:
        row["error"] = repr(e)
    finally:
        if proc is not None:
            row["killed_pids"] = M.kill_tree(proc.pid)
        try:
            prof_pdf.unlink(missing_ok=True)
        except Exception:
            pass
        try:
            pyautogui.moveTo(1280, 720)
            pyautogui.press("esc")
        except Exception:
            pass
    return row


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    try:
        shot = pyautogui.screenshot()
        print(f"[desktop] OK {shot.size}", flush=True)
    except Exception as e:
        res = {"status": "desktop_unavailable", "error": repr(e), "verdict": "partial"}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[desktop] unavailable; abort", flush=True)
        return
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ck = torch.load(str(M691.CKPT), map_location="cpu", weights_only=False)
    vocab = list(ck["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    for tg in TARGETS:
        assert tg in vmap, tg
    model = M687.GuiGroundV5(len(vocab)).to(dev)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    results = {}
    for ti_target, target in enumerate(TARGETS):
        rows = []
        for ti in range(3):
            t0 = time.time()
            row = run_trial(model, vmap, target, ti_target, ti, dev)
            row["trial_seconds"] = round(time.time() - t0, 2)
            rows.append(row)
            print(f"[{target} r{ti+1}/3] success={row['success']} op={row['operational_complete']} "
                  f"err={row['error']} pred={row.get('pred_xy')} gt={row.get('uia_gt_rect')} "
                  f"in_gt={row.get('pred_in_gt_rect')} pd_after={row.get('pd_after')} "
                  f"pd_r={row.get('pd_restore')} restored={row.get('restored')} "
                  f"sec={row['trial_seconds']}", flush=True)
        results[target] = rows
    summary = {}
    for target, rows in results.items():
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        op = sum(1 for r in rows if r.get("operational_complete"))
        rst = sum(1 for r in rows if r.get("restored"))
        summary[target] = {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                           "operational_complete": op, "restored": rst,
                           "pred_in_gt": [r.get("pred_in_gt_rect") for r in rows],
                           "pd_after": [r.get("pd_after") for r in rows],
                           "pd_restore": [r.get("pd_restore") for r in rows],
                           "infer_seconds": [r.get("infer_seconds") for r in rows],
                           "errors": [r.get("error") for r in rows]}
    ok_targets = sum(1 for t in summary if summary[t]["success"] >= 2)
    total_ok = sum(summary[t]["success"] for t in summary)
    total_op = sum(summary[t]["operational_complete"] for t in summary)
    total_rs = sum(summary[t]["restored"] for t in summary)
    total_n = sum(summary[t]["n"] for t in summary)
    res = {"status": "ok",
           "meta": {"note": "M735 sixth-app live screenshot-only closed-loop on SumatraPDF (M687 explicit HOLDOUT_APPS, "
                            "excluded from train/vocab; non-LO C++ reader; 0 train/0 collect): 2 old-vocab80 targets "
                            "(打开/打印) x3 trials = 6 trials; temp minimal PDF launch; frozen M687 197k full-screen "
                            "sliding raw_max stride 128x96 (no UIA decision) -> click -> generic new-window/float32 "
                            "pixel feedback -> Esc + WM_CLOSE any remaining own SumatraPDF new window -> verify no new "
                            "window and float32 pd_restore<0.05; GT roles {Button,MenuItem} offline; own SumatraPDF "
                            "process/temp PDF cleaned; screenshots saved",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 983,
                    "targets": TARGETS, "gt_roles": sorted(GT_ROLES),
                    "cleanup": {"own_processes_only": True, "temp_pdfs_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": results, "summary": summary,
           "targets_with_at_least_2_of_3_success": ok_targets,
           "total_trials_success": total_ok, "total_operational_complete": total_op,
           "total_restored": total_rs, "total_trials": total_n,
           "verdict": "735-ok" if ok_targets >= 2 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_targets={ok_targets}/{len(summary)} strict={total_ok}/{total_n} "
          f"operational={total_op}/{total_n} restored={total_rs}/{total_n} elapsed={res['meta']['seconds']}s",
          flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
