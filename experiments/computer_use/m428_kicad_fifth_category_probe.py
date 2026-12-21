"""M428: fifth non-map category candidate probe -- KiCad 10 pcbnew EDA (pixel click + M move + .kicad_pcb verifier).

Prereg: results/paper/M428_PREREG.md
Headless KiCad pcbnew Python generates minimal m428_probe.kicad_pcb (footprint Probe:ProbeFP + SMD pad 20x10mm
at 60,60 mm); GUI pcbnew opens it; dismiss first-run dialogs safely; detect red pad component; click center;
press M, move mouse +60px, click, Ctrl+S; parse footprint (at x y) from .kicad_pcb (expect x increase).
Kills own pid/children; restores QGIS canonical. 0 train, 0 collect.
"""
import ctypes
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows, uia_nodes  # noqa: E402
from m403_scribus_minimal_red_rect_probe import detect_red  # noqa: E402
from m418_gimp_fourth_category_probe import focus_fixed  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m428_kicad_fifth_category_probe.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/kicad_scratch"
PCB = SCRATCH / "m428_probe.kicad_pcb"
GEN_PY = SCRATCH / "m428_gen.py"
SHOT = SCRATCH / "m428_probe.png"
LOCAL = Path(os.environ.get("LOCALAPPDATA", r"C:\Users\gf191\AppData\Local"))
KICAD_BIN = LOCAL / "Programs" / "KiCad" / "10.0" / "bin"
KICAD_PY = KICAD_BIN / "python.exe"
PCBNEW = KICAD_BIN / "pcbnew.exe"
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]

GEN_CODE = r'''import pcbnew, os
out = r"__PCB__"
board = pcbnew.BOARD()
fp = pcbnew.FOOTPRINT(board)
fp.SetFPID(pcbnew.LIB_ID("Probe", "ProbeFP"))
fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(60.0), pcbnew.FromMM(60.0)))
pad = pcbnew.PAD(fp)
pad.SetNumber("1")
pad.SetShape(pcbnew.PAD_SHAPE_RECT)
pad.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(20.0), pcbnew.FromMM(10.0)))
pad.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(60.0), pcbnew.FromMM(60.0)))
pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
pad.SetLayerSet(pad.SMDMask())
fp.Add(pad)
board.Add(fp)
pcbnew.SaveBoard(out, board)
print("GEN_OK", os.path.exists(out), os.path.getsize(out))
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_fp_at(path):
    t = Path(path).read_text(encoding="utf-8", errors="ignore")
    m = re.search(r'\(footprint\s+"Probe:ProbeFP"[\s\S]{0,500}?\(at\s+([-0-9.]+)\s+([-0-9.]+)', t)
    if m:
        return float(m.group(1)), float(m.group(2))
    return None, None


def kill_own(own_pid):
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
    time.sleep(0.4)
    return kill_pids, [pid for pid in kill_pids if psutil.pid_exists(pid)]


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not KICAD_PY.exists() or not PCBNEW.exists():
        raise SystemExit(f"missing kicad exe: {KICAD_PY.exists()} {PCBNEW.exists()}")
    GEN_PY.write_text(GEN_CODE.replace("__PCB__", str(PCB)), encoding="utf-8")
    gen = subprocess.run([str(KICAD_PY), str(GEN_PY)], capture_output=True, text=True, timeout=120)
    if not PCB.exists():
        raise SystemExit(f"pcb generation failed rc={gen.returncode} out={gen.stdout[-300:]} err={gen.stderr[-300:]}")
    x0, y0 = parse_fp_at(PCB)
    sha_before = sha(PCB)
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    proc = subprocess.Popen([str(PCBNEW), str(PCB)])
    own_pid = proc.pid
    print(f"[launch] pcbnew pid={own_pid} pcb={PCB} x0={x0}", flush=True)
    win = None
    dialogs = []
    focus = {}
    render = {}
    red = None
    click_info = {}
    transform = {}
    error = None
    x_after = y_after = None
    sha_after = None
    try:
        t0 = time.time()
        pref = ("下一步", "完成", "Finish", "Next", "确定", "OK", "关闭", "Close", "取消", "Cancel")
        while time.time() - t0 < 70.0:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
            if big:
                win = big[0]
                break
            dlgs = [w for w in ws if w["area"] > 2000 and w["rect"][2] < 900]
            if dlgs:
                dlg = dlgs[0]
                nodes, uia_err = uia_nodes(dlg["hwnd"], 3, 3.0)
                rec = {"window": dlg, "uia_nodes": nodes[:8], "uia_err": uia_err, "clicked": None}
                buttons = [nd for nd in nodes if nd.get("control_type") == "Button" and nd.get("rect")]
                chosen = None
                for key in pref:
                    for nd in buttons:
                        if key in nd["text"]:
                            chosen = nd
                            break
                    if chosen:
                        break
                try:
                    win32gui.SetForegroundWindow(dlg["hwnd"])
                except Exception:
                    pass
                if chosen is not None:
                    bx1, by1, bx2, by2 = chosen["rect"]
                    pyautogui.click((bx1 + bx2) // 2, (by1 + by2) // 2)
                    rec["clicked"] = chosen["text"]
                else:
                    pyautogui.press("enter")
                    rec["clicked"] = "enter"
                time.sleep(0.9)
                rec["closed"] = bool(not win32gui.IsWindow(dlg["hwnd"]))
                dialogs.append(rec)
                continue
            time.sleep(0.6)
        if win is None:
            error = "no_main_window"
        else:
            time.sleep(2.5)
            for _round in range(6):
                pids = {own_pid} | descendants(own_pid)
                ws = enum_windows(pids)
                big2 = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
                if big2:
                    win = big2[0]
                dlgs = [w for w in ws if w["hwnd"] != win["hwnd"] and w["area"] > 2000
                        and w["area"] < 600000 and w["rect"][2] < 900]
                if not dlgs:
                    break
                dlg = dlgs[0]
                nodes, uia_err = uia_nodes(dlg["hwnd"], 3, 3.0)
                rec = {"window": dlg, "uia_nodes": nodes[:8], "uia_err": uia_err, "clicked": None}
                buttons = [nd for nd in nodes if nd.get("control_type") == "Button" and nd.get("rect")]
                chosen = None
                for key in pref:
                    for nd in buttons:
                        if key in nd["text"]:
                            chosen = nd
                            break
                    if chosen:
                        break
                try:
                    win32gui.SetForegroundWindow(dlg["hwnd"])
                except Exception:
                    pass
                if chosen is not None:
                    bx1, by1, bx2, by2 = chosen["rect"]
                    pyautogui.click((bx1 + bx2) // 2, (by1 + by2) // 2)
                    rec["clicked"] = chosen["text"]
                else:
                    pyautogui.press("esc")
                    rec["clicked"] = "esc"
                time.sleep(0.8)
                rec["closed"] = bool(not win32gui.IsWindow(dlg["hwnd"]))
                dialogs.append(rec)
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
            if big:
                win = big[0]
            r0 = safe_rect(win["hwnd"])
            if r0:
                vx0, vy0, vw0, vh0 = visible_rect(r0)
                if vw0 < 1200 or vh0 < 700 or r0[0] < 0 or r0[1] < 0 or r0[1] > 300:
                    try:
                        win32gui.ShowWindow(win["hwnd"], win32con.SW_RESTORE)
                        win32gui.MoveWindow(win["hwnd"], 120, 80, 1800, 1050, True)
                        time.sleep(0.6)
                    except Exception:
                        pass
                    r0 = safe_rect(win["hwnd"])
                    if r0:
                        win["rect"] = r0
                        win["moved"] = True
            focus = focus_fixed(win["hwnd"], 4)
            time.sleep(0.5)
            vx, vy, vw, vh = visible_rect(win["rect"])
            best_red = None
            for _ in range(15):
                shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
                r_, comps = detect_red(shot)
                if r_ and r_["area"] >= 1500:
                    best_red = r_
                    shot.save(SHOT)
                    break
                time.sleep(0.7)
            if best_red is None:
                try:
                    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
                    shot.save(SHOT)
                except Exception:
                    pass
            render = render_stats(win["rect"])
            if best_red is not None:
                red = best_red
                cx = vx + red["x"] + red["w"] // 2
                cy = vy + red["y"] + red["h"] // 2
                pyautogui.click(cx, cy)
                time.sleep(0.6)
                # disambiguation popup appears (pad vs footprint): click footprint row (item 2)
                pyautogui.click(cx + 100, cy + 60)
                time.sleep(0.6)
                click_info = {"click": [cx, cy], "popup_pick": [cx + 100, cy + 60],
                              "fg_ok": bool(int(win32gui.GetForegroundWindow()) == win["hwnd"])}
                pyautogui.press("m")
                time.sleep(0.6)
                pyautogui.moveTo(cx + 80, cy)
                time.sleep(0.6)
                pyautogui.click(cx + 80, cy)
                time.sleep(0.6)
                pyautogui.screenshot(region=(vx, vy, vw, vh)).save(SCRATCH / "m428_after_keys.png")
                pyautogui.hotkey("ctrl", "s")
                time.sleep(1.5)
                transform = {"keys": ["popup_pick_footprint", "m", "move +80px", "click", "ctrl+s"], "saved": True}
            else:
                red = None
    except Exception as e:
        error = repr(e)
    finally:
        kill_pids, remaining = kill_own(own_pid)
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
        call({"op": "win", "maximize": True}, timeout=5)
        call({"op": "set_extent", "box": CANON_EXT}, timeout=5)
        qg_canvas = call({"op": "canvas"}, timeout=5)
    except Exception as e:
        qg_canvas = {"error": repr(e)}
    ext_ok = bool(isinstance(qg_canvas, dict) and isinstance(qg_canvas.get("extent"), list)
                  and all(abs(float(a) - float(b)) < 1e-4 for a, b in zip(qg_canvas["extent"], CANON_EXT)))
    qg_ok = bool(isinstance(qg_canvas, dict) and qg_canvas.get("ok")
                 and abs(float(qg_canvas.get("scale", 0)) - 318059.1985124024) < 0.01
                 and ext_ok and (not qg_min or qg_restored))
    x_after, y_after = parse_fp_at(PCB)
    sha_after = sha(PCB)
    dx = round(x_after - x0, 4) if (x_after is not None and x0 is not None) else None
    vr = render.get("visible_rect", [0, 0, 0, 0]) if isinstance(render, dict) else [0, 0, 0, 0]
    render_ok = bool(vr[2] >= 800 and vr[3] >= 500 and render.get("std_gray", 0) >= 5
                     and render.get("quantized_unique_colors", 0) >= 20)
    red_ok = bool(red and red.get("area", 0) >= 1500)
    move_ok = bool(dx is not None and dx > 0.01)
    cleanup_ok = len(remaining) == 0 and qg_ok
    if error is None and render_ok and red_ok and move_ok and cleanup_ok:
        verdict = "probe-ok"
    elif win is not None and render_ok and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M428 fifth non-map category candidate probe: KiCad 10 pcbnew EDA pixel click + M move + "
                         "Ctrl+S + .kicad_pcb footprint (at x y) verifier; 0 train/0 collect; probe shot only "
                         "under kicad_scratch",
                 "seconds": round(time.time() - t_all, 1), "pcbnew": str(PCBNEW),
                 "pcb": str(PCB.relative_to(ROOT)).replace("\\", "/"),
                 "probe_shot": str(SHOT.relative_to(ROOT)).replace("\\", "/")},
        "gen_rc": gen.returncode, "x_before": x0, "y_before": y0, "x_after": x_after, "y_after": y_after, "dx": dx,
        "sha_before": sha_before[:16], "sha_after": sha_after[:16],
        "window": win, "dialogs": dialogs, "focus": focus, "render": render, "red": red,
        "click": click_info, "transform": transform,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored, "qgis_canvas": qg_canvas,
        "cleanup": {"killed_pids": sorted(kill_pids), "remaining_pids": remaining},
        "checks": {"render_ok": render_ok, "red_ok": red_ok, "move_ok": move_ok,
                   "cleanup_ok": cleanup_ok, "error": error},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[window]", json.dumps(win, ensure_ascii=False), flush=True)
    print("[dialogs]", json.dumps([{"title": d["window"]["title"], "clicked": d.get("clicked"),
                                    "closed": d.get("closed")} for d in dialogs], ensure_ascii=False)[:400], flush=True)
    print("[focus]", json.dumps(focus), "render", json.dumps(render), flush=True)
    print("[red]", json.dumps(red), "click", json.dumps(click_info), "transform", json.dumps(transform), flush=True)
    print("[pcb] at", x0, y0, "->", x_after, y_after, "dx", dx, "sha", sha_before[:16], sha_after[:16], flush=True)
    print("[qgis]", qg_min, qg_restored, json.dumps(qg_canvas)[:160], flush=True)
    print("[cleanup] remaining=", remaining, "error=", error, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
