"""M587: H' Phase-1 Task A collection for Scribus v1 COLOR-DIVERSE pilot (20 tasks seed63; 5 palette colors) capturing 5 frame types:
pre.png, target_template.png, stepXX_post.png, noop_01.png, undo.png. Prereg: results/paper/M587_PREREG.md.
1 collection session, 0 training. Generic pixel stats only for calibration; no per-app oracle in feedback loop.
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
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows  # noqa: E402
from m401_scribus_pixel_action_sla_link import focus_window_no_restore, detect_white_page  # noqa: E402
from m402_scribus_task_calibration import handle_dialogs  # noqa: E402

PALETTE = ["#d33a3a", "#3366cc", "#2e8b57", "#e07b00", "#8e44ad"]  # red, blue, green, orange, purple


def hex_to_rgb(h):
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def color_for_task(tid):
    return PALETTE[(int(tid) - 1) % len(PALETTE)]


def detect_saturated(shot_rgb):
    """Hue-agnostic saturated component detector (M550 logic: HSV S>70 & V>70, area>=500)."""
    a = np.asarray(shot_rgb).astype(np.uint8)
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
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

from m404_scribus_v1_collection import page0_rel_x, kill_own  # noqa: E402
from m544_phase1_collect_prep import APPS, gen_tasks  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m587_scribus_colordiverse_collection.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/scribus_v1_colordiverse_seed63"
PNG_DIR = DATA_DIR / "pngs"
SLA_DIR = ROOT / "artifacts/computer_use/m5v/scribus_scratch/m587_colordiverse_sla"
TPL_SLA_DIR = SLA_DIR / "target"
GEN_PY = ROOT / "artifacts/computer_use/m5v/scribus_scratch/m587_colordiverse_gen_slas.py"
EXE = Path(r"C:\Program Files\Scribus 1.6.6\Scribus.exe")
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
MAX_STEPS = 8
MAX_KEYS_PER_STEP = 15
STEP = 1.0
TOL = 1.0
IMG_W, IMG_H = 392, 248
SEED = 63
N_TASKS = 20


def gen_slas(tasks, sla_dir, use_target=False):
    sla_dir.mkdir(parents=True, exist_ok=True)
    specs = []
    for t in tasks:
        x = t["target_x"] if use_target else t["start_x"]
        cr, cg, cb = hex_to_rgb(color_for_task(t["task"]))
        specs.append((t["task"], float(x), cr, cg, cb, str(sla_dir / f"task{t['task']:02d}.sla")))
    code = (
        "import scribus, sys\n"
        f"TASKS = {specs!r}\n"
        "for tid, sx, cr, cg, cb, dst in TASKS:\n"
        "    try:\n"
        "        scribus.newDocument((432,648),(0,0,0,0),0,1,0,0,0,1)\n"
        "        r=scribus.createRect(float(sx), 60, 180, 120, 'probe_rect')\n"
        "        try:\n"
        "            scribus.defineColorRGB('ProbeColor', cr, cg, cb)\n"
        "            scribus.setFillColor('ProbeColor', r)\n"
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


def cap_png(path, win):
    vx, vy, vw, vh = visible_rect(win["rect"])
    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    shot.save(path)
    return path


def open_sla(sla, own_timeout=15.0, load_timeout=20.0):
    proc = subprocess.Popen([str(EXE), str(sla)])
    own_pid = proc.pid
    try:
        t0 = time.time()
        while time.time() - t0 < own_timeout:
            pids = {own_pid} | descendants(own_pid)
            ws = enum_windows(pids)
            if any(w["rect"][2] >= 900 or w["rect"][3] >= 600 for w in ws):
                break
            time.sleep(0.3)
        time.sleep(0.6)
        handle_dialogs(own_pid)
        pids = {own_pid} | descendants(own_pid)
        ws = enum_windows(pids)
        big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
        if not big:
            return None, own_pid, "no_main_window"
        win = big[0]
        vx, vy, vw, vh = visible_rect(win["rect"])
        best = None
        lt0 = time.time()
        while time.time() - lt0 < load_timeout:
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
            best, _ = detect_white_page(shot)
            if best is not None and best["area"] >= 80000 and 0.4 <= best["aspect"] <= 1.2:
                break
            time.sleep(0.6)
        if best is None:
            return None, own_pid, "white_page_not_found"
        focus = focus_window_no_restore(win["hwnd"], 4)
        time.sleep(0.4)
        red = None
        for _ in range(4):
            shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
            red, _ = detect_saturated(shot)
            if red and red["area"] >= 5000:
                break
            time.sleep(0.6)
        if not (red and red["area"] >= 5000):
            return None, own_pid, "red_not_detected"
        win["_red"] = red
        win["_focus"] = focus
        return win, own_pid, None
    except Exception as e:
        return None, own_pid, repr(e)


def capture_target_template(task):
    tid = task["task"]
    tpl_sla = TPL_SLA_DIR / f"task{tid:02d}.sla"
    path = PNG_DIR / f"task{tid:02d}_target_template.png"
    win, own_pid, err = open_sla(tpl_sla)
    try:
        if err:
            return {"ok": False, "error": err, "path": None}
        cap_png(path, win)
        return {"ok": True, "error": None, "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                "red_area": win["_red"]["area"]}
    finally:
        _, remaining = kill_own(own_pid)
        time.sleep(0.2)


def collect_task(task):
    tid = task["task"]
    start_x, target_x = float(task["start_x"]), float(task["target_x"])
    sla = SLA_DIR / f"task{tid:02d}.sla"
    row = {"task": tid, "start_x": start_x, "target_x": target_x,
           "reset_ok": False, "selection": {"attempts": 0, "selected": False},
           "steps": [], "pre_png": None, "target_template_png": None,
           "noop_png": None, "undo_png": None, "final_x": None, "undo_x": None,
           "success": False, "error": None, "remaining_pids": []}
    r0 = page0_rel_x(sla)
    row["reset_ok"] = bool(r0 is not None and abs(r0 - start_x) <= 0.01)
    win, own_pid, err = open_sla(sla)
    if err:
        row["error"] = err
        _, rem = kill_own(own_pid)
        row["remaining_pids"] = rem
        return row
    try:
        # selection verify: click red center, Right1 +1.0 -> ctrl+s, Left1 back -> ctrl+s
        red = win["_red"]
        vx, vy, vw, vh = visible_rect(win["rect"])
        selected = False
        for attempt in range(1, 4):
            row["selection"]["attempts"] = attempt
            if attempt > 1:
                shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
                red, _ = detect_saturated(shot)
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
        # pre frame
        pre = PNG_DIR / f"task{tid:02d}_pre.png"
        cap_png(pre, win)
        row["pre_png"] = str(pre.relative_to(ROOT)).replace("\\", "/")
        x_cur = start_x
        last_dir = "right"
        last_post = None
        for st in range(1, MAX_STEPS + 1):
            if abs(target_x - x_cur) <= TOL:
                break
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
            post = PNG_DIR / f"task{tid:02d}_step{st:02d}_post.png"
            cap_png(post, win)
            step_row = {"step": st, "post_png": str(post.relative_to(ROOT)).replace("\\", "/"),
                        "x_before": x_cur, "x_after": x_after, "dose": dose, "direction": direction,
                        "dx": round(x_after - x_cur, 4) if x_after is not None else None}
            row["steps"].append(step_row)
            last_dir = direction
            last_post = post
            if x_after is None:
                row["error"] = "parse_failed_after_step"
                break
            x_cur = x_after
            if abs(target_x - x_cur) <= TOL:
                break
        row["final_x"] = x_cur
        # no-op control: wait without action and re-capture same state
        time.sleep(0.8)
        noop = PNG_DIR / f"task{tid:02d}_noop_01.png"
        cap_png(noop, win)
        row["noop_png"] = str(noop.relative_to(ROOT)).replace("\\", "/")
        # undo: press opposite of last direction by 1 key
        opp = "left" if last_dir == "right" else "right"
        pyautogui.press(opp)
        time.sleep(0.25)
        pyautogui.hotkey("ctrl", "s")
        time.sleep(1.0)
        x_undo = page0_rel_x(sla)
        row["undo_x"] = x_undo
        undo = PNG_DIR / f"task{tid:02d}_undo.png"
        cap_png(undo, win)
        row["undo_png"] = str(undo.relative_to(ROOT)).replace("\\", "/")
        row["undo_dx"] = round(x_undo - x_cur, 4) if x_undo is not None else None
        row["last_post_png"] = str(last_post.relative_to(ROOT)).replace("\\", "/") if last_post else None
        row["success"] = bool(row["final_x"] is not None and abs(target_x - row["final_x"]) <= TOL
                              and 1 <= len(row["steps"]) <= MAX_STEPS)
        if row["error"] is None and not row["success"]:
            row["error"] = "final_not_reached"
    except Exception as e:
        row["error"] = repr(e)
    finally:
        _, rem = kill_own(own_pid)
        row["remaining_pids"] = rem
    return row


def generic_center(path):
    img = cv2.imread(str(path))
    if img is None:
        return None
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None
    k = int(np.argmax(stats[1:, cv2.CC_STAT_AREA])) + 1
    if int(stats[k, cv2.CC_STAT_AREA]) < 20:
        return None
    return float(cents[k][0] / img.shape[1])


def gdiff(a, b):
    ia = cv2.imread(str(a))
    ib = cv2.imread(str(b))
    if ia is None or ib is None or ia.shape != ib.shape:
        return None
    return round(float(np.abs(ia.astype(np.float32) - ib.astype(np.float32)).mean()), 3)


def main():
    t_all = time.time()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    app = [a for a in APPS if a["name"] == "scribus_v1"][0]
    tasks = gen_tasks(app, SEED, N_TASKS)
    n_sla = gen_slas(tasks, SLA_DIR, use_target=False)
    n_tpl = gen_slas(tasks, TPL_SLA_DIR, use_target=True)
    print(f"[gen] tasks={len(tasks)} slas={n_sla} tpl_slas={n_tpl}", flush=True)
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
    qg_restored = False
    try:
        for task in tasks:
            r = collect_task(task)
            tpl = capture_target_template(task)
            r["target_template"] = tpl
            r["target_template_png"] = tpl.get("path")
            rows.append(r)
            leftover_all.update(r.get("remaining_pids", []))
            print(f"[task {r['task']:02d}/{N_TASKS}] reset={r['reset_ok']} sel={r['selection']['selected']} "
                  f"steps={len(r['steps'])} final={r['final_x']} target={r['target_x']} undo_x={r['undo_x']} "
                  f"success={r['success']} tpl_ok={tpl['ok']} error={r['error']}", flush=True)
    finally:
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
    # restore/verify QGIS canonical
    qg_canvas = None
    try:
        sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
        from client import call
        call({"op": "win", "maximize": True}, timeout=5)
        call({"op": "set_extent", "box": CANON_EXT}, timeout=5)
        time.sleep(0.6)
        qg_canvas = call({"op": "canvas"}, timeout=5)
    except Exception as e:
        qg_canvas = {"error": repr(e)}
    ext_ok = bool(isinstance(qg_canvas, dict) and isinstance(qg_canvas.get("extent"), list)
                  and all(abs(float(a) - float(b)) < 1e-4 for a, b in zip(qg_canvas["extent"], CANON_EXT)))
    qg_ok = bool(isinstance(qg_canvas, dict) and qg_canvas.get("ok")
                 and abs(float(qg_canvas.get("scale", 0)) - CANON_SCALE) < 0.01 and ext_ok
                 and (not qg_min or qg_restored))
    # PNG checks
    pngs = sorted(PNG_DIR.glob("task*.png"))
    hashes = {}
    bad_png = []
    for p in pngs:
        try:
            im = cv2.imread(str(p))
            if im is None or im.shape[1] != IMG_W or im.shape[0] != IMG_H or float(im.std()) < 1.0:
                bad_png.append(p.name)
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            hashes.setdefault(h, []).append(p.name)
        except Exception:
            bad_png.append(p.name)
    dup_groups = [v for v in hashes.values() if len(v) > 1]
    # generic calibration stats
    centers_pre, centers_final, centers_tpl = [], [], []
    success_tol = []
    noop_diffs = []
    changed_diffs = []
    undo_diffs = []
    for r in rows:
        if not r.get("success"):
            continue
        pre = ROOT / r["pre_png"] if r["pre_png"] else None
        tplp = ROOT / r["target_template_png"] if r.get("target_template_png") else None
        lastp = ROOT / r["last_post_png"] if r.get("last_post_png") else None
        cpre = generic_center(pre) if pre and pre.exists() else None
        cfin = generic_center(lastp) if lastp and lastp.exists() else None
        ctpl = generic_center(tplp) if tplp and tplp.exists() else None
        centers_pre.append(cpre)
        centers_final.append(cfin)
        centers_tpl.append(ctpl)
        if cfin is not None and ctpl is not None:
            success_tol.append({"task": r["task"], "c_final": round(cfin, 4), "c_target": round(ctpl, 4),
                                "abs_diff": round(abs(cfin - ctpl), 4),
                                "success_tol002": bool(abs(cfin - ctpl) <= 0.02)})
            if r.get("noop_png") and lastp and lastp.exists():
                nd = gdiff(lastp, ROOT / r["noop_png"])
                if nd is not None:
                    noop_diffs.append(nd)
            if r.get("undo_png") and lastp and lastp.exists():
                ud = gdiff(lastp, ROOT / r["undo_png"])
                if ud is not None:
                    undo_diffs.append(ud)
        step_posts = [ROOT / s["post_png"] for s in r["steps"] if s.get("post_png")]
        for a, b in zip(step_posts, step_posts[1:]):
            d = gdiff(a, b)
            if d is not None:
                changed_diffs.append(d)
    # wrong-template FPR: pair final_i with template_{i+1}
    wrong_n = 0
    wrong_fp = 0
    for i in range(len(success_tol)):
        j = (i + 1) % len(success_tol)
        c1 = success_tol[i]["c_final"]
        c2 = success_tol[j]["c_target"]
        wrong_n += 1
        if abs(c1 - c2) <= 0.02:
            wrong_fp += 1
    n_valid = sum(1 for r in rows if r["reset_ok"] and r["selection"]["selected"] and r["success"]
                  and r["error"] is None and r.get("target_template") and r["target_template"]["ok"])
    cleanup_ok = len(leftover_all) == 0 and qg_ok
    frame_types_ok = all(
        (r.get("pre_png") and (r.get("target_template_png")) and r.get("noop_png") and r.get("undo_png")
         and len(r.get("steps", [])) >= 1) for r in rows if r.get("success"))
    if n_valid == N_TASKS and not bad_png and not dup_groups and cleanup_ok and frame_types_ok:
        verdict = "collected-ok"
    elif n_valid >= 15 and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {
        "n_tasks": len(rows), "n_valid": n_valid, "n_steps": sum(len(r["steps"]) for r in rows),
        "n_pngs": len(pngs), "n_unique_pngs": len(hashes), "dup_groups": len(dup_groups),
        "bad_png": len(bad_png), "frame_types_ok": frame_types_ok,
        "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored,
        "generic_calibration": {
            "n_success_checked": len(success_tol),
            "success_tol002_rate": round(sum(1 for x in success_tol if x["success_tol002"]) / max(1, len(success_tol)), 4),
            "abs_center_diff_median": round(float(np.median([x["abs_diff"] for x in success_tol])), 4) if success_tol else None,
            "noop_diff_median": round(float(np.median(noop_diffs)), 3) if noop_diffs else None,
            "noop_diff_max": round(max(noop_diffs), 3) if noop_diffs else None,
            "changed_diff_median": round(float(np.median(changed_diffs)), 3) if changed_diffs else None,
            "undo_diff_median": round(float(np.median(undo_diffs)), 3) if undo_diffs else None,
            "wrong_template_n": wrong_n, "wrong_template_false_positive": wrong_fp,
            "wrong_template_fpr": round(wrong_fp / wrong_n, 4) if wrong_n else None,
        },
        "verdict": verdict,
    }
    manifest = {
        "meta": {"note": "M587 H' Phase-1 Scribus Task A dataset: 20 tasks seed63; frames pre/target_template/stepXX_post/noop_01/undo; "
                         "x/target in manifest for audit only; policy input/feedback must use pixels only; 1 collect session, 0 train",
                 "seed": SEED, "n_tasks": N_TASKS, "img_wh": [IMG_W, IMG_H], "step_pt": STEP, "tol": TOL,
                 "max_steps": MAX_STEPS, "max_keys_per_step": MAX_KEYS_PER_STEP,
                 "seconds": round(time.time() - t_all, 1)},
        "summary": summary, "tasks": rows,
    }
    (DATA_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok", "meta": {"note": "M587 H' Phase-1 Scribus Task A collection", "seconds": round(time.time() - t_all, 1),
                                     "manifest": str((DATA_DIR / "manifest.json").relative_to(ROOT)).replace("\\", "/")},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[elapsed]", round(time.time() - t_all, 1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
