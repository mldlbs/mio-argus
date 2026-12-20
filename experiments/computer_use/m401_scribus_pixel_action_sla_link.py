"""M401: Scribus pixel action -> SLA XML external verification link probe (blocking-instrument; 0 train/0 collect).

Prereg: results/paper/M401_PREREG.md
Copies template SLA to scratch, launches Scribus (QGIS minimized by title), dismisses warning dialog via UIA
button bounding rect click, brings main window to foreground with focus_window_no_restore, takes a probe
screenshot (saved only under scribus_scratch, not dataset), detects the white page bbox, maps page0 object
center to screen, clicks it, presses Right x5, Ctrl+S, and parses SLA PAGEOBJECT XPOS before/after.
Kills only own pid/children; restores QGIS and verifies canonical via bridge.
"""
import ctypes
import hashlib
import json
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import parse_sla, enum_windows, uia_nodes, sha  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m401_scribus_pixel_action_sla_link.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/scribus_scratch"
TEMPLATE = Path(r"C:\Program Files\Scribus 1.6.6\share\templates\Lulu_and_Createspace_6x9_paper_book\Lulu_and_Createspace_6x9_paper_book.sla")
WORK = SCRATCH / "m401_probe.sla"
SHOT = SCRATCH / "m401_probe.png"
EXE = Path(r"C:\Program Files\Scribus 1.6.6\Scribus.exe")


def sla_objects(path):
    out = []
    try:
        root = ET.parse(path).getroot()
        for el in root.iter():
            if el.tag.split("}")[-1] == "PAGEOBJECT":
                out.append({k: el.attrib.get(k) for k in ("OwnPage", "PTYPE", "XPOS", "YPOS", "WIDTH", "HEIGHT", "LOCK")})
    except Exception:
        pass
    return out


def focus_window_no_restore(hwnd, max_attempts=4):
    info = {"fg_before": int(win32gui.GetForegroundWindow()), "attempts": 0}
    try:
        win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0,
                              win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW)
    except Exception:
        pass
    r = safe_rect(hwnd) or [0, 0, 1200, 800]
    wx, wy, ww, wh = r
    for attempt in range(1, max_attempts + 1):
        info["attempts"] = attempt
        if win32gui.GetForegroundWindow() == hwnd:
            break
        try:
            win32gui.SetForegroundWindow(hwnd)
        except Exception:
            pass
        try:
            ctypes.windll.user32.SwitchToThisWindow(hwnd, True)
        except Exception:
            pass
        time.sleep(0.25)
        if win32gui.GetForegroundWindow() == hwnd:
            break
        try:
            pyautogui.click(wx + ww // 2, max(6, min(wy + 14, 20)))
        except Exception:
            pass
        time.sleep(0.3)
    fg = int(win32gui.GetForegroundWindow())
    info["fg_after"] = fg
    info["fg_ok"] = bool(fg == hwnd)
    return info


def detect_white_page(shot_rgb):
    """Find largest white-ish connected component (the Scribus page) in window screenshot."""
    a = np.asarray(shot_rgb)
    mx = a.max(axis=2).astype(np.int16)
    mn = a.min(axis=2).astype(np.int16)
    mask = ((mn >= 245) & ((mx - mn) <= 10)).astype(np.uint8)
    # light close to bridge text lines/objects
    kernel = np.ones((5, 5), np.uint8)
    mask2 = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    n, labels, stats, centroids = cv2.connectedComponentsWithStats(mask2, connectivity=8)
    comps = []
    for i in range(1, n):
        x, y, w, h, area = [int(v) for v in stats[i]]
        if area < 20000:
            continue
        ar = w / max(1, h)
        comps.append({"x": x, "y": y, "w": w, "h": h, "area": area, "aspect": round(ar, 3)})
    comps.sort(key=lambda c: -c["area"])
    best = None
    for c in comps:
        if c["area"] >= 80000 and 0.4 <= c["aspect"] <= 1.2:
            best = c
            break
    if best is None and comps:
        best = comps[0]
    return best, comps[:5]


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not TEMPLATE.exists() or not EXE.exists():
        raise SystemExit(f"missing template/exe: {TEMPLATE.exists()} {EXE.exists()}")
    shutil.copy2(TEMPLATE, WORK)
    objs_before = sla_objects(WORK)
    sla_before = parse_sla(WORK)
    sha_before = sha(WORK)
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    proc = subprocess.Popen([str(EXE), str(WORK)])
    own_pid = proc.pid
    print(f"[launch] scribus pid={own_pid} sla={WORK}", flush=True)
    win = None
    warning_info = {}
    dialogs_handled = []
    warning_dismissed = False
    dismiss_method = None
    focus_info = {}
    page_info = {"bbox": None, "comps": []}
    click_info = {"clicked": False, "fg_after_click": None, "fg_ok_after_click": False}
    render = {"error": "no_window"}
    sla_after = None
    objs_after = []
    windows_after_save = []
    try:
        t0 = time.time()
        while time.time() - t0 < 20.0:
            pids = {own_pid} | descendants(own_pid)
            windows_all = enum_windows(pids)
            if any(w["rect"][2] >= 900 or w["rect"][3] >= 600 for w in windows_all):
                break
            time.sleep(0.5)
        time.sleep(1.0)
        pref = ("确认", "确定", "OK", "替换", "全部替换", "忽略", "是", "Yes", "关闭", "取消", "Close", "Cancel")
        # Handle all modal dialogs (old-format warning, font substitution, etc.) via UIA buttons.
        for _round in range(10):
            pids = {own_pid} | descendants(own_pid)
            windows_all = enum_windows(pids)
            main_cand = [w for w in windows_all if w["rect"][2] >= 900 and w["rect"][3] >= 600]
            main_hwnd = main_cand[0]["hwnd"] if main_cand else None
            dialogs = [w for w in windows_all if w["hwnd"] != main_hwnd and w["area"] > 2000]
            if not dialogs:
                break
            dlg = dialogs[0]
            nodes, uia_err = uia_nodes(dlg["hwnd"], 3, 4.0)
            rec = {"window": dlg, "uia_nodes": nodes, "uia_err": uia_err, "clicked": None}
            buttons = [nd for nd in nodes if nd.get("control_type") == "Button" and nd.get("rect")]
            pref = ("确认", "确定", "OK", "替换", "全部替换", "忽略", "是", "Yes", "关闭", "取消", "Close", "Cancel")
            chosen = None
            for key in pref:
                for nd in buttons:
                    if key in nd["text"]:
                        chosen = nd
                        break
                if chosen:
                    break
            if chosen is None and buttons:
                chosen = buttons[0]
            if chosen:
                bx1, by1, bx2, by2 = chosen["rect"]
                cx, cy = (bx1 + bx2) // 2, (by1 + by2) // 2
                try:
                    win32gui.SetForegroundWindow(dlg["hwnd"])
                except Exception:
                    pass
                pyautogui.click(cx, cy)
                time.sleep(0.9)
                rec["clicked"] = chosen["text"]
                rec["closed"] = bool(not win32gui.IsWindow(dlg["hwnd"]))
            dialogs_handled.append(rec)
            if "警告" in dlg["title"]:
                warning_info = rec
                warning_dismissed = bool(rec.get("closed"))
                dismiss_method = f"uia_click:{rec.get('clicked')}" if rec.get("closed") else None
            time.sleep(0.4)
        # Wait for document loading to finish: poll for a white page component in the main window.
        pids = {own_pid} | descendants(own_pid)
        windows_all = enum_windows(pids)
        big = [w for w in windows_all if w["rect"][2] >= 900 and w["rect"][3] >= 600]
        best = None
        comps = []
        load_t0 = time.time()
        if big:
            win = big[0]
            vx, vy, vw, vh = visible_rect(win["rect"])
            while time.time() - load_t0 < 45.0:
                pids = {own_pid} | descendants(own_pid)
                wnow = enum_windows(pids)
                dialogs_now = [w for w in wnow if w["hwnd"] != win["hwnd"] and w["area"] > 2000]
                if dialogs_now:
                    # unexpected extra dialog during load: dismiss similarly
                    dlg = dialogs_now[0]
                    nodes, uia_err = uia_nodes(dlg["hwnd"], 3, 4.0)
                    rec = {"window": dlg, "uia_nodes": nodes, "uia_err": uia_err, "clicked": None}
                    buttons = [nd for nd in nodes if nd.get("control_type") == "Button" and nd.get("rect")]
                    nd = None
                    for key in pref:
                        for b in buttons:
                            if key in b["text"]:
                                nd = b
                                break
                        if nd:
                            break
                    if nd is None and buttons:
                        nd = buttons[0]
                    if nd:
                        bx1, by1, bx2, by2 = nd["rect"]
                        try:
                            win32gui.SetForegroundWindow(dlg["hwnd"])
                        except Exception:
                            pass
                        pyautogui.click((bx1 + bx2) // 2, (by1 + by2) // 2)
                        time.sleep(0.9)
                        rec["clicked"] = nd["text"]
                        rec["closed"] = bool(not win32gui.IsWindow(dlg["hwnd"]))
                    dialogs_handled.append(rec)
                    continue
                shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
                best, comps = detect_white_page(shot)
                if best is not None and best["area"] >= 80000 and 0.4 <= best["aspect"] <= 1.2:
                    break
                time.sleep(1.0)
            load_seconds = round(time.time() - load_t0, 2)
            if best is not None:
                # final full screenshot after load
                shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
                shot.save(SHOT)
                best, comps = detect_white_page(shot)
            focus_info = focus_window_no_restore(win["hwnd"], 4)
            time.sleep(0.6)
            render = render_stats(win["rect"])
            render["foreground"] = int(win32gui.GetForegroundWindow())
            render["fg_ok"] = bool(render["foreground"] == win["hwnd"])
            page_info = {"bbox": best, "comps": comps, "shot_size": [vw, vh],
                         "load_seconds": load_seconds if big else None}
            if best:
                # page0 object center relative to page: (0.525, 0.5)
                px = vx + best["x"] + int(0.525 * best["w"])
                py = vy + best["y"] + int(0.5 * best["h"])
                pyautogui.click(px, py)
                time.sleep(0.5)
                fg_c = int(win32gui.GetForegroundWindow())
                click_info = {"clicked": True, "click": [px, py], "fg_after_click": fg_c,
                              "fg_ok_after_click": bool(fg_c == win["hwnd"])}
                for _ in range(5):
                    pyautogui.press("right")
                    time.sleep(0.12)
                time.sleep(0.3)
                pyautogui.hotkey("ctrl", "s")
                time.sleep(1.2)
                pids2 = {own_pid} | descendants(own_pid)
                windows_after_save = enum_windows(pids2)[:6]
    except Exception as e:
        warning_info["exception"] = repr(e)
    finally:
        kill_pids = {own_pid} | descendants(own_pid)
        for pid in sorted(kill_pids, reverse=True):
            try:
                psutil.Process(pid).terminate()
            except Exception:
                pass
        time.sleep(0.8)
        for pid in sorted(kill_pids, reverse=True):
            try:
                if psutil.pid_exists(pid):
                    psutil.Process(pid).kill()
            except Exception:
                pass
        time.sleep(0.5)
    remaining = [pid for pid in kill_pids if psutil.pid_exists(pid)]
    qg_restored = False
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
        qg_canvas = call({"op": "canvas"}, timeout=5)
    except Exception as e:
        qg_canvas = {"error": repr(e)}
    sla_after = parse_sla(WORK)
    objs_after = sla_objects(WORK)
    sha_after = sha(WORK)
    changed = []
    for i in range(min(len(objs_before), len(objs_after))):
        b, a = objs_before[i], objs_after[i]
        if b != a:
            dx = None
            try:
                dx = float(a["XPOS"]) - float(b["XPOS"])
            except Exception:
                pass
            dy = None
            try:
                dy = float(a["YPOS"]) - float(b["YPOS"])
            except Exception:
                pass
            changed.append({"index": i, "OwnPage": b.get("OwnPage"), "before": b, "after": a,
                            "dx": round(dx, 4) if dx is not None else None,
                            "dy": round(dy, 4) if dy is not None else None})
    xpos_increase = any((c["dx"] or 0) > 0 for c in changed)
    vr = render.get("visible_rect", [0, 0, 0, 0]) if isinstance(render, dict) else [0, 0, 0, 0]
    render_ok = bool(vr[2] >= 800 and vr[3] >= 500 and render.get("std_gray", 0) >= 5
                     and render.get("quantized_unique_colors", 0) >= 20)
    cleanup_ok = len(remaining) == 0 and (not qg_min or qg_restored)
    if win is not None and render_ok and cleanup_ok and xpos_increase and sha_after != sha_before:
        verdict = "link-ok"
    elif win is not None and render_ok and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M401 Scribus pixel action -> SLA XML external verification link probe "
                         "(focus_window_no_restore + white-page detection + click object center + Right x5 + "
                         "Ctrl+S; 0 train/0 collect; probe screenshot only under scribus_scratch)",
                 "seconds": round(time.time() - t_all, 1),
                 "work_sla": str(WORK.relative_to(ROOT)).replace("\\", "/"),
                 "probe_shot": str(SHOT.relative_to(ROOT)).replace("\\", "/")},
        "warning_dismissed": warning_dismissed,
        "dismiss_method": dismiss_method,
        "warning_dialog": warning_info,
        "dialogs_handled": dialogs_handled,
        "window": win,
        "focus": focus_info,
        "render": render,
        "page_detection": page_info,
        "click": click_info,
        "windows_after_save": windows_after_save,
        "sla_before": sla_before,
        "sla_after": sla_after,
        "sha_before": sha_before[:16],
        "sha_after": sha_after[:16],
        "changed_objects": changed[:5],
        "n_changed_objects": len(changed),
        "xpos_increase": bool(xpos_increase),
        "qgis_minimized": qg_min,
        "qgis_restored": qg_restored,
        "qgis_canvas": qg_canvas,
        "cleanup": {"killed_pids": sorted(kill_pids), "remaining_pids": remaining},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[warning]", warning_dismissed, dismiss_method, flush=True)
    print("[dialogs]", json.dumps([{"title": d["window"]["title"], "clicked": d.get("clicked"),
                                    "closed": d.get("closed"),
                                    "texts": [n.get("text") for n in d.get("uia_nodes", []) if n.get("text")][:4]}
                                   for d in dialogs_handled], ensure_ascii=False)[:600], flush=True)
    print("[focus]", json.dumps(focus_info), flush=True)
    print("[render]", json.dumps(render), flush=True)
    print("[page]", json.dumps(page_info)[:500], flush=True)
    print("[click]", json.dumps(click_info), flush=True)
    print("[sla]", json.dumps({"sha_before": sha_before[:16], "sha_after": sha_after[:16],
                               "n_changed": len(changed), "changed": changed[:2]}, ensure_ascii=False)[:600], flush=True)
    print("[qgis]", qg_min, qg_restored, json.dumps(qg_canvas)[:200], flush=True)
    print("[cleanup] remaining=", remaining, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
