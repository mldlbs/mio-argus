"""M429: KiCad 10 pcbnew task-family calibration (selection verify + pixel-move dose-response Delta in {20,40,80}).

Prereg: results/paper/M429_PREREG.md
Per Delta px: headless pcbnew Python generates fresh m429_dose{Delta}.kicad_pcb (footprint Probe:ProbeFP + SMD
pad 20x10mm at 60,60mm); launch pcbnew GUI, MoveWindow [120,80,1800,1050], focus, red pad detect area>=1500,
click pad center, popup pick footprint row (cx+100,cy+60), press M, move mouse +Delta px, click, Ctrl+S, parse
footprint (at x y) -> dx_mm mapping. Selection verify: after +40px move, select again and M -40px back to 60.
Kills own pid/children; restores QGIS canonical. 0 train, 0 collect.
"""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows, uia_nodes  # noqa: E402
from m403_scribus_minimal_red_rect_probe import detect_red  # noqa: E402
from m418_gimp_fourth_category_probe import focus_fixed  # noqa: E402
from m428_kicad_fifth_category_probe import (  # noqa: E402
    SCRATCH, KICAD_PY, PCBNEW, CANON_EXT, GEN_CODE, parse_fp_at, kill_own,
)

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m429_kicad_calibration_selection_dose.json"
DELTAS = [20, 40, 80]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def detect_pad(shot):
    a = np.asarray(shot).astype(np.int16)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    mask = ((R >= 150) & ((R - G) >= 60) & ((R - B) >= 60)).astype(np.uint8)
    n, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
    comps = []
    for i in range(1, n):
        x, y, w, h, area = [int(v) for v in stats[i]]
        if area < 1500 or area > 30000:
            continue
        ar = w / max(1, h)
        if 1.2 <= ar <= 3.0:
            comps.append({"x": x, "y": y, "w": w, "h": h, "area": area,
                          "cx": round(float(centroids[i][0]), 1), "cy": round(float(centroids[i][1]), 1)})
    comps.sort(key=lambda c: -c["area"])
    return (comps[0] if comps else None), comps[:5]


def wait_red(vx, vy, vw, vh, tries=12):
    red = None
    for _ in range(tries):
        shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
        red, _ = detect_pad(shot)
        if red and red["area"] >= 1500:
            return red
        time.sleep(0.7)
    return red


def pixel_move(win, delta_px, max_attempts=3):
    """Detect red pad, click center, popup pick footprint, M, move mouse delta_px, click, Ctrl+S."""
    attempts = []
    for att in range(1, max_attempts + 1):
        pyautogui.press("esc")
        time.sleep(0.2)
        pyautogui.press("home")
        time.sleep(0.5)
        rr = safe_rect(win["hwnd"]) or [120, 80, 1800, 1050]
        vx, vy, vw, vh = visible_rect(rr)
        red = wait_red(vx, vy, vw, vh, 10)
        if not (red and red["area"] >= 1500):
            attempts.append({"attempt": att, "error": "red_not_detected"})
            continue
        cx = vx + red["x"] + red["w"] // 2
        cy = vy + red["y"] + red["h"] // 2
        pyautogui.click(cx, cy)
        time.sleep(0.6)
        pyautogui.click(cx + 100, cy + 60)
        time.sleep(0.6)
        pyautogui.press("m")
        time.sleep(0.6)
        pyautogui.moveTo(cx + delta_px, cy)
        time.sleep(0.6)
        pyautogui.click(cx + delta_px, cy)
        time.sleep(0.6)
        pyautogui.hotkey("ctrl", "s")
        time.sleep(1.5)
        pyautogui.press("esc")
        time.sleep(0.3)
        attempts.append({"attempt": att, "red": red, "click": [cx, cy], "delta_px": delta_px})
        return attempts
    return attempts


def run_delta(delta):
    pcb = SCRATCH / f"m429_dose{delta}.kicad_pcb"
    gen_py = SCRATCH / f"m429_gen_{delta}.py"
    gen_py.write_text(GEN_CODE.replace("__PCB__", str(pcb)), encoding="utf-8")
    gen = subprocess.run([str(KICAD_PY), str(gen_py)], capture_output=True, text=True, timeout=120)
    if not pcb.exists():
        raise SystemExit(f"pcb generation failed: {gen.stderr[-300:]}")
    x0, y0 = parse_fp_at(pcb)
    sha_before = sha(pcb)
    proc = subprocess.Popen([str(PCBNEW), str(pcb)])
    own_pid = proc.pid
    rec = {"delta_px": delta, "pcb": str(pcb.relative_to(ROOT)).replace("\\", "/"),
           "x_before": x0, "y_before": y0, "dialogs": [], "window": None, "focus": {},
           "render": {}, "red": None, "attempts": [], "x_after": None, "y_after": None, "dx_mm": None,
           "x_after_back": None, "dx_back_mm": None, "sha_before": sha_before[:16], "sha_after": None,
           "remaining_pids": [], "error": None}
    try:
        t0 = time.time()
        win = None
        while time.time() - t0 < 45.0:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
            if big:
                win = big[0]
                break
            time.sleep(0.6)
        if win is None:
            rec["error"] = "no_main_window"
            return rec
        time.sleep(2.5)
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
        rec["window"] = win
        focus = focus_fixed(win["hwnd"], 4)
        time.sleep(0.5)
        pyautogui.press("home")
        time.sleep(0.6)
        rec["focus"] = focus
        vx, vy, vw, vh = visible_rect(win["rect"])
        red = wait_red(vx, vy, vw, vh, 12)
        rec["red"] = red
        if not (red and red["area"] >= 1500):
            rec["error"] = "red_not_detected"
            return rec
        rec["attempts"] = pixel_move(win, delta, 3)
        x1, y1 = parse_fp_at(pcb)
        rec["x_after"] = x1
        rec["y_after"] = y1
        rec["dx_mm"] = round(x1 - x0, 4) if (x1 is not None and x0 is not None) else None
        rec["sha_after"] = sha(pcb)[:16]
        if delta == 40:
            # selection verify: move back -40 px
            rec["attempts_back"] = pixel_move(win, -delta, 3)
            xb, yb = parse_fp_at(pcb)
            rec["x_after_back"] = xb
            rec["dx_back_mm"] = round(xb - x0, 4) if (xb is not None and x0 is not None) else None
        rec["render"] = render_stats(win["rect"])
    except Exception as e:
        rec["error"] = repr(e)
    finally:
        kill_pids, remaining = kill_own(own_pid)
        rec["remaining_pids"] = remaining
    return rec


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    runs = []
    try:
        for d in DELTAS:
            r = run_delta(d)
            runs.append(r)
            print(f"[delta {d}px] dx_mm={r.get('dx_mm')} back={r.get('x_after_back')} dx_back={r.get('dx_back_mm')} "
                  f"red={bool(r.get('red'))} rem={r.get('remaining_pids')} err={r.get('error')}", flush=True)
    finally:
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
    red_ok = all(bool(r.get("red") and r["red"].get("area", 0) >= 1500) for r in runs)
    dose_detail = []
    for r in runs:
        d = r["delta_px"]
        got = r.get("dx_mm")
        ratio = round(got / d, 5) if (got is not None and d) else None
        dose_detail.append({"delta_px": d, "dx_mm": got, "mm_per_px": ratio,
                            "ok": bool(got is not None and got > 0.01)})
    doses_ok = all(x["ok"] for x in dose_detail)
    r40 = next((r for r in runs if r["delta_px"] == 40), None)
    selection_ok = bool(r40 and r40.get("dx_mm") is not None and r40["dx_mm"] > 0.01
                        and r40.get("dx_back_mm") is not None and abs(r40["dx_back_mm"]) <= 0.01)
    cleanup_ok = all(len(r["remaining_pids"]) == 0 for r in runs) and qg_ok
    if red_ok and doses_ok and selection_ok and cleanup_ok:
        verdict = "calib-ok"
    elif red_ok and selection_ok and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M429 KiCad 10 pcbnew task-family calibration: popup pick footprint + M pixel-move "
                         "dose-response Delta px in {20,40,80} and selection verify +40px then -40px back to 60; "
                         ".kicad_pcb footprint at verifier; 0 train/0 collect",
                 "seconds": round(time.time() - t_all, 1), "deltas_px": DELTAS},
        "dose_detail": dose_detail, "selection_ok": selection_ok, "doses_ok": doses_ok,
        "red_ok": red_ok, "cleanup_ok": cleanup_ok,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored, "qgis_canvas": qg_canvas,
        "runs": runs, "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[dose_detail]", json.dumps(dose_detail), flush=True)
    print("[checks]", json.dumps({"selection_ok": selection_ok, "doses_ok": doses_ok,
                                  "red_ok": red_ok, "cleanup_ok": cleanup_ok, "qgis_ok": qg_ok}), flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
