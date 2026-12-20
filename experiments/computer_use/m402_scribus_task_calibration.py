"""M402: Scribus DTP task-family calibration (selection verify + dose-response d in {1,3,6,10}).

Prereg: results/paper/M402_PREREG.md
For each dose d: fresh template SLA copy in scribus_scratch; launch Scribus (QGIS minimized by title); handle
modal dialogs via UIA button preference 确认/确定 before 关闭/取消; wait for white page bbox; focus main window
with focus_window_no_restore; click page0 object center (0.525,0.5); Right x d; Ctrl+S; parse SLA
PAGEOBJECT[OwnPage=0] XPOS delta (expected d * 1.0 pt). For d=1 also verify selection: Right1 -> +1.0 pt then
Left1 -> back to start. Kills only own pid/children; restores QGIS and verifies canonical via bridge.
0 training, 0 collection.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import parse_sla, enum_windows, uia_nodes, sha  # noqa: E402
from m401_scribus_pixel_action_sla_link import focus_window_no_restore, detect_white_page, sla_objects  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m402_scribus_calibration_selection_dose.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/scribus_scratch"
TEMPLATE = Path(r"C:\Program Files\Scribus 1.6.6\share\templates\Lulu_and_Createspace_6x9_paper_book\Lulu_and_Createspace_6x9_paper_book.sla")
EXE = Path(r"C:\Program Files\Scribus 1.6.6\Scribus.exe")
DOSES = [1, 3, 6, 10]
PREF = ("确认", "确定", "OK", "替换", "全部替换", "忽略", "是", "Yes", "关闭", "取消", "Close", "Cancel")


def page0_xpos(path):
    objs = sla_objects(path)
    for o in objs:
        if o.get("OwnPage") == "0":
            try:
                return float(o["XPOS"])
            except Exception:
                return None
    return None


def handle_dialogs(own_pid, rounds=10):
    handled = []
    for _ in range(rounds):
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
        chosen = None
        for key in PREF:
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
            try:
                win32gui.SetForegroundWindow(dlg["hwnd"])
            except Exception:
                pass
            pyautogui.click((bx1 + bx2) // 2, (by1 + by2) // 2)
            time.sleep(0.9)
            rec["clicked"] = chosen["text"]
            rec["closed"] = bool(not win32gui.IsWindow(dlg["hwnd"]))
        handled.append(rec)
        time.sleep(0.4)
    return handled


def run_dose(d, qg_hwnd):
    work = SCRATCH / f"m402_dose{d}.sla"
    shutil.copy2(TEMPLATE, work)
    x0 = page0_xpos(work)
    sha_before = sha(work)
    sla_before = parse_sla(work)
    proc = subprocess.Popen([str(EXE), str(work)])
    own_pid = proc.pid
    rec = {"dose": d, "work_sla": str(work.relative_to(ROOT)).replace("\\", "/"),
           "start_xpos": x0, "dialogs": [], "page": None, "focus": {}, "render": {},
           "click": {}, "dx": None, "back_xpos": None, "dx_back": None,
           "sha_before": sha_before[:16], "sha_after": None, "remaining_pids": [], "error": None}
    try:
        t0 = time.time()
        while time.time() - t0 < 20.0:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            if any(w["rect"][2] >= 900 or w["rect"][3] >= 600 for w in ws):
                break
            time.sleep(0.4)
        time.sleep(0.8)
        rec["dialogs"] = handle_dialogs(own_pid)
        pids = {own_pid} | descendants(own_pid)
        ws = enum_windows(pids)
        big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
        if not big:
            rec["error"] = "no_main_window"
            return rec
        win = big[0]
        vx, vy, vw, vh = visible_rect(win["rect"])
        best, comps, load_s = None, [], 0.0
        lt0 = time.time()
        while time.time() - lt0 < 45.0:
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
            best, comps = detect_white_page(shot)
            if best is not None and best["area"] >= 80000 and 0.4 <= best["aspect"] <= 1.2:
                break
            time.sleep(0.8)
        load_s = round(time.time() - lt0, 2)
        rec["page"] = {"bbox": best, "load_seconds": load_s, "comps": comps[:3]}
        rec["focus"] = focus_window_no_restore(win["hwnd"], 4)
        time.sleep(0.5)
        rec["render"] = render_stats(win["rect"])
        if best is None:
            rec["error"] = "white_page_not_found"
            return rec
        px = vx + best["x"] + int(0.525 * best["w"])
        py = vy + best["y"] + int(0.5 * best["h"])
        pyautogui.click(px, py)
        time.sleep(0.5)
        rec["click"] = {"click": [px, py], "fg_ok": bool(int(win32gui.GetForegroundWindow()) == win["hwnd"])}
        for _ in range(d):
            pyautogui.press("right")
            time.sleep(0.12)
        time.sleep(0.3)
        pyautogui.hotkey("ctrl", "s")
        time.sleep(1.1)
        x1 = page0_xpos(work)
        rec["end_xpos"] = x1
        rec["dx"] = round(x1 - x0, 4) if (x1 is not None and x0 is not None) else None
        rec["sha_after"] = sha(work)[:16]
        if d == 1:
            # selection verify: Left x1 -> back to start
            pyautogui.press("left")
            time.sleep(0.3)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.1)
            xb = page0_xpos(work)
            rec["back_xpos"] = xb
            rec["dx_back"] = round(xb - x0, 4) if (xb is not None and x0 is not None) else None
            rec["sha_after_back"] = sha(work)[:16]
    except Exception as e:
        rec["error"] = repr(e)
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
    rec["remaining_pids"] = [pid for pid in kill_pids if psutil.pid_exists(pid)]
    return rec


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not TEMPLATE.exists() or not EXE.exists():
        raise SystemExit(f"missing template/exe: {TEMPLATE.exists()} {EXE.exists()}")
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
            r = run_dose(d, qg_hwnd)
            runs.append(r)
            print(f"[dose {d}] dx={r['dx']} back={r.get('back_xpos')} dx_back={r.get('dx_back')} "
                  f"dialogs={[x.get('clicked') for x in r['dialogs']]} page={bool(r['page'] and r['page']['bbox'])} "
                  f"fg_ok={r['focus'].get('fg_ok')} rem={r['remaining_pids']} err={r['error']}", flush=True)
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
        qg_canvas = call({"op": "canvas"}, timeout=5)
    except Exception as e:
        qg_canvas = {"error": repr(e)}
    qg_ok = bool(isinstance(qg_canvas, dict) and qg_canvas.get("ok")
                 and abs(float(qg_canvas.get("scale", 0)) - 318059.1985124024) < 0.01
                 and (not qg_min or qg_restored))
    dialogs_ok = all((not r["dialogs"]) or all(x.get("closed") for x in r["dialogs"]) for r in runs)
    pages_ok = all(bool(r["page"] and r["page"].get("bbox")) for r in runs)
    selection_ok = False
    r1 = next((r for r in runs if r["dose"] == 1), None)
    if r1 and r1.get("dx") is not None and r1.get("dx_back") is not None:
        selection_ok = bool(abs(r1["dx"] - 1.0) <= 0.01 and abs(r1["dx_back"]) <= 0.01)
    dose_detail = []
    for r in runs:
        exp = r["dose"] * 1.0
        got = r.get("dx")
        dose_detail.append({"dose": r["dose"], "expected_dx": exp, "dx": got,
                            "ok": bool(got is not None and abs(got - exp) <= 0.01)})
    doses_ok = all(x["ok"] for x in dose_detail)
    cleanup_ok = all(len(r["remaining_pids"]) == 0 for r in runs) and qg_ok
    if dialogs_ok and pages_ok and selection_ok and doses_ok and cleanup_ok:
        verdict = "calib-ok"
    elif selection_ok and pages_ok and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M402 Scribus DTP task-family calibration: selection verify (Right1 +1.0pt, Left1 back) "
                         "and dose-response d in {1,3,6,10} from fresh template copies; SLA XPOS external "
                         "verifier; 0 train/0 collect",
                 "seconds": round(time.time() - t_all, 1), "doses": DOSES},
        "dose_detail": dose_detail,
        "selection_ok": selection_ok,
        "doses_ok": doses_ok,
        "dialogs_ok": dialogs_ok,
        "pages_ok": pages_ok,
        "cleanup_ok": cleanup_ok,
        "qgis_minimized": qg_min,
        "qgis_restored": qg_restored,
        "qgis_canvas": qg_canvas,
        "runs": runs,
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[dose_detail]", json.dumps(dose_detail), flush=True)
    print("[checks]", json.dumps({"selection_ok": selection_ok, "doses_ok": doses_ok,
                                  "dialogs_ok": dialogs_ok, "pages_ok": pages_ok, "cleanup_ok": cleanup_ok,
                                  "qgis_ok": qg_ok}), flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
