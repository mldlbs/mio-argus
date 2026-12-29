"""M736: SumatraPDF live screenshot-only retest with a generic client-area safety
guard (mask M687 heat grid to foreground app client rect; never click outside).
Targets 打开/打印 x3 trials; frozen M687 197k full-screen sliding + generic
new-window/float32 pixel feedback + Esc/WM_CLOSE own windows. 0 training.
Prereg: results/paper/M736_PREREG.md.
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
import win32process  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m691_fullscreen_sliding_eval as M691  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402
import m720_live_screenshot_float32_confirm as M720  # noqa: E402
import m724_live_screenshot_writer_crossover as M724  # noqa: E402

OUT = ROOT / "results/computer_use/m736_sumatrapdf_clientguard.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m736_scratch"
TARGETS = ["打开", "打印"]
GT_ROLES = {"Button", "MenuItem"}
GH, GW, CELL = 360, 640, 4
H0, W0, CH, CW = 1440, 2560, 288, 512
POSITIONS = [(x, y) for y in range(0, H0 - CH + 1, 96) for x in range(0, W0 - CW + 1, 128)]


def client_rect_px(h, inset=2):
    l, t, r, b = win32gui.GetClientRect(h)
    ox, oy = win32gui.ClientToScreen(h, (0, 0))
    x0, y0, x1, y1 = ox + l + inset, oy + t + inset, ox + r - inset, oy + b - inset
    return [int(x0), int(y0), int(x1), int(y1)]


def predict_word_client(model, img_t, wi, dev, client_rect, bs=64):
    t0 = time.time()
    heat = np.full((GH, GW), -1e9, dtype=np.float32)
    with torch.no_grad():
        for i in range(0, len(POSITIONS), bs):
            chunk = POSITIONS[i:i + bs]
            xs = [img_t[:, y:y + CH, x:x + CW] for x, y in chunk]
            xb = M687.norm(torch.stack(xs)).to(dev)
            logits = model(xb)[:, wi].cpu().numpy()
            for b, (x, y) in enumerate(chunk):
                gx, gy = x // CELL, y // CELL
                sl = np.s_[gy:gy + 72, gx:gx + 128]
                np.maximum(heat[sl], logits[b], out=heat[sl])
    # raw (unmasked) argmax for diagnosis only
    gi_raw = int(np.argmax(heat))
    rr, rc = divmod(gi_raw, GW)
    raw_px = (rc + 0.5) * CELL
    raw_py = (rr + 0.5) * CELL
    # generic client-area mask
    x0, y0, x1, y1 = client_rect
    gxs = (np.arange(GW) + 0.5) * CELL
    gys = (np.arange(GH) + 0.5) * CELL
    mask = ((gxs[None, :] >= x0) & (gxs[None, :] <= x1) &
            (gys[:, None] >= y0) & (gys[:, None] <= y1))
    masked = np.where(mask, heat, -1e9)
    gi = int(np.argmax(masked))
    row_, col_ = divmod(gi, GW)
    px = (col_ + 0.5) * CELL
    py = (row_ + 0.5) * CELL
    in_client = bool(x0 <= px <= x1 and y0 <= py <= y1)
    return (float(px), float(py), len(POSITIONS), round(time.time() - t0, 2),
            float(masked.max()), in_client, [round(raw_px, 1), round(raw_py, 1)])


def visible_top_windows():
    out = {}

    def cb(h, _):
        if win32gui.IsWindowVisible(h):
            t = (win32gui.GetWindowText(h) or "").strip()
            if t:
                try:
                    _, wpid = win32process.GetWindowThreadProcessId(h)
                except Exception:
                    wpid = -1
                out[h] = {"title": t, "class": win32gui.GetClassName(h), "pid": wpid}
        return True

    win32gui.EnumWindows(cb, None)
    return out


def run_trial(model, vmap, target, ti_target, ti, dev):
    row = {"app": "sumatrapdf", "target": target, "trial": ti + 1,
           "task": "SumatraPDF live screenshot-only holdout with generic client-area guard: "
                   "masked M687 sliding -> click inside client only -> generic feedback -> Esc/WM_CLOSE restore",
           "success": False, "operational_complete": False, "guard_violation": False, "error": None}
    prof_pdf = SCRATCH / f"m736_probe_t{ti_target+1}_r{ti+1}.pdf"
    proc = None
    try:
        SCRATCH.mkdir(parents=True, exist_ok=True)
        prof_pdf.write_bytes(M.minimal_pdf(f"M736 probe {ti_target+1}-{ti+1}"))
        proc = subprocess.Popen([str(M.APPS["sumatrapdf"]), str(prof_pdf)])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SUMATRA_PDF_FRAME"}, timeout=20)
        if hwnd is None:
            for oh, ot, oc in M.hwnds_for(proc.pid):
                if "sumatra" in (ot or "").lower() or "m736" in (ot or "").lower():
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
        row["client_rect"] = client_rect_px(h, inset=2)
        time.sleep(1.2)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.3)
        base_shot = pyautogui.screenshot().convert("RGB")
        safe = target
        bp = SCRATCH / f"m736_{safe}_r{ti+1}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        base_f = np.asarray(base_shot, dtype=np.float32)
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        cands, _, _ = M247.capture_uia(M.wrap(h))
        gt = M.find_cand(cands, [target], GT_ROLES)
        row["uia_gt_rect"] = None if gt is None else gt.get("rect")
        row["uia_gt_role"] = None if gt is None else gt.get("control_type")
        row["uia_gt_text"] = None if gt is None else gt.get("text")
        px, py, nwin, infer, peak, in_client, raw_xy = predict_word_client(
            model, img_t, vmap[target], dev, row["client_rect"])
        row.update({"pred_xy": [round(px, 1), round(py, 1)], "pred_in_client": in_client,
                    "raw_unmasked_xy": raw_xy, "infer_seconds": infer, "n_windows": nwin})
        if row["uia_gt_rect"] is not None:
            gx, gy, gw, gh = row["uia_gt_rect"]
            row["pred_in_gt_rect"] = bool(gx <= px <= gx + gw and gy <= py <= gy + gh)
        else:
            row["pred_in_gt_rect"] = False
        if not in_client:
            row["error"] = "out_of_client_no_click"
            row["guard_violation"] = True
            return row
        own_pids = set(M.tree_pids(proc.pid))
        before_wins = visible_top_windows()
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
        after_wins = visible_top_windows()
        nonown_new = []
        for hh, info in after_wins.items():
            if hh in before_wins:
                continue
            if info["pid"] in own_pids:
                continue
            nonown_new.append({"hwnd": hh, **info})
        row["nonown_new_windows"] = nonown_new
        if nonown_new:
            row["guard_violation"] = True
            for w in nonown_new:
                try:
                    if "安全" in (w["title"] or "") or "Security" in (w["title"] or ""):
                        win32gui.PostMessage(w["hwnd"], win32con.WM_CLOSE, 0, 0)
                        w["closed_by_cleanup"] = True
                except Exception:
                    pass
            time.sleep(0.5)
        wins2 = M724.new_windows(proc.pid, h)
        restore_shot = pyautogui.screenshot().convert("RGB")
        rp = SCRATCH / f"m736_{safe}_r{ti+1}_restore.png"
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
                  f"err={row['error']} pred={row.get('pred_xy')} raw={row.get('raw_unmasked_xy')} "
                  f"client={row.get('pred_in_client')} gt={row.get('uia_gt_rect')} "
                  f"in_gt={row.get('pred_in_gt_rect')} pd_after={row.get('pd_after')} "
                  f"pd_r={row.get('pd_restore')} restored={row.get('restored')} "
                  f"guard={row.get('guard_violation')} sec={row['trial_seconds']}", flush=True)
        results[target] = rows
    summary = {}
    for target, rows in results.items():
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        op = sum(1 for r in rows if r.get("operational_complete"))
        rst = sum(1 for r in rows if r.get("restored"))
        summary[target] = {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                           "operational_complete": op, "restored": rst,
                           "pred_in_client": [r.get("pred_in_client") for r in rows],
                           "pred_in_gt": [r.get("pred_in_gt_rect") for r in rows],
                           "pd_after": [r.get("pd_after") for r in rows],
                           "pd_restore": [r.get("pd_restore") for r in rows],
                           "infer_seconds": [r.get("infer_seconds") for r in rows],
                           "guard_violations": [r.get("guard_violation") for r in rows],
                           "errors": [r.get("error") for r in rows]}
    total_ok = sum(summary[t]["success"] for t in summary)
    total_op = sum(summary[t]["operational_complete"] for t in summary)
    total_rs = sum(summary[t]["restored"] for t in summary)
    total_n = sum(summary[t]["n"] for t in summary)
    guard_violations = sum(1 for rows in results.values() for r in rows if r.get("guard_violation"))
    open_ok = summary.get("打开", {}).get("success", 0)
    res = {"status": "ok",
           "meta": {"note": "M736 SumatraPDF live screenshot-only retest with generic client-area safety guard (0 train/0 "
                            "collect): mask M687 sliding heat grid to foreground app client rect (GetClientRect + "
                            "ClientToScreen, inset 2px), never click outside client; targets 打开/打印 x3 trials; "
                            "temp minimal PDF launch; frozen M687 197k full-screen sliding raw_max stride 128x96 "
                            "(no UIA/GT at decision) -> click inside client -> generic new-window/float32 pixel "
                            "feedback -> Esc + WM_CLOSE own SumatraPDF new windows -> verify no own new window and "
                            "float32 pd_restore<0.05; non-own new visible window snapshot/guard; own process/temp PDF "
                            "cleanup; screenshots saved",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 984,
                    "targets": TARGETS, "gt_roles": sorted(GT_ROLES),
                    "cleanup": {"own_processes_only": True, "temp_pdfs_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": results, "summary": summary,
           "guard_violations": guard_violations,
           "total_trials_success": total_ok, "total_operational_complete": total_op,
           "total_restored": total_rs, "total_trials": total_n,
           "verdict": "736-ok" if (open_ok >= 2 and guard_violations == 0) else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} open_ok={open_ok}/3 strict={total_ok}/{total_n} "
          f"operational={total_op}/{total_n} restored={total_rs}/{total_n} "
          f"guard_violations={guard_violations} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
