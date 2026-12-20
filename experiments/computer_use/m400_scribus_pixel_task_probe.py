"""M400: Scribus DTP pixel-task link probe (second non-map category; blocking-instrument; 0 train/0 collect).

Prereg: results/paper/M400_PREREG.md
Copies template SLA to scratch, launches Scribus (QGIS minimized by title), enumerates own-pid windows,
reads warning dialog text/buttons (win32 child texts + UIA), safely dismisses warning (Enter/Esc/button),
verifies main window render, then tests a simple pixel action -> Ctrl+S -> SLA XML external verification
(click page canvas center, Right x5, Ctrl+S; compare SLA before/after). Kills only own pid/children.
"""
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

import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect, safe_rect, walk_named  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m400_scribus_pixel_task_probe.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/scribus_scratch"
TEMPLATE = Path(r"C:\Program Files\Scribus 1.6.6\share\templates\Lulu_and_Createspace_6x9_paper_book\Lulu_and_Createspace_6x9_paper_book.sla")
WORK = SCRATCH / "m400_probe.sla"
EXE = Path(r"C:\Program Files\Scribus 1.6.6\Scribus.exe")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_sla(path):
    try:
        tree = ET.parse(path)
        root = tree.getroot()
        pages = objs = 0
        coords = []
        for el in root.iter():
            t = el.tag.split("}")[-1]
            if t == "PAGE":
                pages += 1
            if t == "PAGEOBJECT":
                objs += 1
                if len(coords) < 5:
                    coords.append({k: el.attrib.get(k) for k in ("ItemID", "XPOS", "YPOS", "WIDTH", "HEIGHT")})
        return {"ok": True, "pages": pages, "objects": objs, "coords_head": coords,
                "size": path.stat().st_size, "sha": sha(path)[:16]}
    except Exception as e:
        return {"ok": False, "error": repr(e)}


def enum_windows(pids):
    found = []

    def cb(hwnd, extra):
        try:
            if not win32gui.IsWindowVisible(hwnd):
                return True
            _, wpid = win32process.GetWindowThreadProcessId(hwnd)
            if wpid not in pids:
                return True
            r = win32gui.GetWindowRect(hwnd)
            w, h = r[2] - r[0], r[3] - r[1]
            found.append({"hwnd": hwnd, "pid": wpid, "title": win32gui.GetWindowText(hwnd) or "",
                          "class": win32gui.GetClassName(hwnd) or "",
                          "rect": [int(r[0]), int(r[1]), int(w), int(h)], "area": w * h})
        except Exception:
            pass
        return True

    try:
        win32gui.EnumWindows(cb, None)
    except Exception:
        pass
    found.sort(key=lambda x: -x["area"])
    return found


def uia_nodes(hwnd, max_level=3, budget=4.0):
    """Read-only UIA walk returning text/control_type/bounding rect (left, top, right, bottom)."""
    t0 = time.time()
    out = []
    try:
        from pywinauto import Desktop
        w = Desktop(backend="uia").window(handle=hwnd)
    except Exception as e:
        return out, str(e)
    stack = [(w, 0)]
    while stack and (time.time() - t0) < budget:
        node, depth = stack.pop(0)
        try:
            kids = node.children()
        except Exception:
            kids = []
        for k in kids:
            if (time.time() - t0) > budget:
                break
            try:
                t = (k.window_text() or "").strip()
                ct = k.element_info.control_type or ""
                r = k.element_info.rectangle
                rect = [int(r.left), int(r.top), int(r.right), int(r.bottom)]
            except Exception:
                t, ct, rect = "", "", None
            if t or ct in ("Button", "Text"):
                out.append({"text": t[:80], "control_type": ct, "rect": rect, "depth": depth + 1})
            if depth + 1 < max_level and len(out) < 120:
                stack.append((k, depth + 1))
    return out, None


def child_texts(hwnd, limit=30):
    acc = []

    def cb(ch, extra):
        try:
            t = (win32gui.GetWindowText(ch) or "").strip()
            c = win32gui.GetClassName(ch) or ""
            if t or c in ("Button", "Static", "Edit"):
                r = win32gui.GetWindowRect(ch)
                acc.append({"hwnd": ch, "class": c, "text": t[:80],
                            "rect": [int(r[0]), int(r[1]), int(r[2] - r[0]), int(r[3] - r[1])]})
        except Exception:
            pass
        return True

    try:
        win32gui.EnumChildWindows(hwnd, cb, None)
    except Exception:
        pass
    return acc[:limit]


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not TEMPLATE.exists() or not EXE.exists():
        raise SystemExit(f"missing template/exe: {TEMPLATE.exists()} {EXE.exists()}")
    shutil.copy2(TEMPLATE, WORK)
    sla_before = parse_sla(WORK)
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
    warning = None
    warning_info = {}
    warning_dismissed = False
    dismiss_method = None
    render = {"error": "no_window"}
    pixel_result = {"attempted": False, "changed": False}
    sla_after = None
    windows_all = []
    try:
        t0 = time.time()
        main_win = None
        while time.time() - t0 < 20.0:
            pids = {own_pid} | descendants(own_pid)
            windows_all = enum_windows(pids)
            cand = [w for w in windows_all if w["rect"][2] >= 900 or w["rect"][3] >= 600]
            if cand:
                main_win = cand[0]
                break
            time.sleep(0.5)
        time.sleep(1.0)
        pids = {own_pid} | descendants(own_pid)
        windows_all = enum_windows(pids)
        # find warning dialog by title/text
        for w in windows_all:
            if any(k in w["title"] for k in ("警告", "Warning", "Scribus")) and w["area"] < 2000000:
                pass
        dialogs = [w for w in windows_all if w["area"] < 900000 and any(k in w["title"] for k in ("警告", "Warning", "错误", "Error"))]
        if dialogs:
            warning = dialogs[0]
        else:
            # fallback: any smaller window besides main
            big = [w for w in windows_all if w["rect"][2] >= 900]
            small = [w for w in windows_all if w not in big]
            if small:
                warning = small[0]
        if warning:
            nodes, uia_err = uia_nodes(warning["hwnd"], 3, 4.0)
            warning_info = {"window": warning, "children": child_texts(warning["hwnd"], 40),
                            "uia_nodes": nodes, "uia_err": uia_err}
            try:
                win32gui.SetForegroundWindow(warning["hwnd"])
            except Exception:
                pass
            time.sleep(0.4)
            # try Enter
            pyautogui.press("enter")
            time.sleep(0.7)
            if not win32gui.IsWindow(warning["hwnd"]):
                warning_dismissed = True
                dismiss_method = "enter"
            else:
                pyautogui.press("esc")
                time.sleep(0.7)
                if not win32gui.IsWindow(warning["hwnd"]):
                    warning_dismissed = True
                    dismiss_method = "esc"
                else:
                    # click OK/Close-like UIA button center
                    for nd in nodes:
                        if nd.get("control_type") == "Button" and any(
                                k in nd["text"] for k in ("确定", "OK", "关闭", "Close", "是", "Yes")) \
                                and nd.get("rect"):
                            bx1, by1, bx2, by2 = nd["rect"]
                            cx, cy = (bx1 + bx2) // 2, (by1 + by2) // 2
                            try:
                                win32gui.SetForegroundWindow(warning["hwnd"])
                            except Exception:
                                pass
                            pyautogui.click(cx, cy)
                            time.sleep(0.7)
                            if not win32gui.IsWindow(warning["hwnd"]):
                                warning_dismissed = True
                                dismiss_method = f"uia_click:{nd['text']}"
                                break
        else:
            warning_dismissed = True
            dismiss_method = "no_dialog"
        time.sleep(2.0)
        # main window
        pids = {own_pid} | descendants(own_pid)
        windows_all = enum_windows(pids)
        big = [w for w in windows_all if w["rect"][2] >= 900 and w["rect"][3] >= 600]
        if big:
            win = big[0]
            for _ in range(3):
                try:
                    win32gui.SetForegroundWindow(win["hwnd"])
                except Exception:
                    pass
                try:
                    import ctypes
                    ctypes.windll.user32.SwitchToThisWindow(win["hwnd"], True)
                except Exception:
                    pass
                time.sleep(0.5)
                if win32gui.GetForegroundWindow() == win["hwnd"]:
                    break
            time.sleep(0.8)
            render = render_stats(win["rect"])
            if render.get("std_gray", 0) < 5:
                time.sleep(1.5)
                render = render_stats(win["rect"])
            render["foreground"] = int(win32gui.GetForegroundWindow())
            render["fg_ok"] = bool(render["foreground"] == win["hwnd"])
            # pixel action test: click canvas center, Right x5, Ctrl+S
            vx, vy, vw, vh = visible_rect(win["rect"])
            pyautogui.click(vx + vw // 2, vy + vh // 2)
            time.sleep(0.4)
            for _ in range(5):
                pyautogui.press("right")
                time.sleep(0.1)
            time.sleep(0.3)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.0)
            sla_after = parse_sla(WORK)
            pixel_result = {"attempted": True, "click": [vx + vw // 2, vy + vh // 2],
                            "changed_sha": bool(sla_after.get("sha") != sla_before.get("sha")),
                            "changed_size": bool(sla_after.get("size") != sla_before.get("size")),
                            "changed_coords": bool(sla_after.get("coords_head") != sla_before.get("coords_head"))}
            pixel_result["changed"] = bool(pixel_result["changed_sha"] or pixel_result["changed_size"] or pixel_result["changed_coords"])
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
    if sla_after is None:
        sla_after = parse_sla(WORK)
    vr = render.get("visible_rect", [0, 0, 0, 0]) if isinstance(render, dict) else [0, 0, 0, 0]
    render_ok = bool(vr[2] >= 800 and vr[3] >= 500 and render.get("std_gray", 0) >= 5
                     and render.get("quantized_unique_colors", 0) >= 20)
    ok = bool((warning is None or warning_dismissed) and win is not None and render_ok
              and isinstance(sla_after, dict) and sla_after.get("ok") and len(remaining) == 0
              and (not qg_min or qg_restored))
    partial = bool(win is not None and render_ok)
    verdict = "probe-ok" if ok else ("partial" if partial else "fail")
    res = {
        "status": "ok",
        "meta": {"note": "M400 Scribus DTP pixel-task link probe (warning dialog handling + pixel action -> SLA XML "
                         "verifier); 0 training, 0 collection; blocking-instrument for M5-V second non-map category",
                 "seconds": round(time.time() - t_all, 1), "exe": str(EXE),
                 "work_sla": str(WORK.relative_to(ROOT)).replace("\\", "/")},
        "windows_seen": windows_all[:10],
        "warning_dialog": warning_info,
        "warning_dismissed": warning_dismissed,
        "dismiss_method": dismiss_method,
        "window": win,
        "render": render,
        "sla_before": sla_before,
        "sla_after": sla_after,
        "pixel_action": pixel_result,
        "qgis_minimized": qg_min,
        "qgis_restored": qg_restored,
        "cleanup": {"killed_pids": sorted(kill_pids), "remaining_pids": remaining},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[warning]", json.dumps({"dismissed": warning_dismissed, "method": dismiss_method,
                                   "children": warning_info.get("children", [])[:6]}, ensure_ascii=False)[:500], flush=True)
    print("[window]", json.dumps(win, ensure_ascii=False), flush=True)
    print("[render]", json.dumps(render), flush=True)
    print("[sla]", json.dumps({"before": sla_before, "after": sla_after}, ensure_ascii=False)[:400], flush=True)
    print("[pixel]", json.dumps(pixel_result), flush=True)
    print("[cleanup] remaining=", remaining, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
