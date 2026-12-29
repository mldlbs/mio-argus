"""M744: same-protocol live local Qwen3-VL-8B-Instruct 4-bit NF4 zero-shot
baseline at 1600x900 input (fair-resolution control): 6 apps / 21 targets x3
trials = 63 live trials with M739/M740 live flows + client-area refusal guard
+ generic feedback/restore. 0 training/0 collection.
Prereg: results/paper/M744_PREREG.md.
"""
import json
import os
import re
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
from PIL import Image  # noqa: E402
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

OUT = ROOT / "results/computer_use/m744_qwen3vl8b_live_1600x900.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m744_scratch"
GT_ROLES = {"MenuItem", "Button"}
APP_TARGETS = [
    ("vlc", ["媒体(M) Alt+M", "视图(I) Alt+I", "工具(S) Alt+S", "播放(L) Alt+L", "播放列表", "字幕(T) Alt+T"]),
    ("writer", ["查找与替换", "打印", "拼写"]),
    ("calc", ["查找与替换", "打印", "拼写", "直接导出为 PDF", "打印预览"]),
    ("impress", ["直接导出为 PDF", "打印"]),
    ("draw", ["直接导出为 PDF", "打印", "图像"]),
    ("sumatrapdf", ["打开", "打印"]),
]
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m698_crop_v10.pt"
QWEN_PROC = None
QWEN_MODEL = None
QWEN_LAST = {}
IDX_TO_LABEL = []
ROLE_BY_LABEL = {}
QWEN_W, QWEN_H = 1600, 900
QWEN_SX, QWEN_SY = 2560.0 / 1600.0, 1440.0 / 900.0


def setup_qwen():
    global QWEN_PROC, QWEN_MODEL
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration
    snap = str(list((Path(os.environ["USERPROFILE"]) / ".cache/huggingface/hub/"
                     "models--Qwen--Qwen3-VL-8B-Instruct/snapshots").iterdir())[0])
    t0 = time.time()
    proc = AutoProcessor.from_pretrained(snap, local_files_only=True)
    qbc = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_compute_dtype=torch.float16)
    model = Qwen3VLForConditionalGeneration.from_pretrained(
        snap, local_files_only=True, quantization_config=qbc, device_map="cuda").eval()
    QWEN_PROC = proc
    QWEN_MODEL = model
    print(f"[qwen] loaded in {round(time.time() - t0, 1)}s snap={snap}", flush=True)


def qwen_predict(model_unused, img_t, wi, dev, client_rect):
    global QWEN_LAST
    t0 = time.time()
    label = IDX_TO_LABEL[int(wi)]
    role = ROLE_BY_LABEL.get(label, "button")
    arr = img_t.permute(1, 2, 0).cpu().numpy()
    im = Image.fromarray(arr).convert("RGB").resize((QWEN_W, QWEN_H), Image.BILINEAR)
    prompt = (f"Click the '{label}' {role}. The screenshot is {QWEN_W}x{QWEN_H} pixels. "
              "Reply with only the pixel coordinates x,y.")
    messages = [{"role": "user", "content": [{"type": "image", "image": im},
                                             {"type": "text", "text": prompt}]}]
    text = QWEN_PROC.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = QWEN_PROC(text=[text], images=[im], return_tensors="pt").to("cuda")
    with torch.no_grad():
        out = QWEN_MODEL.generate(**inputs, max_new_tokens=12, do_sample=False)
    gen = QWEN_PROC.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    nums = re.findall(r"-?\d+", gen)
    xy = None
    if len(nums) >= 2:
        try:
            xy = [int(nums[0]), int(nums[1])]
        except Exception:
            xy = None
    infer = round(time.time() - t0, 2)
    if xy is None:
        QWEN_LAST = {"label": label, "role": role, "raw": gen.strip()[:100], "xy": None,
                     "xy_orig": None, "parse_fail": True, "infer_seconds": infer}
        return -1.0, -1.0, 1, infer, 0.0, False, [-1.0, -1.0]
    xy_orig = [round(xy[0] * QWEN_SX, 1), round(xy[1] * QWEN_SY, 1)]
    px, py = float(xy_orig[0]), float(xy_orig[1])
    x0, y0, x1, y1 = client_rect
    in_client = bool(x0 <= px <= x1 and y0 <= py <= y1)
    QWEN_LAST = {"label": label, "role": role, "raw": gen.strip()[:100], "xy": xy,
                 "xy_orig": xy_orig, "parse_fail": False, "infer_seconds": infer,
                 "in_client": in_client}
    return px, py, 1, infer, 0.0, in_client, [round(px, 1), round(py, 1)]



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
        row["foreground_ok"] = M703.ensure_fg(h)
        if not row["foreground_ok"]:
            row["error"] = "window_not_foreground"
            return row
        time.sleep(1.5)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.3)
        base_shot = pyautogui.screenshot().convert("RGB")
        safe = target.split("(")[0].replace(" ", "_")
        bp = SCRATCH / f"m744_vlc_t{len(target)}_{safe}_r{ti+1}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        base_f = np.asarray(base_shot, dtype=np.float32)
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        cands, _, _ = M247.capture_uia(M.wrap(h))
        gt = M.find_cand(cands, [target], GT_ROLES)
        row["uia_gt_rect"] = None if gt is None else gt.get("rect")
        row["uia_gt_role"] = None if gt is None else gt.get("control_type")
        row["client_rect"] = M736.client_rect_px(h, inset=2)
        px, py, nwin, infer, peak, in_client, raw_xy = qwen_predict(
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
            row["out_of_client_refused"] = True
            return row
        own_pids = set(M.tree_pids(proc.pid))
        before_wins = M736.visible_top_windows()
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
        rp = SCRATCH / f"m744_vlc_t{len(target)}_{safe}_r{ti+1}_restore.png"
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
    prof = Path(tempfile.mkdtemp(prefix=f"m744_{mode}_t{len(target)}_r{ti+1}_"))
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
        bp = SCRATCH / f"m744_{app}_{safe}_r{ti+1}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        base_f = np.asarray(base_shot, dtype=np.float32)
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        cands, _, _ = M247.capture_uia(M.wrap(h))
        gt = M.find_cand(cands, [target], GT_ROLES)
        row["uia_gt_rect"] = None if gt is None else gt.get("rect")
        row["uia_gt_role"] = None if gt is None else gt.get("control_type")
        row["client_rect"] = M736.client_rect_px(h, inset=2)
        px, py, nwin, infer, peak, in_client, raw_xy = qwen_predict(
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
            row["out_of_client_refused"] = True
            return row
        own_pids = set(M.tree_pids(proc.pid))
        before_wins = M736.visible_top_windows()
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
        rp = SCRATCH / f"m744_{app}_{safe}_r{ti+1}_restore.png"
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
    prof_pdf = SCRATCH / f"m744_probe_t{ti_target+1}_r{ti+1}.pdf"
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
        row["foreground_ok"] = M703.ensure_fg(h)
        if not row["foreground_ok"]:
            row["error"] = "window_not_foreground"
            return row
        row["client_rect"] = M736.client_rect_px(h, inset=2)
        time.sleep(1.2)
        pyautogui.moveTo(1280, 720)
        time.sleep(0.3)
        base_shot = pyautogui.screenshot().convert("RGB")
        safe = target
        bp = SCRATCH / f"m744_sumatrapdf_{safe}_r{ti+1}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        base_f = np.asarray(base_shot, dtype=np.float32)
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        cands, _, _ = M247.capture_uia(M.wrap(h))
        gt = M.find_cand(cands, [target], GT_ROLES)
        row["uia_gt_rect"] = None if gt is None else gt.get("rect")
        row["uia_gt_role"] = None if gt is None else gt.get("control_type")
        row["uia_gt_text"] = None if gt is None else gt.get("text")
        px, py, nwin, infer, peak, in_client, raw_xy = qwen_predict(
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
            row["out_of_client_refused"] = True
            return row
        own_pids = set(M.tree_pids(proc.pid))
        before_wins = M736.visible_top_windows()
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
        rp = SCRATCH / f"m744_sumatrapdf_{safe}_r{ti+1}_restore.png"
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
    global IDX_TO_LABEL, ROLE_BY_LABEL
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
    try:
        setup_qwen()
    except Exception as e:
        res = {"status": "qwen_unavailable", "error": repr(e), "verdict": "partial"}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[qwen] unavailable; abort", e, flush=True)
        return
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ck = torch.load(str(CKPT), map_location="cpu", weights_only=False)
    vocab = list(ck["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    for app, targets in APP_TARGETS:
        for tg in targets:
            assert tg in vmap, (app, tg)
    IDX_TO_LABEL = list(vocab)
    m740 = json.loads((ROOT / "results/computer_use/m740_ensemble_full_suite_v6_guarded.json").read_text(encoding="utf-8"))
    for key, rows in m740["results"].items():
        label = key.split(":", 1)[1]
        ROLE_BY_LABEL[label] = (rows[0].get("uia_gt_role") or "button").lower()
    model = M687.GuiGroundV5(len(vocab)).to(dev)
    model.load_state_dict(ck["state_dict"])
    model.eval()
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
                row["qwen_info"] = dict(QWEN_LAST)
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
                        "out_of_client_refused": [bool(r.get("out_of_client_refused")) for r in rows],
                        "parse_fail": [bool((r.get("qwen_info") or {}).get("parse_fail")) for r in rows],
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
    refusals = sum(1 for rows in results.values() for r in rows if r.get("out_of_client_refused"))
    parse_fail_total = sum(1 for rows in results.values() for r in rows if (r.get("qwen_info") or {}).get("parse_fail"))
    res = {"status": "ok",
           "meta": {"note": "M744 same-protocol live local Qwen3-VL-8B-Instruct 4-bit NF4 zero-shot baseline at 1600x900 fair input "
                            "(0 train/0 collect; blocking-instrument): 6 apps / 21 targets x3 trials = 63 live trials using M740 "
                            "guarded live flows (VLC run_vlc, Writer/Calc/Impress/Draw run_lo, SumatraPDF run_sumatra; "
                            "temp profiles/PDFs, Impress main-UIA template close, generic new-window/Qt popup/float32 "
                            "feedback, Esc/WM_CLOSE own windows, pd_restore<0.05, non-own window snapshot guard); Qwen "
                            "loaded once 4-bit NF4 offline device_map cuda; per trial live 2560x1440 screenshot -> "
                            "1600x900 prompt target/role -> greedy max_new_tokens=12 -> xy*1.6; client-area guard "
                            "refuses out_of_client_no_click (not guard_violation); clicks only inside client; GT "
                            "roles {Button,MenuItem} offline; own processes/temp cleaned; screenshots saved",
                    "model": "Qwen3-VL-8B-Instruct 4-bit NF4 local cache (8B, not 10^10)",
                    "input_resize": [1600, 900], "coord_scale_to_screen": [1.6, 1.6],
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 996,
                    "out_of_client_refusals": refusals, "parse_fail_total": parse_fail_total,
                    "n_targets": len(summary), "n_trials": total_n,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": results, "summary": summary,
           "total_trials_success": total_ok, "total_operational_complete": total_op,
           "total_restored": total_rs, "total_trials": total_n,
           "guard_violations": guard_violations, "nonown_new_windows_total": nonown_total,
           "out_of_client_refusals": refusals, "parse_fail_total": parse_fail_total,
           "targets_with_at_least_2_of_3_success": ok_targets,
           "verdict": "744-ok" if (total_n == 63 and guard_violations == 0 and nonown_total == 0) else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_targets={ok_targets}/{len(summary)} strict={total_ok}/{total_n} "
          f"operational={total_op}/{total_n} restored={total_rs}/{total_n} refusals={refusals} "
          f"parse_fail={parse_fail_total} guard_violations={guard_violations} nonown_new={nonown_total} "
          f"elapsed={res['meta']['seconds']}s",
          flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
