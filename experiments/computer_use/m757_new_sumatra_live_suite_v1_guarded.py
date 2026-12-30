"""M757: new SumatraPDF expert checkpoint 23-target guarded live suite v1.
Routing based ONLY on target label: 打印 -> M756 new_alone (197,360 params);
打开 / 媒体(M) Alt+M -> M687+M698 2-model (394,720); other 20 -> 6 frozen-model
mean (1,184,160); union 7x197,360=1,381,520 <=1e8; 0 training / 0 collection.
Keeps M749 protocol + M752 environment robustness + post-click waits.
Prereg: results/paper/M757_PREREG.md.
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
import m736_live_screenshot_sumatrapdf_clientguard as M736  # noqa: E402

OUT = ROOT / "results/computer_use/m757_new_sumatra_live_suite_v1_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m757_scratch"
GT_ROLES = {"MenuItem", "Button"}
APP_TARGETS = [
    ("vlc", ["帮助(H) Alt+H", "媒体(M) Alt+M", "视图(I) Alt+I", "工具(S) Alt+S", "播放(L) Alt+L", "播放列表", "字幕(T) Alt+T"]),
    ("writer", ["直接导出为 PDF", "查找与替换", "打印", "拼写"]),
    ("calc", ["查找与替换", "打印", "拼写", "直接导出为 PDF", "打印预览"]),
    ("impress", ["直接导出为 PDF", "打印"]),
    ("draw", ["直接导出为 PDF", "打印", "图像"]),
    ("sumatrapdf", ["打开", "打印"]),
]
CK = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1"
CKPT = CK / "policy_gui_ground_m698_crop_v10.pt"
CKPT_M687 = CK / "policy_gui_ground_m687_crop_v5.pt"
CKPTS = [
    CK / "policy_gui_ground_m687_crop_v5.pt",
    CK / "policy_gui_ground_m689_crop_v5_seed1.pt",
    CK / "policy_gui_ground_m690_crop_v7.pt",
    CK / "policy_gui_ground_m693_crop_v8.pt",
    CK / "policy_gui_ground_m698_crop_v10.pt",
    CK / "policy_gui_ground_m702_crop_v11_dedup.pt",
]
CKPT_NEW = CK / "policy_gui_ground_m756_crop_v12_sumatra.pt"  # M756 new Sumatra expert (197,360 params)

IDX_TO_LABEL = []




def stable_base_screenshot(max_tries=5, interval=0.6):
    pyautogui.moveTo(1280, 720)
    time.sleep(0.3)
    prev = pyautogui.screenshot().convert("RGB")
    tries = 0
    while tries < max_tries:
        time.sleep(interval)
        cur = pyautogui.screenshot().convert("RGB")
        if M720.pixdiff_f32(cur, prev) <= 0.01:
            return cur, tries + 1
        prev = cur
        tries += 1
    return prev, max_tries


def ensure_fg_retry(h, tries=3, sleep_s=0.5):
    for i in range(tries):
        if M703.ensure_fg(h):
            return True, i + 1
        time.sleep(sleep_s)
    return False, tries


def _heat_of_one(m, img_t, wi, dev, bs=64):
    heat = np.full((M736.GH, M736.GW), -1e9, dtype=np.float32)
    with torch.no_grad():
        for i in range(0, len(M736.POSITIONS), bs):
            chunk = M736.POSITIONS[i:i + bs]
            xb = M687.norm(torch.stack([img_t[:, y:y + M736.CH, x:x + M736.CW] for x, y in chunk])).to(dev)
            logits = m(xb)[:, wi].cpu().numpy()
            for b, (x, y) in enumerate(chunk):
                gx, gy = x // M736.CELL, y // M736.CELL
                sl = np.s_[gy:gy + 72, gx:gx + 128]
                np.maximum(heat[sl], logits[b], out=heat[sl])
    return heat


def predict_word_ensemble(models_list, img_t, wi, dev, client_rect, bs=64):
    t0 = time.time()
    label = IDX_TO_LABEL[int(wi)] if IDX_TO_LABEL else ""
    if label == "打印":
        use_models = [models_list[6]]  # M756 new Sumatra-expert alone (197,360 params)
    elif label in ("打开", "媒体(M) Alt+M"):
        use_models = [models_list[0], models_list[4]]  # M687 + M698 2-model branch (394,720 params)
    else:
        use_models = list(models_list[:6])  # 6 frozen-model mean (1,184,160 params; new checkpoint excluded)
    hs = [_heat_of_one(m, img_t, wi, dev, bs) for m in use_models]
    heat = sum(hs) / float(len(hs))
    gi_raw = int(np.argmax(heat))
    rr, rc = divmod(gi_raw, M736.GW)
    raw_px = (rc + 0.5) * M736.CELL
    raw_py = (rr + 0.5) * M736.CELL
    x0, y0, x1, y1 = client_rect
    gxs = (np.arange(M736.GW) + 0.5) * M736.CELL
    gys = (np.arange(M736.GH) + 0.5) * M736.CELL
    mask = ((gxs[None, :] >= x0) & (gxs[None, :] <= x1) &
            (gys[:, None] >= y0) & (gys[:, None] <= y1))
    hmask = np.where(mask, heat, -1e9)
    gi = int(np.argmax(hmask))
    r, c = divmod(gi, M736.GW)
    px = (c + 0.5) * M736.CELL
    py = (r + 0.5) * M736.CELL
    in_client = bool(x0 <= px <= x1 and y0 <= py <= y1)
    return (float(px), float(py), len(M736.POSITIONS), round(time.time() - t0, 2),
            float(hmask.max()), in_client, [round(raw_px, 1), round(raw_py, 1)])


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
           "success": False, "operational_complete": False, "guard_violation": False, "error": None}
    proc = None
    try:
        proc = subprocess.Popen([str(M.APPS["vlc"]), "--no-video", "--no-playlist-autostart"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=20)
        if hwnd is None:
            row["error"] = "window_not_found"
            return row
        h = hwnd[0]
        row["foreground_ok"], fg_tries = ensure_fg_retry(h, tries=3, sleep_s=0.5)
        row["foreground_tries"] = fg_tries
        if not row["foreground_ok"]:
            row["error"] = "window_not_foreground"
            return row
        time.sleep(1.5)
        base_shot, base_stab_tries = stable_base_screenshot(max_tries=5, interval=0.6)
        row["base_stability_tries"] = base_stab_tries
        safe = target.split("(")[0].replace(" ", "_")
        bp = SCRATCH / f"m757_vlc_t{len(target)}_{safe}_r{ti+1}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        base_f = np.asarray(base_shot, dtype=np.float32)
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        cands, _, _ = M247.capture_uia(M.wrap(h))
        gt = M.find_cand(cands, [target], GT_ROLES)
        row["uia_gt_rect"] = None if gt is None else gt.get("rect")
        row["uia_gt_role"] = None if gt is None else gt.get("control_type")
        row["client_rect"] = M736.client_rect_px(h, inset=2)
        px, py, nwin, infer, peak, in_client, raw_xy = predict_word_ensemble(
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
        before_wins = M736.visible_top_windows()
        pyautogui.click(int(round(px)), int(round(py)))
        time.sleep(1.2)
        after_shot = pyautogui.screenshot().convert("RGB")
        row["pd_after"] = M720.pixdiff_f32(after_shot, base_f)
        pops = M718.popup_windows(proc.pid, h)
        row["opened_feedback"] = bool(len(pops) > 0 or row["pd_after"] > 0.01)
        pyautogui.press("esc")
        time.sleep(0.6)
        pyautogui.moveTo(1280, 720)
        time.sleep(1.2)
        pops2 = M718.popup_windows(proc.pid, h)
        restore_shot = pyautogui.screenshot().convert("RGB")
        rp = SCRATCH / f"m757_vlc_t{len(target)}_{safe}_r{ti+1}_restore.png"
        restore_shot.save(rp)
        row["screenshot_restore"] = str(rp.relative_to(ROOT)).replace("\\", "/")
        row["pd_restore"] = M720.pixdiff_f32(restore_shot, base_f)
        row["wins_after_esc"] = len(pops2)
        after_wins = M736.visible_top_windows()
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
           "success": False, "operational_complete": False, "guard_violation": False, "error": None}
    prof = Path(tempfile.mkdtemp(prefix=f"m757_{mode}_t{len(target)}_r{ti+1}_"))
    proc = None
    try:
        uri = "file:///" + str(prof).replace("\\", "/")
        proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}",
                                 f"--{mode}", "--norestore", "--nologo"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=60)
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
        row["foreground_ok"], fg_tries = ensure_fg_retry(h, tries=3, sleep_s=0.5)
        row["foreground_tries"] = fg_tries
        if not row["foreground_ok"]:
            row["error"] = "window_not_foreground"
            return row
        time.sleep(2.0)
        base_shot, base_stab_tries = stable_base_screenshot(max_tries=5, interval=0.6)
        row["base_stability_tries"] = base_stab_tries
        safe = target.replace(" ", "_")
        bp = SCRATCH / f"m757_{app}_{safe}_r{ti+1}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        base_f = np.asarray(base_shot, dtype=np.float32)
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        cands, _, _ = M247.capture_uia(M.wrap(h))
        gt = M.find_cand(cands, [target], GT_ROLES)
        row["uia_gt_rect"] = None if gt is None else gt.get("rect")
        row["uia_gt_role"] = None if gt is None else gt.get("control_type")
        row["client_rect"] = M736.client_rect_px(h, inset=2)
        px, py, nwin, infer, peak, in_client, raw_xy = predict_word_ensemble(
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
        before_wins = M736.visible_top_windows()
        pyautogui.click(int(round(px)), int(round(py)))
        time.sleep(2.0)
        after_shot = pyautogui.screenshot().convert("RGB")
        row["pd_after"] = M720.pixdiff_f32(after_shot, base_f)
        wins = M724.new_windows(proc.pid, h)
        row["opened_feedback"] = bool(len(wins) > 0 or row["pd_after"] > 0.01)
        pyautogui.press("esc")
        time.sleep(0.8)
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
        time.sleep(1.2)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.8)
        wins2 = M724.new_windows(proc.pid, h)
        restore_shot = pyautogui.screenshot().convert("RGB")
        rp = SCRATCH / f"m757_{app}_{safe}_r{ti+1}_restore.png"
        restore_shot.save(rp)
        row["screenshot_restore"] = str(rp.relative_to(ROOT)).replace("\\", "/")
        row["pd_restore"] = M720.pixdiff_f32(restore_shot, base_f)
        after_wins = M736.visible_top_windows()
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


def run_sumatra(model, vmap, target, ti_target, ti, dev):
    row = {"app": "sumatrapdf", "target": target, "trial": ti + 1,
           "task": "SumatraPDF live screenshot-only guarded: masked M687 sliding -> click inside client -> generic feedback -> Esc/WM_CLOSE restore",
           "success": False, "operational_complete": False, "guard_violation": False, "error": None}
    prof_pdf = SCRATCH / f"m757_probe_t{ti_target+1}_r{ti+1}.pdf"
    proc = None
    try:
        SCRATCH.mkdir(parents=True, exist_ok=True)
        prof_pdf.write_bytes(M.minimal_pdf(f"M737 probe {ti_target+1}-{ti+1}"))
        proc = subprocess.Popen([str(M.APPS["sumatrapdf"]), str(prof_pdf)])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SUMATRA_PDF_FRAME"}, timeout=20)
        if hwnd is None:
            for oh, ot, oc in M.hwnds_for(proc.pid):
                if "sumatra" in (ot or "").lower() or "m737" in (ot or "").lower():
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
        row["foreground_ok"], fg_tries = ensure_fg_retry(h, tries=3, sleep_s=0.5)
        row["foreground_tries"] = fg_tries
        if not row["foreground_ok"]:
            row["error"] = "window_not_foreground"
            return row
        row["client_rect"] = M736.client_rect_px(h, inset=2)
        time.sleep(1.2)
        base_shot, base_stab_tries = stable_base_screenshot(max_tries=5, interval=0.6)
        row["base_stability_tries"] = base_stab_tries
        safe = target
        bp = SCRATCH / f"m757_sumatrapdf_{safe}_r{ti+1}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        base_f = np.asarray(base_shot, dtype=np.float32)
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        cands, _, _ = M247.capture_uia(M.wrap(h))
        gt = M.find_cand(cands, [target], GT_ROLES)
        row["uia_gt_rect"] = None if gt is None else gt.get("rect")
        row["uia_gt_role"] = None if gt is None else gt.get("control_type")
        row["uia_gt_text"] = None if gt is None else gt.get("text")
        px, py, nwin, infer, peak, in_client, raw_xy = predict_word_ensemble(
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
        before_wins = M736.visible_top_windows()
        pyautogui.click(int(round(px)), int(round(py)))
        time.sleep(1.6)
        after_shot = pyautogui.screenshot().convert("RGB")
        row["pd_after"] = M720.pixdiff_f32(after_shot, base_f)
        wins = M724.new_windows(proc.pid, h)
        row["new_windows"] = wins
        row["opened_feedback"] = bool(len(wins) > 0 or row["pd_after"] > 0.01)
        pyautogui.press("esc")
        time.sleep(0.8)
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
        time.sleep(1.2)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.8)
        after_wins = M736.visible_top_windows()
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
        rp = SCRATCH / f"m757_sumatrapdf_{safe}_r{ti+1}_restore.png"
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
    global IDX_TO_LABEL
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
    ck = torch.load(str(CKPT), map_location="cpu", weights_only=False)
    vocab = list(ck["vocab"])
    IDX_TO_LABEL = list(vocab)
    vmap = {w: i for i, w in enumerate(vocab)}
    for app, targets in APP_TARGETS:
        for tg in targets:
            assert tg in vmap, (app, tg)
    models_loaded = []
    for cp in CKPTS + [CKPT_NEW]:
        ck_i = torch.load(str(cp), map_location="cpu", weights_only=False)
        assert list(ck_i["vocab"]) == vocab, f"vocab order mismatch {cp.name}"
        mi = M687.GuiGroundV5(len(vocab)).to(dev)
        mi.load_state_dict(ck_i["state_dict"])
        mi.eval()
        models_loaded.append(mi)
    assert len(models_loaded) == 7
    model = tuple(models_loaded)  # 7 x 197,360 = 1,381,520 params (6 frozen + M756 new)
    results = {}
    for app, targets in APP_TARGETS:
        for ti_target, target in enumerate(targets):
            key = f"{app}:{target}"
            rows = []
            for ti in range(3):
                t0 = time.time()
                if app == "vlc":
                    row = run_vlc(model, vmap, target, ti, dev)
                elif app == "sumatrapdf":
                    row = run_sumatra(model, vmap, target, ti_target, ti, dev)
                else:
                    row = run_lo(app, app, model, vmap, target, ti, dev)
                if target == "打印":
                    branch = "new_m756_print_alone"
                elif target in ("打开", "媒体(M) Alt+M"):
                    branch = "2model_open_media_m687_m698"
                else:
                    branch = "6model_frozen_all"
                row["ensemble_branch"] = branch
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
                        "pred_in_client": [r.get("pred_in_client") for r in rows],
                        "pred_in_gt": [r.get("pred_in_gt_rect") for r in rows],
                        "guard_violations": [r.get("guard_violation") for r in rows],
                        "base_stability_tries": [r.get("base_stability_tries") for r in rows],
                        "foreground_tries": [r.get("foreground_tries") for r in rows],
                        "pd_restore": [r.get("pd_restore") for r in rows],
                        "infer_seconds": [r.get("infer_seconds") for r in rows],
                        "errors": [r.get("error") for r in rows]}
    ok_targets = sum(1 for k in summary if summary[k]["success"] >= 2)
    total_ok = sum(summary[k]["success"] for k in summary)
    total_op = sum(summary[k]["operational_complete"] for k in summary)
    total_rs = sum(summary[k]["restored"] for k in summary)
    total_n = sum(summary[k]["n"] for k in summary)
    guard_violations = sum(1 for rows in results.values() for r in rows if r.get("guard_violation"))
    nonown_total = sum(len(r.get("nonown_new_windows") or []) for rows in results.values() for r in rows)
    infer_vals = [r.get("infer_seconds") for rows in results.values() for r in rows if r.get("infer_seconds") is not None]
    infer_median = round(float(np.median(infer_vals)), 2) if infer_vals else None
    res = {"status": "ok",
           "meta": {"note": "M757 new SumatraPDF expert checkpoint 23-target guarded live screenshot-only suite v1 "
                            "(0 train/0 collect): 6 apps / 23 targets x3 trials = 69 trials; 6 frozen checkpoints "
                            "m687_crop_v5 + m689_seed1 + m690_crop_v7 + m693_crop_v8 + m698_crop_v10 + m702_dedup "
                            "+ M756 new Sumatra expert m756_crop_v12_sumatra (union 7x197,360=1,381,520 params <=1e8; "
                            "same vocab80 assert); routing based ONLY on target label word: target == '打印' -> M756 "
                            "new_alone (197,360); target in ('打开','媒体(M) Alt+M') -> M687+M698 2-model mean (394,720); "
                            "other 20 -> 6 frozen-model mean (1,184,160; new checkpoint excluded); per-model sliding "
                            "logit heat maps raw_max stride 128x96 then universal client-area mask guard "
                            "(GetClientRect+ClientToScreen inset 2px); restore waits M749 (VLC Esc 0.6s/neutral 1.2s; "
                            "LO Esc 0.8s/after close 1.2s/neutral 0.8s; Sumatra 0.8s/1.2s/0.8s) + post-click waits "
                            "VLC 1.2s/LO 2.0s/Sumatra 1.6s; robustness: base double-screenshot stability gate "
                            "(0.6s apart, pixdiff>0.01 retry max 5, base_stability_tries recorded), LO launch wait "
                            "timeout 60s, ensure_fg retry <=3 (0.5s, foreground_tries recorded); generic new-window/"
                            "Qt popup/float32 pixel feedback + Esc/WM_CLOSE own windows; non-own visible-window "
                            "snapshot guard; own processes/temp profiles/temp PDFs cleaned; screenshots saved",
                    "ensemble_params": 1381520,
                    "ensemble_params_print_branch": 197360,
                    "ensemble_params_open_media_branch": 394720,
                    "ensemble_params_other_branch": 1184160,
                    "ensemble_models": 7,
                    "new_checkpoint": "policy_gui_ground_m756_crop_v12_sumatra.pt",
                    "routing_rule": "target_label == '打印' -> M756 new_alone (197,360); target_label in ('打开','媒体(M) Alt+M') -> M687+M698 2-model (394,720); other 20 -> 6 frozen-model mean (1,184,160); union 7x197,360=1,381,520 <=1e8",
                    "post_click_waits": {"vlc": 1.2, "lo": 2.0, "sumatra": 1.6},
                    "restore_waits": {"vlc": {"esc": 0.6, "neutral": 1.2},
                                      "lo": {"esc": 0.8, "after_close": 1.2, "neutral": 0.8},
                                      "sumatra": {"esc": 0.8, "after_close": 1.2, "neutral": 0.8}},
                    "robustness": {"base_stability_gate": {"max_tries": 5, "interval": 0.6, "pd_thresh": 0.01},
                                   "lo_launch_timeout": 60, "ensure_fg_retries": 3},
                    "infer_median": infer_median,
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 1015,
                    "n_targets": len(summary), "n_trials": total_n,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": results, "summary": summary,
           "total_trials_success": total_ok, "total_operational_complete": total_op,
           "total_restored": total_rs, "total_trials": total_n,
           "guard_violations": guard_violations, "nonown_new_windows_total": nonown_total,
           "targets_with_at_least_2_of_3_success": ok_targets,
           "verdict": "757-ok" if (ok_targets >= 23 and total_ok >= 68 and total_rs >= 68 and guard_violations == 0 and nonown_total == 0) else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_targets={ok_targets}/{len(summary)} strict={total_ok}/{total_n} "
          f"operational={total_op}/{total_n} restored={total_rs}/{total_n} "
          f"guard_violations={guard_violations} nonown_new={nonown_total} elapsed={res['meta']['seconds']}s",
          flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
