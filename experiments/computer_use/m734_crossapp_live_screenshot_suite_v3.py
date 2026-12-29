"""M734: cross-app unified live screenshot-only closed-loop suite v3 (5 apps):
VLC 6 targets + Writer 3 targets + Calc 5 targets, x3 trials each = 42 trials
in one session. Frozen M687 197k full-screen sliding + generic new-window/
float32 pixel feedback + Esc/WM_CLOSE own-window restore. 0 training.
Prereg: results/paper/M730_PREREG.md.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np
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
import m718_live_screenshot_only_multitarget as M718  # noqa: E402
import m720_live_screenshot_float32_confirm as M720  # noqa: E402
import m724_live_screenshot_writer_crossover as M724  # noqa: E402

OUT = ROOT / "results/computer_use/m734_crossapp_live_screenshot_suite_v3.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m734_scratch"
GT_ROLES = {"MenuItem", "Button"}
APP_TARGETS = [
    ("vlc", ["媒体(M) Alt+M", "视图(I) Alt+I", "工具(S) Alt+S", "播放(L) Alt+L", "播放列表", "字幕(T) Alt+T"]),
    ("writer", ["查找与替换", "打印", "拼写"]),
    ("calc", ["查找与替换", "打印", "拼写", "直接导出为 PDF", "打印预览"]),
    ("impress", ["直接导出为 PDF", "打印"]),
    ("draw", ["直接导出为 PDF", "打印"]),
]


def close_template(pid, main_h):
    for hh, tt, cc in M.hwnds_for(pid):
        if hh != main_h and win32gui.IsWindowVisible(hh) and ("模板" in (tt or "") or "Template" in (tt or "")):
            tc, _, _ = M247.capture_uia(M.wrap(hh))
            btn = M.find_cand(tc, ["关闭(C)", "关闭", "Close", "取消", "Cancel"], {"Button"})
            if btn is not None:
                x, y, w, h2 = btn["rect"]
                pyautogui.click(x + w // 2, y + h2 // 2)
            else:
                pyautogui.press("esc")
            time.sleep(1.2)
            return {"title": tt, "class": cc, "closed": True}
    return None


def run_vlc(model, vmap, target, ti, dev):
    row = {"app": "vlc", "target": target, "trial": ti + 1,
           "success": False, "operational_complete": False, "error": None}
    proc = None
    try:
        proc = subprocess.Popen([str(M.APPS["vlc"]), "--no-video", "--no-playlist-autostart"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=20)
        if hwnd is None:
            row["error"] = "window_not_found"
            return row
        h = hwnd[0]
        row["foreground_ok"] = M703.ensure_fg(h)
        if not row["foreground_ok"]:
            row["error"] = "window_not_foreground"
            return row
        time.sleep(1.5)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.3)
        base_shot = pyautogui.screenshot().convert("RGB")
        safe = target.split("(")[0].replace(" ", "_")
        bp = SCRATCH / f"m734_vlc_t{len(target)}_{safe}_r{ti+1}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        base_f = np.asarray(base_shot, dtype=np.float32)
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        cands, _, _ = M247.capture_uia(M.wrap(h))
        gt = M.find_cand(cands, [target], GT_ROLES)
        row["uia_gt_rect"] = None if gt is None else gt.get("rect")
        row["uia_gt_role"] = None if gt is None else gt.get("control_type")
        px, py, nwin, infer, peak = M717.predict_word(model, img_t, vmap[target], dev)
        row.update({"pred_xy": [round(px, 1), round(py, 1)], "infer_seconds": infer, "n_windows": nwin})
        if row["uia_gt_rect"] is not None:
            gx, gy, gw, gh = row["uia_gt_rect"]
            row["pred_in_gt_rect"] = bool(gx <= px <= gx + gw and gy <= py <= gy + gh)
        else:
            row["pred_in_gt_rect"] = False
        pyautogui.click(int(round(px)), int(round(py)))
        time.sleep(1.0)
        after_shot = pyautogui.screenshot().convert("RGB")
        row["pd_after"] = M720.pixdiff_f32(after_shot, base_f)
        pops = M718.popup_windows(proc.pid, h)
        row["opened_feedback"] = bool(len(pops) > 0 or row["pd_after"] > 0.01)
        pyautogui.press("esc")
        time.sleep(0.3)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.8)
        pops2 = M718.popup_windows(proc.pid, h)
        restore_shot = pyautogui.screenshot().convert("RGB")
        rp = SCRATCH / f"m734_vlc_t{len(target)}_{safe}_r{ti+1}_restore.png"
        restore_shot.save(rp)
        row["screenshot_restore"] = str(rp.relative_to(ROOT)).replace("\\", "/")
        row["pd_restore"] = M720.pixdiff_f32(restore_shot, base_f)
        row["wins_after_esc"] = len(pops2)
        row["restored"] = bool(len(pops2) == 0 and row["pd_restore"] < 0.05)
        row["operational_complete"] = bool(row["opened_feedback"] and row["restored"])
        row["success"] = bool(row["pred_in_gt_rect"] and row["operational_complete"])
    except Exception as e:
        row["error"] = repr(e)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)
        try:
            pyautogui.moveTo(1280, 720)
            pyautogui.press("esc")
        except Exception:
            pass
    return row


def run_lo(app, mode, model, vmap, target, ti, dev):
    row = {"app": app, "target": target, "trial": ti + 1,
           "success": False, "operational_complete": False, "error": None}
    prof = Path(tempfile.mkdtemp(prefix=f"m734_{mode}_t{len(target)}_r{ti+1}_"))
    proc = None
    try:
        uri = "file:///" + str(prof).replace("\\", "/")
        proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}",
                                 f"--{mode}", "--norestore", "--nologo"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=35)
        if hwnd is None:
            row["error"] = "window_not_found"
            return row
        h = hwnd[0]
        if mode in ("impress", "draw"):
            time.sleep(4.0)
            tpl = None
            try:
                mc, _, _ = M247.capture_uia(M.wrap(h))
                has_marker = any(("模板" in (c.get("text") or "") or "Template" in (c.get("text") or "")) for c in mc)
                if has_marker:
                    btn = M.find_cand(mc, ["关闭(C)", "关闭", "Close", "取消", "Cancel"], {"Button"})
                    if btn is not None:
                        tx, ty, tw, th = btn["rect"]
                        pyautogui.click(tx + tw // 2, ty + th // 2)
                        tpl = {"detected": True, "close_button": btn.get("text"), "rect": btn.get("rect")}
                        time.sleep(1.5)
                        mc2, _, _ = M247.capture_uia(M.wrap(h))
                        tpl["still_markers"] = any(("模板" in (c.get("text") or "") or "Template" in (c.get("text") or "")) for c in mc2)
                    else:
                        pyautogui.press("esc")
                        tpl = {"detected": True, "close_button": None, "esc_sent": True}
                        time.sleep(1.2)
            except Exception as e:
                tpl = {"error": repr(e)}
            row["template_dialog"] = tpl
        else:
            time.sleep(2.0)
            row["template_dialog"] = close_template(proc.pid, h)
        row["foreground_ok"] = M703.ensure_fg(h)
        if not row["foreground_ok"]:
            row["error"] = "window_not_foreground"
            return row
        time.sleep(2.0)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.3)
        base_shot = pyautogui.screenshot().convert("RGB")
        safe = target.replace(" ", "_")
        bp = SCRATCH / f"m734_{app}_{safe}_r{ti+1}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        base_f = np.asarray(base_shot, dtype=np.float32)
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        cands, _, _ = M247.capture_uia(M.wrap(h))
        gt = M.find_cand(cands, [target], GT_ROLES)
        row["uia_gt_rect"] = None if gt is None else gt.get("rect")
        row["uia_gt_role"] = None if gt is None else gt.get("control_type")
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
        row["opened_feedback"] = bool(len(wins) > 0 or row["pd_after"] > 0.01)
        pyautogui.press("esc")
        time.sleep(0.5)
        wins_esc = M724.new_windows(proc.pid, h)
        row["wins_after_esc"] = len(wins_esc)
        closed = 0
        for w in wins_esc:
            try:
                win32gui.PostMessage(w["hwnd"], win32con.WM_CLOSE, 0, 0)
                closed += 1
            except Exception:
                pass
        row["closed_windows"] = closed
        time.sleep(0.8)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.5)
        wins2 = M724.new_windows(proc.pid, h)
        restore_shot = pyautogui.screenshot().convert("RGB")
        rp = SCRATCH / f"m734_{app}_{safe}_r{ti+1}_restore.png"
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
            M.kill_tree(proc.pid, marker=str(prof))
        shutil.rmtree(prof, ignore_errors=True)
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
    for app, targets in APP_TARGETS:
        for tg in targets:
            assert tg in vmap, (app, tg)
    model = M687.GuiGroundV5(len(vocab)).to(dev)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    results = {}
    for app, targets in APP_TARGETS:
        for target in targets:
            key = f"{app}:{target}"
            rows = []
            for ti in range(3):
                t0 = time.time()
                if app == "vlc":
                    row = run_vlc(model, vmap, target, ti, dev)
                else:
                    row = run_lo(app, app, model, vmap, target, ti, dev)
                row["trial_seconds"] = round(time.time() - t0, 2)
                rows.append(row)
                print(f"[{key} r{ti+1}/3] success={row['success']} op={row['operational_complete']} "
                      f"err={row['error']} pred={row.get('pred_xy')} gt={row.get('uia_gt_rect')} "
                      f"in_gt={row.get('pred_in_gt_rect')} pd_after={row.get('pd_after')} "
                      f"pd_r={row.get('pd_restore')} restored={row.get('restored')} "
                      f"sec={row['trial_seconds']}", flush=True)
            results[key] = rows
    summary = {}
    for key, rows in results.items():
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        op = sum(1 for r in rows if r.get("operational_complete"))
        rst = sum(1 for r in rows if r.get("restored"))
        summary[key] = {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                        "operational_complete": op, "restored": rst,
                        "pred_in_gt": [r.get("pred_in_gt_rect") for r in rows],
                        "pd_restore": [r.get("pd_restore") for r in rows],
                        "infer_seconds": [r.get("infer_seconds") for r in rows],
                        "errors": [r.get("error") for r in rows]}
    ok_targets = sum(1 for k in summary if summary[k]["success"] >= 2)
    total_ok = sum(summary[k]["success"] for k in summary)
    total_op = sum(summary[k]["operational_complete"] for k in summary)
    total_rs = sum(summary[k]["restored"] for k in summary)
    total_n = sum(summary[k]["n"] for k in summary)
    res = {"status": "ok",
           "meta": {"note": "M734 cross-app unified live screenshot-only closed-loop suite v3 (0 train/0 collect): "
                            "18 targets x3 trials = 54 trials across 5 apps: VLC (6: 媒体/视图/工具/播放/播放列表/字幕), "
                            "LibreOffice Writer (3: 查找与替换/打印/拼写), Calc (5: 查找与替换/打印/拼写/直接导出为 PDF/"
                            "打印预览), Impress (2: 直接导出为 PDF/打印; template modal closed via main-window UIA 关闭; "
                            "拼写 boundary dropped), Draw (2: 直接导出为 PDF/打印; unseen app; 图像 boundary dropped); "
                            "frozen M687 197k full-screen sliding raw_max stride 128x96 (no UIA at decision); generic "
                            "new-window/float32 pixel feedback + Esc/WM_CLOSE own windows; GT roles {MenuItem,Button} "
                            "offline; own processes/temp profiles cleaned; screenshots saved",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 981,
                    "n_targets": len(summary), "n_trials": total_n,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": results, "summary": summary,
           "targets_with_at_least_2_of_3_success": ok_targets,
           "total_trials_success": total_ok, "total_operational_complete": total_op,
           "total_restored": total_rs, "total_trials": total_n,
           "verdict": "734-ok" if ok_targets >= 16 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_targets={ok_targets}/{len(summary)} strict={total_ok}/{total_n} "
          f"operational={total_op}/{total_n} restored={total_rs}/{total_n} elapsed={res['meta']['seconds']}s",
          flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
