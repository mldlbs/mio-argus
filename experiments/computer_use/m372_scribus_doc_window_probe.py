"""M372: M5-V diversity candidate 2 - Scribus DTP document window calibration probe (0 training, 0 collection).

Prereg: results/paper/M372_PREREG.md
Copies installed template SLA to scratch, launches Scribus with the copy (QGIS minimized during probe,
restored after), finds windows for own pid/children, moves on-screen if small/offscreen, captures render
stats + UIA 2-level names, parses SLA XML, kills only own pid/children, verifies template unchanged.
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

import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

from m365_inkscape_doc_window_probe import render_stats, visible_rect, safe_rect, walk_named  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402

OUT = ROOT / "results/computer_use/m372_scribus_doc_window_probe.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/scribus_scratch"
TEMPLATE = Path(r"C:\Program Files\Scribus 1.6.6\share\templates\Lulu_and_Createspace_6x9_paper_book\Lulu_and_Createspace_6x9_paper_book.sla")
WORK = SCRATCH / "m372_probe.sla"
EXE = Path(r"C:\Program Files\Scribus 1.6.6\Scribus.exe")
QGIS_PID = 7508
SCREEN_W, SCREEN_H = 2560, 1440


def sha(path):
    h = hashlib.sha256()
    h.update(Path(path).read_bytes())
    return h.hexdigest()


def parse_sla(path):
    try:
        tree = ET.parse(path)
        root = tree.getroot()
        tags = {}
        pages = 0
        objs = 0
        for el in root.iter():
            t = el.tag.split("}")[-1]
            tags[t] = tags.get(t, 0) + 1
            if t == "PAGE":
                pages += 1
            if t in ("PAGEOBJECT", "MASTEROBJECT"):
                objs += 1
        return {"ok": True, "root": root.tag, "pages": pages, "objects": objs,
                "top_tags": sorted(tags.items(), key=lambda kv: -kv[1])[:8],
                "size": path.stat().st_size}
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


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not TEMPLATE.exists():
        raise SystemExit(f"missing template: {TEMPLATE}")
    if not EXE.exists():
        raise SystemExit(f"missing scribus exe: {EXE}")
    base_sha = sha(TEMPLATE)
    base_size = TEMPLATE.stat().st_size
    base_parse = parse_sla(TEMPLATE)
    shutil.copy2(TEMPLATE, WORK)
    print(f"[template] size={base_size} parse={json.dumps(base_parse)[:200]}", flush=True)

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
    moved = False
    move_err = None
    render = {"error": "no_window"}
    uia = {}
    windows_all = []
    sla_after = None
    try:
        t0 = time.time()
        main_win = None
        while time.time() - t0 < 20.0:
            pids = {own_pid} | descendants(own_pid)
            windows_all = enum_windows(pids)
            cand = [w for w in windows_all
                    if w["rect"][2] >= 250 and w["rect"][3] >= 150
                    and ("m372_probe" in w["title"] or w["rect"][2] >= 900 or w["rect"][3] >= 600)]
            if cand:
                main_win = cand[0]
                break
            time.sleep(0.5)
        time.sleep(1.2)
        pids = {own_pid} | descendants(own_pid)
        windows_all = enum_windows(pids)
        big = [w for w in windows_all if w["rect"][2] >= 250 and w["rect"][3] >= 150]
        if main_win is not None:
            win = main_win
        elif big:
            win = big[0]
        if win:
            vr = visible_rect(win["rect"])
            if vr[2] < 800 or vr[3] < 500 or win["rect"][0] < 0 or win["rect"][1] < 0:
                try:
                    win32gui.ShowWindow(win["hwnd"], win32con.SW_RESTORE)
                    win32gui.MoveWindow(win["hwnd"], 80, 80, 1200, 800, True)
                    time.sleep(0.6)
                    try:
                        win32gui.SetForegroundWindow(win["hwnd"])
                    except Exception:
                        pass
                    time.sleep(0.8)
                    nr = safe_rect(win["hwnd"])
                    if nr:
                        win["rect"] = nr
                    moved = True
                except Exception as e:
                    move_err = repr(e)
            time.sleep(0.5)
            # re-enumerate in case a modal/child window appeared
            pids = {own_pid} | descendants(own_pid)
            windows_all = enum_windows(pids)
            rr = safe_rect(win["hwnd"])
            if rr:
                win["rect"] = rr
            render = render_stats(win["rect"])
            n_named, named, total, uia_err = walk_named(win["hwnd"])
            uia = {"named_count": n_named, "named_sample": named, "total_children": total, "error": uia_err}
            sla_after = parse_sla(WORK)
    except Exception as e:
        move_err = (move_err or "") + " | main_exc=" + repr(e)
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
    template_unchanged = (sha(TEMPLATE) == base_sha)
    vr = render.get("visible_rect", [0, 0, 0, 0]) if isinstance(render, dict) else [0, 0, 0, 0]
    sla_ok = bool(isinstance(sla_after, dict) and sla_after.get("ok"))
    ok = (win is not None and vr[2] >= 800 and vr[3] >= 500 and render.get("std_gray", 0) >= 5
          and render.get("quantized_unique_colors", 0) >= 20 and sla_ok and len(remaining) == 0
          and template_unchanged and (not qg_min or qg_restored))
    partial = bool(render.get("std_gray", 0) >= 5 and render.get("quantized_unique_colors", 0) >= 20)
    verdict = "doc-window-ok" if ok else ("partial" if partial else "fail")
    res = {
        "status": "ok",
        "meta": {"note": "M372 Scribus DTP document window calibration probe; 0 training, 0 collection; "
                         "blocking-instrument for M5-V diversity candidate 2",
                 "seconds": round(time.time() - t_all, 1), "exe": str(EXE),
                 "template_size": base_size, "template_parse": base_parse},
        "window": win,
        "windows_seen": windows_all[:8],
        "moved_onscreen": moved,
        "move_error": move_err,
        "render": render,
        "uia": uia,
        "sla_after": sla_after,
        "template_unchanged": template_unchanged,
        "qgis_minimized": qg_min,
        "qgis_restored": qg_restored,
        "cleanup": {"killed_pids": sorted(kill_pids), "remaining_pids": remaining},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[window]", json.dumps(win, ensure_ascii=False), flush=True)
    print("[windows]", json.dumps([(w["title"][:50], w["rect"]) for w in windows_all[:5]], ensure_ascii=False), flush=True)
    print("[render]", json.dumps(render), flush=True)
    print("[sla_after]", json.dumps(sla_after)[:220], flush=True)
    print("[cleanup] remaining=", remaining, "template_unchanged=", template_unchanged, flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
