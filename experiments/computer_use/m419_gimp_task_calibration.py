"""M419: GIMP 3 task-family calibration (selection verify + arrow-key dose-response d in {1,3,6,10}).

Prereg: results/paper/M419_PREREG.md
Per d: headless GIMP Python generates fresh m419_dose{d}.xcf (white bg + probe_red 180x120 at 60,60); launch GUI,
exclude splash, close small dialogs, MoveWindow [120,80,1800,1050], focus, red detect area>=5000, pixel click
Move tool icon (window local 32,103), click red center, Right x d, Ctrl+S, headless read probe_red offsets
(expect dx == d exact). For d=1 selection verify Right1 -> +1 then Left1 -> back to 60. Kills own pid/children;
restores QGIS canonical via bridge (win maximize + set_extent + verify). 0 train, 0 collect.
"""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows, uia_nodes  # noqa: E402
from m403_scribus_minimal_red_rect_probe import detect_red  # noqa: E402
from m418_gimp_fourth_category_probe import (  # noqa: E402
    GIMP_CONSOLE, GIMP_GUI, SCRATCH, focus_fixed, kill_own,
)

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m419_gimp_calibration_selection_dose.json"
DOSES = [1, 3, 6, 10]
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]

GEN_CODE = r'''from gi.repository import Gimp, Gio, Gegl
out = r"__XCF__"
image = Gimp.Image.new(400, 300, Gimp.ImageBaseType.RGB)
bg = Gimp.Layer.new(image, "bg", 400, 300, Gimp.ImageType.RGB_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
image.insert_layer(bg, None, 0)
bg.fill(Gimp.FillType.WHITE)
layer = Gimp.Layer.new(image, "probe_red", 180, 120, Gimp.ImageType.RGB_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
image.insert_layer(layer, None, 0)
Gimp.context_set_foreground(Gegl.Color.new("#d33a3a"))
layer.fill(Gimp.FillType.FOREGROUND)
layer.set_offsets(60, 60)
ok = Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, image, Gio.File.new_for_path(out), None)
print("GEN_OK", ok)
'''

READ_CODE = r'''from gi.repository import Gimp, Gio
path = r"__XCF__"
img = Gimp.file_load(Gimp.RunMode.NONINTERACTIVE, Gio.File.new_for_path(path))
for l in img.get_layers():
    off = l.get_offsets()
    print("PROBEXY", l.get_name(), off.offset_x, off.offset_y)
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run_batch(py_path):
    cmd = [str(GIMP_CONSOLE), "-i", "-d", "-f", "--batch-interpreter=python-fu-eval",
           "-b", f"exec(open(r'{py_path}', encoding='utf-8').read())", "--quit"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return r.returncode, (r.stdout or "") + "\n" + (r.stderr or "")


def read_offsets(read_py):
    rc, out = run_batch(read_py)
    for line in out.splitlines():
        if line.startswith("PROBEXY"):
            parts = line.split()
            if len(parts) >= 4 and parts[1] == "probe_red":
                try:
                    return float(parts[2]), float(parts[3]), rc
                except Exception:
                    pass
    return None, None, rc


def wait_red(vx, vy, vw, vh, tries=12):
    red = None
    for _ in range(tries):
        shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
        red, _ = detect_red(shot)
        if red and red["area"] >= 5000:
            return red
        time.sleep(0.7)
    return red


def arrow_move(win, xcf, read_py, x_before, delta, max_attempts=3):
    """Select Move tool via pixel click, click red center, press Right/Left x abs(delta), Ctrl+S, verify offsets."""
    attempts = []
    x_after = None
    for att in range(1, max_attempts + 1):
        rr = safe_rect(win["hwnd"]) or [120, 80, 1800, 1050]
        vx, vy, vw, vh = visible_rect(rr)
        red = wait_red(vx, vy, vw, vh, 8)
        if not (red and red["area"] >= 5000):
            attempts.append({"attempt": att, "error": "red_not_detected"})
            continue
        cx = vx + red["x"] + red["w"] // 2
        cy = vy + red["y"] + red["h"] // 2
        pyautogui.click(rr[0] + 32, rr[1] + 103)
        time.sleep(0.4)
        pyautogui.click(cx, cy)
        time.sleep(0.4)
        key = "right" if delta > 0 else "left"
        for _ in range(abs(int(delta))):
            pyautogui.press(key)
            time.sleep(0.15)
        time.sleep(0.4)
        pyautogui.hotkey("ctrl", "s")
        time.sleep(1.8)
        x_after, y_after, rc = read_offsets(read_py)
        dx = round(x_after - x_before, 4) if (x_after is not None and x_before is not None) else None
        attempts.append({"attempt": att, "red": red, "click": [cx, cy], "x_after": x_after, "y_after": y_after,
                         "dx": dx, "sha": sha(xcf)[:16]})
        if dx is not None and abs(dx - delta) <= 0.01:
            return x_after, y_after, attempts
    return x_after, None, attempts


def run_dose(d):
    xcf = SCRATCH / f"m419_dose{d}.xcf"
    gen_py = SCRATCH / f"m419_gen_{d}.py"
    read_py = SCRATCH / f"m419_read_{d}.py"
    gen_py.write_text(GEN_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
    read_py.write_text(READ_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
    rc_gen, _ = run_batch(gen_py)
    x0, y0, _ = read_offsets(read_py)
    sha_before = sha(xcf)
    proc = subprocess.Popen([str(GIMP_GUI), str(xcf)])
    own_pid = proc.pid
    rec = {"dose": d, "xcf": str(xcf.relative_to(ROOT)).replace("\\", "/"), "x_before": x0, "y_before": y0,
           "dialogs": [], "window": None, "focus": {}, "render": {}, "red": None, "click": {},
           "x_after_dose": None, "dx": None, "x_after_back": None, "dx_back": None,
           "sha_before": sha_before[:16], "sha_after": None, "attempts_dose": [], "attempts_back": [],
           "remaining_pids": [], "error": None}
    try:
        t0 = time.time()
        win = None
        while time.time() - t0 < 60.0:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600
                   and ("启动" not in w["title"] and "Starting" not in w["title"])]
            if big:
                win = big[0]
                break
            time.sleep(0.6)
        if win is None:
            rec["error"] = "no_main_window"
            return rec
        time.sleep(2.5)
        pref = ("关闭", "Close", "取消", "Cancel", "确定", "OK", "跳过", "Skip")
        for _round in range(6):
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            big2 = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600
                    and ("启动" not in w["title"] and "Starting" not in w["title"])]
            if big2:
                win = big2[0]
            dlgs = [w for w in ws if w["hwnd"] != win["hwnd"] and w["area"] > 2000
                    and w["area"] < 600000 and w["rect"][2] < 900]
            if not dlgs:
                break
            dlg = dlgs[0]
            nodes, uia_err = uia_nodes(dlg["hwnd"], 3, 3.0)
            rec_d = {"window": dlg, "uia_nodes": nodes[:6], "uia_err": uia_err, "clicked": None}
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
                rec_d["clicked"] = chosen["text"]
            else:
                pyautogui.press("esc")
                rec_d["clicked"] = "esc"
            time.sleep(0.8)
            rec_d["closed"] = bool(not win32gui.IsWindow(dlg["hwnd"]))
            rec["dialogs"].append(rec_d)
        pids = {own_pid} | descendants(own_pid)
        ws = enum_windows(pids)
        big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600
               and ("启动" not in w["title"] and "Starting" not in w["title"])]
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
        rec["window"] = win
        focus = focus_fixed(win["hwnd"], 4)
        time.sleep(0.5)
        rec["focus"] = focus
        vx, vy, vw, vh = visible_rect(win["rect"])
        red = wait_red(vx, vy, vw, vh, 12)
        rec["red"] = red
        if not (red and red["area"] >= 5000):
            rec["error"] = "red_not_detected"
            return rec
        x1, y1, att1 = arrow_move(win, xcf, read_py, x0, d, 3)
        rec["x_after_dose"] = x1
        rec["dx"] = round(x1 - x0, 4) if (x1 is not None and x0 is not None) else None
        rec["attempts_dose"] = att1
        rec["sha_after"] = sha(xcf)[:16]
        if d == 1 and rec["dx"] is not None and abs(rec["dx"] - 1.0) <= 0.01:
            xb, yb, attb = arrow_move(win, xcf, read_py, x1, -1, 3)
            rec["x_after_back"] = xb
            rec["dx_back"] = round(xb - x0, 4) if (xb is not None and x0 is not None) else None
            rec["attempts_back"] = attb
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
    if not GIMP_CONSOLE.exists() or not GIMP_GUI.exists():
        raise SystemExit(f"missing gimp exe: {GIMP_CONSOLE.exists()} {GIMP_GUI.exists()}")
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
        for d in DOSES:
            r = run_dose(d)
            runs.append(r)
            print(f"[dose {d}] dx={r.get('dx')} back={r.get('x_after_back')} dx_back={r.get('dx_back')} "
                  f"red={bool(r.get('red'))} attempts_dose={len(r.get('attempts_dose', []))} "
                  f"rem={r.get('remaining_pids')} err={r.get('error')}", flush=True)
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
    red_ok = all(bool(r.get("red") and r["red"].get("area", 0) >= 5000) for r in runs)
    dose_detail = []
    for r in runs:
        d = r["dose"]
        got = r.get("dx")
        dose_detail.append({"dose": d, "expected_dx": float(d), "dx": got,
                            "ok": bool(got is not None and abs(got - d) <= 0.01)})
    doses_ok = all(x["ok"] for x in dose_detail)
    r1 = next((r for r in runs if r["dose"] == 1), None)
    selection_ok = bool(r1 and r1.get("dx") is not None and abs(r1["dx"] - 1.0) <= 0.01
                        and r1.get("dx_back") is not None and abs(r1["dx_back"]) <= 0.01)
    cleanup_ok = all(len(r["remaining_pids"]) == 0 for r in runs) and qg_ok
    if red_ok and doses_ok and selection_ok and cleanup_ok:
        verdict = "calib-ok"
    elif red_ok and selection_ok and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M419 GIMP 3 task-family calibration: Move tool pixel click + arrow keys dose-response "
                         "d in {1,3,6,10} and d=1 selection verify back to 60; headless XCF offsets verifier; "
                         "0 train/0 collect",
                 "seconds": round(time.time() - t_all, 1), "doses": DOSES},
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
