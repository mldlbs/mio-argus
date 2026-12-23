"""M505: Scribus right-region task collection (15 tasks seed55, start_x 190-232; 392x248 PNGs + target x).

Prereg: results/paper/M404_PREREG.md
Generates 30 fresh 1-page 1-red-rectangle SLAs via a single headless Scribus Scripter run, then for each task
launches Scribus GUI (QGIS minimized by title), waits for white page, focuses main window, detects red rect,
clicks it, verifies selection (Right1 +1.0 -> Left1 back), runs oracle dose=clamp(round(target-x),-15,15) 1.0
pt/key <=8 steps, saves 392x248 window screenshots per step, parses SLA page-relative x after Ctrl+S.
1 collection session, 0 training.
"""
import hashlib
import json
import random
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
from PIL import Image  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows  # noqa: E402
from m401_scribus_pixel_action_sla_link import focus_window_no_restore, detect_white_page  # noqa: E402
from m402_scribus_task_calibration import handle_dialogs  # noqa: E402
from m403_scribus_minimal_red_rect_probe import detect_red  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m505_scribus_right_collection.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint4_scribus_right_v1"
SLA_DIR = DATA_DIR / "sla"
PNG_DIR = DATA_DIR / "pngs"
MANIFEST = DATA_DIR / "manifest.json"
GEN_PY = ROOT / "artifacts/computer_use/m5v/scribus_scratch/m505_gen_slas.py"
EXE = Path(r"C:\Program Files\Scribus 1.6.6\Scribus.exe")

SEED = 55
N_TASKS = 15
K_CHOICES = [6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]
MAX_STEPS = 8
MAX_KEYS_PER_STEP = 15
STEP = 1.0
TOL = 1.0
IMG_W, IMG_H = 392, 248
OBJ_W, OBJ_H, OBJ_Y = 180, 120, 60
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]


def gen_tasks(seed, n):
    rng = random.Random(seed)
    tasks, seen = [], set()
    existing = set()
    old_man = ROOT / "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json"
    if old_man.exists():
        try:
            om = json.loads(old_man.read_text(encoding="utf-8"))
            for ot in om.get("tasks", []):
                if ot.get("start_x") is not None and ot.get("target_x") is not None:
                    existing.add((float(ot["start_x"]), float(ot["target_x"])))
        except Exception:
            pass
    attempts = 0
    while len(tasks) < n and attempts < 5000:
        attempts += 1
        start = rng.randint(190, 232)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + k
        if not (12 <= target <= 236):
            continue
        pair = (start, target)
        if pair in seen or pair in existing:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks


def generate_all_slas(tasks, sla_dir):
    sla_dir.mkdir(parents=True, exist_ok=True)
    specs = [(t["task"], t["start_x"], str(sla_dir / f"task{t['task']:02d}.sla")) for t in tasks]
    code = (
        "import scribus, sys\n"
        f"TASKS = {specs!r}\n"
        "for tid, sx, dst in TASKS:\n"
        "    try:\n"
        "        scribus.newDocument((432,648),(0,0,0,0),0,1,0,0,0,1)\n"
        "        r=scribus.createRect(float(sx), 60, 180, 120, 'probe_rect')\n"
        "        try:\n"
        "            scribus.defineColorRGB('ProbeRed', 211, 58, 58)\n"
        "            scribus.setFillColor('ProbeRed', r)\n"
        "        except Exception:\n"
        "            scribus.setFillColor('Red', r)\n"
        "        scribus.setLineColor('Black', r)\n"
        "        scribus.setLineWidth(2, r)\n"
        "        scribus.saveDocAs(dst)\n"
        "        scribus.closeDoc()\n"
        "    except Exception as e:\n"
        "        print('GEN_ERR', tid, repr(e)); sys.exit(1)\n"
        "print('GEN_ALL_OK')\n"
    )
    GEN_PY.parent.mkdir(parents=True, exist_ok=True)
    GEN_PY.write_text(code, encoding="utf-8")
    r = subprocess.run([str(EXE), "-g", "-py", str(GEN_PY)], capture_output=True, text=True, timeout=120)
    missing = [p for _, _, p in specs if not Path(p).exists()]
    if r.returncode != 0 or missing:
        raise SystemExit(f"SLA generation failed rc={r.returncode} missing={len(missing)} out={r.stdout[-300:]} err={r.stderr[-300:]}")
    return len(specs)


def page0_rel_x(path):
    root = ET.parse(path).getroot()
    doc = root.find("DOCUMENT")
    px = float(doc.find("PAGE").get("PAGEXPOS"))
    for o in doc.findall("PAGEOBJECT"):
        if o.get("OwnPage") == "0":
            return round(float(o.get("XPOS")) - px, 4)
    return None


def kill_own(own_pid):
    kill_pids = {own_pid} | descendants(own_pid)
    for pid in sorted(kill_pids, reverse=True):
        try:
            psutil.Process(pid).terminate()
        except Exception:
            pass
    time.sleep(0.5)
    for pid in sorted(kill_pids, reverse=True):
        try:
            if psutil.pid_exists(pid):
                psutil.Process(pid).kill()
        except Exception:
            pass
    time.sleep(0.3)
    return kill_pids, [pid for pid in kill_pids if psutil.pid_exists(pid)]


def run_task(spec, qg_hwnd):
    tid = spec["task"]
    start_x, target_x = float(spec["start_x"]), float(spec["target_x"])
    sla = SLA_DIR / f"task{tid:02d}.sla"
    row = {"task": tid, "start_x": start_x, "target_x": target_x,
           "sla": str(sla.relative_to(ROOT)).replace("\\", "/"),
           "reset_x": None, "reset_ok": False, "dialogs": [], "page_bbox": None, "load_seconds": None,
           "fg_ok": False, "red": None, "selection": {"attempts": 0, "selected": False},
           "steps": [], "final_x": None, "final_err": None, "success": False, "error": None,
           "remaining_pids": []}
    r0 = page0_rel_x(sla)
    row["reset_x"] = r0
    row["reset_ok"] = bool(r0 is not None and abs(r0 - start_x) <= 0.01)
    proc = subprocess.Popen([str(EXE), str(sla)])
    own_pid = proc.pid
    try:
        t0 = time.time()
        while time.time() - t0 < 15.0:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            if any(w["rect"][2] >= 900 or w["rect"][3] >= 600 for w in ws):
                break
            time.sleep(0.3)
        time.sleep(0.6)
        dialogs = handle_dialogs(own_pid)
        row["dialogs"] = [{"title": d["window"]["title"], "clicked": d.get("clicked"), "closed": d.get("closed")}
                          for d in dialogs]
        pids = {own_pid} | descendants(own_pid)
        ws = enum_windows(pids)
        big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
        if not big:
            row["error"] = "no_main_window"
            return row
        win = big[0]
        vx, vy, vw, vh = visible_rect(win["rect"])
        best, comps = None, []
        lt0 = time.time()
        while time.time() - lt0 < 20.0:
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
            best, comps = detect_white_page(shot)
            if best is not None and best["area"] >= 80000 and 0.4 <= best["aspect"] <= 1.2:
                break
            time.sleep(0.6)
        row["load_seconds"] = round(time.time() - lt0, 2)
        row["page_bbox"] = best
        if best is None:
            row["error"] = "white_page_not_found"
            return row
        focus = focus_window_no_restore(win["hwnd"], 4)
        row["fg_ok"] = bool(focus.get("fg_ok"))
        time.sleep(0.4)
        red, red_comps = None, []
        for _rtry in range(4):
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
            red, red_comps = detect_red(shot)
            if red and red["area"] >= 5000:
                break
            time.sleep(0.6)
        row["red"] = red
        if not (red and red["area"] >= 5000):
            row["error"] = "red_not_detected"
            return row
        # selection verify: click red center, Right1 +1.0, Ctrl+S; Left1 back to start, Ctrl+S
        selected = False
        for attempt in range(1, 4):
            row["selection"]["attempts"] = attempt
            if attempt > 1:
                shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
                red, _ = detect_red(shot)
                row["red"] = red
                if not (red and red["area"] >= 5000):
                    break
            cx = vx + red["x"] + red["w"] // 2
            cy = vy + red["y"] + red["h"] // 2
            pyautogui.click(cx, cy)
            time.sleep(0.4)
            pyautogui.press("right")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.0)
            r1 = page0_rel_x(sla)
            pyautogui.press("left")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.0)
            rb = page0_rel_x(sla)
            if r1 is not None and rb is not None and abs((r1 - start_x) - 1.0) <= 0.01 and abs(rb - start_x) <= 0.01:
                selected = True
                break
        row["selection"]["selected"] = selected
        if not selected:
            row["error"] = "selection_failed"
            return row
        x_cur = start_x
        for st in range(1, MAX_STEPS + 1):
            if abs(target_x - x_cur) <= TOL:
                break
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
            png = PNG_DIR / f"task{tid:02d}_step{st:02d}.png"
            shot.save(png)
            dose = int(max(-MAX_KEYS_PER_STEP, min(MAX_KEYS_PER_STEP, round(target_x - x_cur))))
            if dose == 0:
                dose = 1 if target_x > x_cur else -1
            direction = "right" if dose > 0 else "left"
            for _ in range(abs(dose)):
                pyautogui.press(direction)
                time.sleep(0.08)
            time.sleep(0.25)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.0)
            x_after = page0_rel_x(sla)
            dx = round(x_after - x_cur, 4) if x_after is not None else None
            step_row = {"step": st, "png": str(png.relative_to(ROOT)).replace("\\", "/"),
                        "x_before": x_cur, "target_x": target_x, "dose": dose, "direction": direction,
                        "x_after": x_after, "dx": dx,
                        "dx_expected": round(dose * STEP, 4),
                        "dx_ok": bool(dx is not None and abs(dx - dose * STEP) <= 0.01),
                        "err_after": round(abs(target_x - x_after), 4) if x_after is not None else None}
            row["steps"].append(step_row)
            if x_after is None:
                row["error"] = "parse_failed_after_step"
                break
            x_cur = x_after
            if abs(target_x - x_cur) <= TOL:
                break
        row["final_x"] = x_cur
        row["final_err"] = round(abs(target_x - x_cur), 4)
        row["success"] = bool(row["final_err"] <= TOL and 1 <= len(row["steps"]) <= MAX_STEPS)
    except Exception as e:
        row["error"] = repr(e)
    finally:
        kill_pids, remaining = kill_own(own_pid)
        row["remaining_pids"] = remaining
    return row


def main():
    t_all = time.time()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    tasks = gen_tasks(SEED, N_TASKS)
    n_gen = generate_all_slas(tasks, SLA_DIR)
    print(f"[gen] {n_gen} SLAs generated under {SLA_DIR}", flush=True)
    qg_hwnd = find_qgis_window()
    qg_min = False
    if qg_hwnd:
        try:
            win32gui.ShowWindow(qg_hwnd, win32con.SW_MINIMIZE)
            qg_min = True
            time.sleep(0.5)
        except Exception:
            pass
    rows = []
    leftover_all = set()
    try:
        for spec in tasks:
            r = run_task(spec, qg_hwnd)
            rows.append(r)
            leftover_all.update(r["remaining_pids"])
            print(f"[task {r['task']:02d}/15] reset={r['reset_ok']} red={bool(r['red'])} "
                  f"sel={r['selection']['selected']}({r['selection']['attempts']}) steps={len(r['steps'])} "
                  f"final={r['final_x']} err={r['final_err']} success={r['success']} error={r['error']}", flush=True)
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
    ext_ok = bool(isinstance(qg_canvas, dict) and isinstance(qg_canvas.get("extent"), list)
                  and all(abs(float(a) - float(b)) < 1e-4 for a, b in zip(qg_canvas["extent"], CANON_EXT)))
    qg_ok = bool(isinstance(qg_canvas, dict) and qg_canvas.get("ok")
                 and abs(float(qg_canvas.get("scale", 0)) - CANON_SCALE) < 0.01
                 and ext_ok and (not qg_min or qg_restored))
    # PNG checks
    pngs = sorted(PNG_DIR.glob("task*_step*.png"))
    hashes = {}
    bad_png = []
    for p in pngs:
        try:
            im = Image.open(p).convert("RGB")
            a = np.asarray(im, dtype=np.float32)
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            hashes.setdefault(h, []).append(p.name)
            if im.size != (IMG_W, IMG_H) or float(a.std()) < 1.0:
                bad_png.append(p.name)
        except Exception:
            bad_png.append(p.name)
    dup_groups = [v for v in hashes.values() if len(v) > 1]
    all_steps = [s for r in rows for s in r["steps"]]
    dx_bad = [{"task": r["task"], **s} for r in rows for s in r["steps"] if not s["dx_ok"]]
    label_mismatch = 0
    n_valid = sum(1 for r in rows if r["reset_ok"] and r["red"] and r["selection"]["selected"]
                  and r["success"] and r["error"] is None)
    cleanup_ok = len(leftover_all) == 0 and qg_ok
    if n_valid == N_TASKS and not dx_bad and not bad_png and not dup_groups and cleanup_ok:
        verdict = "collected-ok"
    elif n_valid >= 24 and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {"n_tasks": len(rows), "n_valid": n_valid, "n_steps": len(all_steps),
               "n_pngs": len(pngs), "n_unique_pngs": len(hashes), "dup_groups": len(dup_groups),
               "bad_png": len(bad_png), "dx_bad": len(dx_bad), "label_mismatch": label_mismatch,
               "resets_ok": sum(1 for r in rows if r["reset_ok"]),
               "selection_ok": sum(1 for r in rows if r["selection"]["selected"]),
               "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
               "qgis_minimized": qg_min, "qgis_restored": qg_restored,
               "verdict": verdict}
    manifest = {
        "meta": {"note": "M505 Scribus right-region dataset: 15 tasks seed55 start_x 190-232 (OOD x>203 fix route); 392x248 PNGs + "
                         "target_x; red rect x control 1.0 pt/key; SLA external verifier; oracle dose clamp "
                         "+-15; 1 collection session, 0 training",
                 "seed": SEED, "n_tasks": N_TASKS, "img_wh": [IMG_W, IMG_H], "step_pt": STEP, "tol": TOL,
                 "max_steps": MAX_STEPS, "max_keys_per_step": MAX_KEYS_PER_STEP,
                 "k_choices": K_CHOICES, "seconds": round(time.time() - t_all, 1)},
        "summary": summary,
        "tasks": rows,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok",
           "meta": {"note": "M505 Scribus right-region collection (15 tasks seed55 start_x 190-232; 392x248 PNGs + "
                            "numeric target_x; SLA XPOS verifier; 1 collection session, 0 training)",
                    "seconds": round(time.time() - t_all, 1), "manifest": str(MANIFEST.relative_to(ROOT)).replace("\\", "/"),
                    "n_sla_generated": n_gen},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
