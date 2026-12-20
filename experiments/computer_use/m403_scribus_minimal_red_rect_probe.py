"""M403: Scribus minimal single red-rectangle task document + end-to-end pixel link probe.

Prereg: results/paper/M403_PREREG.md
Clones the template SLA DOCUMENT into a minimal 1-page 1-object document whose single PAGEOBJECT is a filled
red rectangle (PCOLOR=M403Red RGB 211,58,58; 180x120 pt; page-relative x=60, y=60), launches Scribus, handles
modal dialogs, waits for white page, pixel-detects the red component, clicks its center, Right x5, Ctrl+S,
parses SLA XPOS delta (expected +5.0 pt). Probe screenshot only under scribus_scratch (not dataset).
0 training, 0 collection.
"""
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

from m365_inkscape_doc_window_probe import render_stats, visible_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import parse_sla, enum_windows, sha  # noqa: E402
from m401_scribus_pixel_action_sla_link import focus_window_no_restore, detect_white_page  # noqa: E402
from m402_scribus_task_calibration import handle_dialogs, page0_xpos  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m403_scribus_minimal_red_rect_probe.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/scribus_scratch"
TEMPLATE = Path(r"C:\Program Files\Scribus 1.6.6\share\templates\Lulu_and_Createspace_6x9_paper_book\Lulu_and_Createspace_6x9_paper_book.sla")
WORK = SCRATCH / "m403_min.sla"
SHOT = SCRATCH / "m403_probe.png"
EXE = Path(r"C:\Program Files\Scribus 1.6.6\Scribus.exe")

PAGE_X0, PAGE_Y0 = 532.0008, 20.0016
OBJ_X_PAGE, OBJ_Y_PAGE = 60.0, 60.0
OBJ_W, OBJ_H = 180.0, 120.0


def build_minimal_sla(dst, start_x=OBJ_X_PAGE, y_page=OBJ_Y_PAGE):
    """Generate a clean 1-page 1-red-rectangle SLA via Scribus headless Scripter (-g -py)."""
    gen_py = SCRATCH / "m403_gen.py"
    code = f'''import scribus, sys
try:
    scribus.newDocument((432,648),(0,0,0,0),0,1,0,0,0,1)
    r=scribus.createRect({float(start_x)}, {float(y_page)}, {int(OBJ_W)}, {int(OBJ_H)}, "probe_rect")
    try:
        scribus.defineColorRGB("ProbeRed", 211, 58, 58)
        scribus.setFillColor("ProbeRed", r)
    except Exception:
        scribus.setFillColor("Red", r)
    scribus.setLineColor("Black", r)
    scribus.setLineWidth(2, r)
    scribus.saveDocAs(r"{str(dst)}")
    scribus.closeDoc()
    print("GEN_OK")
except Exception as e:
    print("GEN_ERR", repr(e))
    sys.exit(1)
'''
    gen_py.write_text(code, encoding="utf-8")
    r = subprocess.run([str(EXE), "-g", "-py", str(gen_py)], capture_output=True, text=True, timeout=60)
    if not dst.exists():
        raise SystemExit(f"minimal SLA generation failed: rc={r.returncode} out={r.stdout[-300:]} err={r.stderr[-300:]}")
    root = ET.parse(dst).getroot()
    doc = root.find("DOCUMENT")
    page = doc.find("PAGE")
    obj = doc.find("PAGEOBJECT")
    return {"pages": len(doc.findall("PAGE")), "objects": len(doc.findall("PAGEOBJECT")),
            "page_pos": [float(page.get("PAGEXPOS")), float(page.get("PAGEYPOS"))],
            "obj_pos": [float(obj.get("XPOS")), float(obj.get("YPOS"))],
            "obj_wh": [float(obj.get("WIDTH")), float(obj.get("HEIGHT"))],
            "pcolor": obj.get("PCOLOR"), "ptype": obj.get("PTYPE")}


def page0_rel_x(path):
    root = ET.parse(path).getroot()
    doc = root.find("DOCUMENT")
    px = float(doc.find("PAGE").get("PAGEXPOS"))
    for o in doc.findall("PAGEOBJECT"):
        if o.get("OwnPage") == "0":
            return round(float(o.get("XPOS")) - px, 4)
    return None


def detect_red(shot_rgb):
    a = np.asarray(shot_rgb).astype(np.int16)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    mask = ((R >= 150) & ((R - G) >= 60) & ((R - B) >= 60)).astype(np.uint8)
    n, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
    comps = []
    for i in range(1, n):
        x, y, w, h, area = [int(v) for v in stats[i]]
        if area < 500:
            continue
        comps.append({"x": x, "y": y, "w": w, "h": h, "area": area,
                      "cx": round(float(centroids[i][0]), 1), "cy": round(float(centroids[i][1]), 1)})
    comps.sort(key=lambda c: -c["area"])
    return (comps[0] if comps else None), comps[:5]


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not TEMPLATE.exists() or not EXE.exists():
        raise SystemExit(f"missing template/exe: {TEMPLATE.exists()} {EXE.exists()}")
    doc_info = build_minimal_sla(WORK, OBJ_X_PAGE, OBJ_Y_PAGE)
    x_before = page0_rel_x(WORK)
    sha_before = sha(WORK)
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
    print(f"[launch] scribus pid={own_pid} sla={WORK} doc={doc_info}", flush=True)
    dialogs = []
    win = None
    focus_info = {}
    render = {}
    page_info = {}
    red_info = {}
    click_info = {}
    dx = None
    x_after = None
    sha_after = None
    sla_after = None
    error = None
    try:
        t0 = time.time()
        while time.time() - t0 < 20.0:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            if any(w["rect"][2] >= 900 or w["rect"][3] >= 600 for w in ws):
                break
            time.sleep(0.4)
        time.sleep(0.8)
        dialogs = handle_dialogs(own_pid)
        pids = {own_pid} | descendants(own_pid)
        ws = enum_windows(pids)
        big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
        if not big:
            error = "no_main_window"
        else:
            win = big[0]
            vx, vy, vw, vh = visible_rect(win["rect"])
            best, comps = None, []
            lt0 = time.time()
            while time.time() - lt0 < 30.0:
                shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
                best, comps = detect_white_page(shot)
                if best is not None and best["area"] >= 80000 and 0.4 <= best["aspect"] <= 1.2:
                    break
                time.sleep(0.8)
            load_s = round(time.time() - lt0, 2)
            page_info = {"bbox": best, "comps": comps[:3], "load_seconds": load_s}
            focus_info = focus_window_no_restore(win["hwnd"], 4)
            time.sleep(0.5)
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
            shot.save(SHOT)
            render = render_stats(win["rect"])
            red, red_comps = detect_red(shot)
            red_info = {"component": red, "comps": red_comps, "shot_size": [vw, vh]}
            if red is not None:
                cx = vx + red["x"] + red["w"] // 2
                cy = vy + red["y"] + red["h"] // 2
                pyautogui.click(cx, cy)
                time.sleep(0.5)
                click_info = {"click": [cx, cy], "fg_ok": bool(int(win32gui.GetForegroundWindow()) == win["hwnd"])}
                for _ in range(5):
                    pyautogui.press("right")
                    time.sleep(0.12)
                time.sleep(0.3)
                pyautogui.hotkey("ctrl", "s")
                time.sleep(1.1)
                x_after = page0_rel_x(WORK)
                dx = round(x_after - x_before, 4) if (x_after is not None and x_before is not None) else None
                sha_after = sha(WORK)[:16]
                sla_after = parse_sla(WORK)
    except Exception as e:
        error = repr(e)
    finally:
        kill_pids = {own_pid} | descendants(own_pid)
        for pid in sorted(kill_pids, reverse=True):
            try:
                psutil.Process(pid).terminate()
            except Exception:
                pass
        time.sleep(0.7)
        for pid in sorted(kill_pids, reverse=True):
            try:
                if psutil.pid_exists(pid):
                    psutil.Process(pid).kill()
            except Exception:
                pass
        time.sleep(0.4)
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
    qg_ok = bool(isinstance(qg_canvas, dict) and qg_canvas.get("ok")
                 and abs(float(qg_canvas.get("scale", 0)) - 318059.1985124024) < 0.01
                 and (not qg_min or qg_restored))
    if sha_after is None:
        sha_after = sha(WORK)[:16]
        sla_after = parse_sla(WORK)
    dialogs_ok = all(x.get("closed") for x in dialogs)
    page_ok = bool(page_info.get("bbox") and page_info["bbox"]["area"] >= 80000)
    red_ok = bool(red_info.get("component") and red_info["component"]["area"] >= 5000)
    move_ok = bool(dx is not None and abs(dx - 5.0) <= 0.01)
    cleanup_ok = len(remaining) == 0 and qg_ok
    if error is None and dialogs_ok and page_ok and red_ok and move_ok and cleanup_ok:
        verdict = "probe-ok"
    elif win is not None and page_ok and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M403 Scribus minimal single red-rectangle task document + end-to-end pixel link probe "
                         "(clone template DOCUMENT -> 1 page + 1 filled red rect; detect red component, click, "
                         "Right x5, Ctrl+S, parse SLA XPOS; 0 train/0 collect)",
                 "seconds": round(time.time() - t_all, 1),
                 "work_sla": str(WORK.relative_to(ROOT)).replace("\\", "/"),
                 "probe_shot": str(SHOT.relative_to(ROOT)).replace("\\", "/")},
        "doc": doc_info,
        "dialogs": [{"title": d["window"]["title"], "clicked": d.get("clicked"), "closed": d.get("closed")}
                    for d in dialogs],
        "window": win,
        "focus": focus_info,
        "render": render,
        "page": page_info,
        "red": red_info,
        "click": click_info,
        "x_before": x_before,
        "x_after": x_after,
        "dx": dx,
        "sha_before": sha_before[:16],
        "sha_after": sha_after[:16],
        "sla_before": sla_before,
        "sla_after": sla_after,
        "qgis_minimized": qg_min,
        "qgis_restored": qg_restored,
        "qgis_canvas": qg_canvas,
        "cleanup": {"killed_pids": sorted(kill_pids), "remaining_pids": remaining},
        "checks": {"dialogs_ok": dialogs_ok, "page_ok": page_ok, "red_ok": red_ok,
                   "move_ok": move_ok, "cleanup_ok": cleanup_ok, "error": error},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[dialogs]", json.dumps(res["dialogs"], ensure_ascii=False), flush=True)
    print("[focus]", json.dumps(focus_info), "fg_ok", focus_info.get("fg_ok"), flush=True)
    print("[render]", json.dumps(render), flush=True)
    print("[page]", json.dumps(page_info)[:400], flush=True)
    print("[red]", json.dumps(red_info)[:400], flush=True)
    print("[click]", json.dumps(click_info), flush=True)
    print("[sla] x_before", x_before, "x_after", x_after, "dx", dx, "sha", sha_before[:16], sha_after, flush=True)
    print("[qgis]", qg_min, qg_restored, json.dumps(qg_canvas)[:160], flush=True)
    print("[cleanup] remaining=", remaining, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
