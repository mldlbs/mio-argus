"""M623: GIMP seed61 fresh eval-only holdout Task A collection (evaluation-only; 20 tasks seed61)
capturing 5 frame types: pre.png, target_template.png, stepXX_post.png, noop_01.png, undo.png.
Parameterized from m551. Prereg: results/paper/M623_PREREG.md. 1 collection session, 0 training. NEVER used for training/tuning.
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

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows, uia_nodes  # noqa: E402
from m418_gimp_fourth_category_probe import GIMP_GUI, SCRATCH, focus_fixed, kill_own  # noqa: E402
from m419_gimp_task_calibration import read_offsets, wait_red, arrow_move, READ_CODE  # noqa: E402
from m420_gimp_v1_collection import generate_all_xcfs  # noqa: E402
from m544_phase1_collect_prep import APPS, gen_tasks  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m623_gimp_seed61_eval_collection.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/gimp_v1_seed61_eval"
PNG_DIR = DATA_DIR / "pngs"
XCF_DIR = SCRATCH / "m623_xcf"
TPL_XCF_DIR = XCF_DIR / "target"
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
MAX_STEPS = 8
MAX_KEYS = 15
TOL = 1.0
IMG_W, IMG_H = 392, 248
SEED = 61
N_TASKS = 20
FROZEN_TOL = 0.004


def cap_png(path, win):
    vx, vy, vw, vh = visible_rect(win["rect"])
    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    shot.save(path)
    return path


def setup_gimp(own_pid):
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
        return None, None, [], "no_main_window"
    time.sleep(2.2)
    dialogs = []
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
        nodes, _uia_err = uia_nodes(dlg["hwnd"], 3, 3.0)
        rec_d = {"window": dlg, "clicked": None}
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
        dialogs.append(rec_d)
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
    rr = safe_rect(win["hwnd"]) or [120, 80, 1800, 1050]
    win["rect"] = rr
    focus_fixed(win["hwnd"], 4)
    time.sleep(0.5)
    vx, vy, vw, vh = visible_rect(win["rect"])
    red = wait_red(vx, vy, vw, vh, 12)
    if not (red and red["area"] >= 5000):
        return win, red, dialogs, "red_not_detected"
    return win, red, dialogs, None


def capture_target_template(task):
    tid = task["task"]
    xcf = TPL_XCF_DIR / f"task{tid:02d}.xcf"
    path = PNG_DIR / f"task{tid:02d}_target_template.png"
    proc = subprocess.Popen([str(GIMP_GUI), str(xcf)])
    own_pid = proc.pid
    try:
        win, red, dialogs, err = setup_gimp(own_pid)
        if err:
            return {"ok": False, "error": err, "path": None}
        cap_png(path, win)
        return {"ok": True, "error": None, "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                "red_area": red.get("area") if red else None}
    finally:
        _, rem = kill_own(own_pid)
        time.sleep(0.2)


def collect_task(task):
    tid = task["task"]
    start_x, target_x = float(task["start_x"]), float(task["target_x"])
    xcf = XCF_DIR / f"task{tid:02d}.xcf"
    read_py = SCRATCH / f"m623_read_{tid:02d}.py"
    read_py.write_text(READ_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
    row = {"task": tid, "start_x": start_x, "target_x": target_x,
           "reset_x": None, "reset_ok": False, "dialogs": [],
           "selection": {"selected": False, "attempts": {}},
           "steps": [], "pre_png": None, "target_template_png": None,
           "noop_png": None, "undo_png": None, "last_post_png": None,
           "final_x": None, "undo_x": None, "success": False, "error": None, "remaining_pids": []}
    x0, _, _ = read_offsets(read_py)
    row["reset_x"] = x0
    row["reset_ok"] = bool(x0 is not None and abs(x0 - start_x) <= 0.01)
    proc = subprocess.Popen([str(GIMP_GUI), str(xcf)])
    own_pid = proc.pid
    try:
        win, red, dialogs, err = setup_gimp(own_pid)
        row["dialogs"] = [{"clicked": d.get("clicked"), "closed": d.get("closed")} for d in dialogs]
        if err:
            row["error"] = err
            return row
        x1, _, att1 = arrow_move(win, xcf, read_py, start_x, 1, 3)
        ok1 = bool(x1 is not None and abs(x1 - (start_x + 1.0)) <= 0.01)
        x2, _, att2 = arrow_move(win, xcf, read_py, x1 if x1 is not None else start_x, -1, 3)
        ok2 = bool(x2 is not None and abs(x2 - start_x) <= 0.01)
        row["selection"] = {"selected": bool(ok1 and ok2), "x_plus1": x1, "x_back": x2,
                            "attempts": {"plus1": len(att1), "back": len(att2)}}
        if not row["selection"]["selected"]:
            row["error"] = "selection_failed"
            return row
        x_cur = start_x
        pre = PNG_DIR / f"task{tid:02d}_pre.png"
        cap_png(pre, win)
        row["pre_png"] = str(pre.relative_to(ROOT)).replace("\\", "/")
        last_dose = 1
        last_post = None
        for st in range(1, MAX_STEPS + 1):
            if abs(target_x - x_cur) <= TOL:
                break
            dose = int(round(target_x - x_cur))
            dose = int(max(-MAX_KEYS, min(MAX_KEYS, dose)))
            if dose == 0:
                dose = 1 if target_x > x_cur else -1
            x_after, _, att = arrow_move(win, xcf, read_py, x_cur, dose, 3)
            post = PNG_DIR / f"task{tid:02d}_step{st:02d}_post.png"
            cap_png(post, win)
            step_row = {"step": st, "post_png": str(post.relative_to(ROOT)).replace("\\", "/"),
                        "x_before": x_cur, "x_after": x_after, "dose": dose, "attempts_n": len(att)}
            row["steps"].append(step_row)
            last_dose = dose
            last_post = post
            if x_after is None:
                row["error"] = "parse_failed_after_step"
                break
            x_cur = x_after
            if abs(target_x - x_cur) <= TOL:
                break
        row["final_x"] = x_cur
        row["final_err"] = round(abs(target_x - x_cur), 4)
        time.sleep(0.8)
        noop = PNG_DIR / f"task{tid:02d}_noop_01.png"
        cap_png(noop, win)
        row["noop_png"] = str(noop.relative_to(ROOT)).replace("\\", "/")
        undo_delta = -1 if last_dose > 0 else 1
        x_undo, _, _ = arrow_move(win, xcf, read_py, x_cur, undo_delta, 3)
        row["undo_x"] = x_undo
        row["undo_dx"] = round(x_undo - x_cur, 4) if x_undo is not None else None
        undo = PNG_DIR / f"task{tid:02d}_undo.png"
        cap_png(undo, win)
        row["undo_png"] = str(undo.relative_to(ROOT)).replace("\\", "/")
        row["last_post_png"] = str(last_post.relative_to(ROOT)).replace("\\", "/") if last_post else None
        row["success"] = bool(row["final_err"] <= TOL and 1 <= len(row["steps"]) <= MAX_STEPS)
        if row["error"] is None and not row["success"]:
            row["error"] = "final_not_reached"
    except Exception as e:
        row["error"] = repr(e)
    finally:
        _, rem = kill_own(own_pid)
        row["remaining_pids"] = rem
    return row


def generic_center(path):
    """FROZEN M550 detector: ignore border-touching saturated components (fallback all). No GIMP tuning."""
    img = cv2.imread(str(path))
    if img is None:
        return None
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None
    cands = []
    for k in range(1, n):
        area = int(stats[k, cv2.CC_STAT_AREA])
        if area < 20:
            continue
        x, y, ww, hh = [int(stats[k, i]) for i in range(4)]
        touches = bool(x <= 0 or y <= 0 or x + ww >= w or y + hh >= h)
        cands.append((k, area, touches))
    if not cands:
        return None
    interior = [c for c in cands if not c[2]]
    pool = interior if interior else cands
    k = max(pool, key=lambda c: c[1])[0]
    return float(cents[k][0] / w)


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
    app = [a for a in APPS if a["name"] == "gimp_v1"][0]
    tasks = gen_tasks(app, SEED, N_TASKS)
    n_xcf = generate_all_xcfs(tasks, XCF_DIR)
    tpl_tasks = [{**t, "start_x": t["target_x"]} for t in tasks]
    n_tpl = generate_all_xcfs(tpl_tasks, TPL_XCF_DIR)
    print(f"[gen] tasks={len(tasks)} xcf={n_xcf} tpl_xcf={n_tpl}", flush=True)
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
    accidental_dup = []
    intentional_dup = 0
    for names in hashes.values():
        if len(names) <= 1:
            continue
        ok_noop = (len(names) == 2 and any("_noop_" in n for n in names) and any("_post.png" in n for n in names))
        ok_rev = (len(names) == 2 and any("_pre.png" in n for n in names) and any("_undo.png" in n for n in names))
        if ok_noop or ok_rev:
            intentional_dup += 1
        else:
            accidental_dup.append(names)
    success_tol = []
    fin, tpls, targets = [], [], []
    noop_diffs, changed_diffs, undo_diffs = [], [], []
    for r in rows:
        if not r.get("success"):
            continue
        tplp = ROOT / r["target_template_png"] if r.get("target_template_png") else None
        lastp = ROOT / r["last_post_png"] if r.get("last_post_png") else None
        cfin = generic_center(lastp) if lastp and lastp.exists() else None
        ctpl = generic_center(tplp) if tplp and tplp.exists() else None
        if cfin is not None and ctpl is not None:
            fin.append(cfin)
            tpls.append(ctpl)
            targets.append(float(r["target_x"]))
            success_tol.append({"task": r["task"], "c_final": round(cfin, 4), "c_target": round(ctpl, 4),
                                "abs_diff": round(abs(cfin - ctpl), 4),
                                "success_tol0004": bool(abs(cfin - ctpl) <= FROZEN_TOL)})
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
    n_ok = sum(1 for x in success_tol if x["success_tol0004"])
    wrong_all = [(i, j) for i in range(len(fin)) for j in range(len(tpls)) if i != j]
    wrong_diff = [(i, j) for i, j in wrong_all if abs(targets[i] - targets[j]) > 1e-9]
    fp_all = sum(1 for i, j in wrong_all if abs(fin[i] - tpls[j]) <= FROZEN_TOL)
    fp_diff = sum(1 for i, j in wrong_diff if abs(fin[i] - tpls[j]) <= FROZEN_TOL)
    n_valid = sum(1 for r in rows if r["reset_ok"] and r["selection"]["selected"] and r["success"]
                  and r["error"] is None and r.get("target_template") and r["target_template"]["ok"])
    cleanup_ok = len(leftover_all) == 0 and qg_ok
    frame_types_ok = all(
        (r.get("pre_png") and r.get("target_template_png") and r.get("noop_png") and r.get("undo_png")
         and len(r.get("steps", [])) >= 1) for r in rows if r.get("success"))
    if n_valid == N_TASKS and not bad_png and not accidental_dup and cleanup_ok and frame_types_ok:
        verdict = "collected-ok"
    elif n_valid >= 15 and cleanup_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    summary = {
        "n_tasks": len(rows), "n_valid": n_valid, "n_steps": sum(len(r["steps"]) for r in rows),
        "n_pngs": len(pngs), "n_unique_pngs": len(hashes),
        "duplicate_groups_total": len([v for v in hashes.values() if len(v) > 1]),
        "intentional_identity_dups": intentional_dup,
        "accidental_dup_groups": len(accidental_dup), "bad_png": len(bad_png),
        "frame_types_ok": frame_types_ok,
        "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
        "qgis_minimized": qg_min, "qgis_restored": qg_restored,
        "frozen_holdout_eval": {
            "detector": "M550 border-ignore refined generic detector",
            "tol_norm_width": FROZEN_TOL,
            "n_success_checked": len(success_tol),
            "success_tol0004_rate": round(n_ok / max(1, len(success_tol)), 4),
            "abs_center_diff_median": round(float(np.median([x["abs_diff"] for x in success_tol])), 4) if success_tol else None,
            "abs_center_diff_max": round(max([x["abs_diff"] for x in success_tol]), 4) if success_tol else None,
            "noop_diff_median": round(float(np.median(noop_diffs)), 3) if noop_diffs else None,
            "noop_diff_max": round(max(noop_diffs), 3) if noop_diffs else None,
            "changed_diff_median": round(float(np.median(changed_diffs)), 3) if changed_diffs else None,
            "undo_diff_median": round(float(np.median(undo_diffs)), 3) if undo_diffs else None,
            "wrong_all_n": len(wrong_all), "wrong_all_fp": fp_all,
            "wrong_all_fpr": round(fp_all / len(wrong_all), 4) if wrong_all else None,
            "wrong_diff_target_n": len(wrong_diff), "wrong_diff_target_fp": fp_diff,
            "wrong_diff_target_fpr": round(fp_diff / len(wrong_diff), 4) if wrong_diff else None,
            "note": "GIMP is HOLDOUT: these stats are frozen evaluation only, NOT used for tuning",
        },
        "verdict": verdict,
    }
    manifest = {
        "meta": {"note": "M623 GIMP seed61 fresh eval-only HOLDOUT Task A dataset: 20 tasks seed61; evaluation-only; NEVER used for training/tuning; frames "
                         "pre/target_template/stepXX_post/noop_01/undo; x/target in manifest for audit only; 1 collect "
                         "session, 0 train",
                 "seed": SEED, "n_tasks": N_TASKS, "img_wh": [IMG_W, IMG_H], "step_px": 1.0, "tol": TOL,
                 "max_steps": MAX_STEPS, "max_keys": MAX_KEYS, "seconds": round(time.time() - t_all, 1)},
        "summary": summary, "tasks": rows,
    }
    (DATA_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok", "meta": {"note": "M623 GIMP seed61 fresh eval-only HOLDOUT Task A collection (evaluation-only; not training/tuning)", "seconds": round(time.time() - t_all, 1),
                                     "manifest": str((DATA_DIR / "manifest.json").relative_to(ROOT)).replace("\\", "/")},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[elapsed]", round(time.time() - t_all, 1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
