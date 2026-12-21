"""M420: GIMP 3 pixel task v1 data collection (30 tasks seed20; 392x248 observations + numeric target x).

Prereg: results/paper/M420_PREREG.md
Single headless GIMP Python batch generates 30 fresh XCFs (white bg + probe_red 180x120 #d33a3a at start_x,60);
per task launch GIMP GUI, wait main excluding splash, close small dialogs, MoveWindow [120,80,1800,1050], focus,
red detect area>=5000, pixel click Move tool icon (32,103), click red center, selection verify Right1+CtrlS /
Left1+CtrlS with retries, oracle loop <=8 steps: 392x248 window screenshot per step, dose=clamp(round(target-x),
-15,15) via Right/Left keys + Ctrl+S, headless XCF offsets read. 1 collection session, 0 training.
"""
import hashlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
from PIL import Image  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows, uia_nodes  # noqa: E402
from m418_gimp_fourth_category_probe import (  # noqa: E402
    GIMP_CONSOLE, GIMP_GUI, SCRATCH, focus_fixed, kill_own,
)
from m419_gimp_task_calibration import (  # noqa: E402
    run_batch, read_offsets, wait_red, arrow_move, READ_CODE,
)

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m420_gimp_v1_collection.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint3_gimp_v1"
XCF_DIR = DATA_DIR / "xcfs"
PNG_DIR = DATA_DIR / "pngs"
MANIFEST = DATA_DIR / "manifest.json"
GEN_ALL_PY = SCRATCH / "m420_gen_all.py"
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]

SEED = 20
N_TASKS = 30
K_CHOICES = [6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]
MAX_STEPS = 8
MAX_KEYS_PER_STEP = 15
TOL = 1.0
IMG_W, IMG_H = 392, 248

GEN_ALL_TMPL = r'''from gi.repository import Gimp, Gio, Gegl
TASKS = __TASKS__
for tid, sx, dst in TASKS:
    image = Gimp.Image.new(400, 300, Gimp.ImageBaseType.RGB)
    bg = Gimp.Layer.new(image, "bg", 400, 300, Gimp.ImageType.RGB_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
    image.insert_layer(bg, None, 0)
    bg.fill(Gimp.FillType.WHITE)
    layer = Gimp.Layer.new(image, "probe_red", 180, 120, Gimp.ImageType.RGB_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
    image.insert_layer(layer, None, 0)
    Gimp.context_set_foreground(Gegl.Color.new("#d33a3a"))
    layer.fill(Gimp.FillType.FOREGROUND)
    layer.set_offsets(int(sx), 60)
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, image, Gio.File.new_for_path(dst), None)
print("GEN_ALL_OK")
'''


def gen_tasks(seed, n):
    rng = random.Random(seed)
    tasks, seen = [], set()
    while len(tasks) < n:
        start = rng.randint(24, 196)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + k
        if not (12 <= target <= 216):
            continue
        pair = (start, target)
        if pair in seen:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks


def generate_all_xcfs(tasks, xcf_dir):
    xcf_dir.mkdir(parents=True, exist_ok=True)
    specs = [(t["task"], int(t["start_x"]), str(xcf_dir / f"task{t['task']:02d}.xcf")) for t in tasks]
    GEN_ALL_PY.write_text(GEN_ALL_TMPL.replace("__TASKS__", repr(specs)), encoding="utf-8")
    rc, out = run_batch(GEN_ALL_PY)
    missing = [p for _, _, p in specs if not Path(p).exists()]
    if rc != 0 or missing:
        raise SystemExit(f"XCF batch generation failed rc={rc} missing={len(missing)} out={out[-400:]}")
    return len(specs)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run_task(spec):
    tid = spec["task"]
    start_x, target_x = float(spec["start_x"]), float(spec["target_x"])
    xcf = XCF_DIR / f"task{tid:02d}.xcf"
    read_py = SCRATCH / f"m420_read_{tid:02d}.py"
    read_py.write_text(READ_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
    row = {"task": tid, "start_x": start_x, "target_x": target_x,
           "xcf": str(xcf.relative_to(ROOT)).replace("\\", "/"),
           "reset_x": None, "reset_ok": False, "dialogs": [], "window": None, "focus": {},
           "render": {}, "red": None, "selection": {"attempts": [], "selected": False}, "steps": [],
           "final_x": None, "final_err": None, "success": False, "error": None, "remaining_pids": []}
    x0, y0, _ = read_offsets(read_py)
    row["reset_x"] = x0
    row["reset_ok"] = bool(x0 is not None and abs(x0 - start_x) <= 0.01)
    sha_before = sha(xcf)
    proc = subprocess.Popen([str(GIMP_GUI), str(xcf)])
    own_pid = proc.pid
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
            row["error"] = "no_main_window"
            return row
        time.sleep(2.2)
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
            row["dialogs"].append(rec_d)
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
        row["window"] = win
        focus = focus_fixed(win["hwnd"], 4)
        time.sleep(0.5)
        row["focus"] = focus
        vx, vy, vw, vh = visible_rect(win["rect"])
        red = wait_red(vx, vy, vw, vh, 12)
        row["red"] = red
        if not (red and red["area"] >= 5000):
            row["error"] = "red_not_detected"
            return row
        # selection verify: +1 then -1 back to start
        x1, _, att1 = arrow_move(win, xcf, read_py, start_x, 1, 3)
        ok1 = bool(x1 is not None and abs(x1 - (start_x + 1.0)) <= 0.01)
        x2, _, att2 = arrow_move(win, xcf, read_py, x1 if x1 is not None else start_x, -1, 3)
        ok2 = bool(x2 is not None and abs(x2 - start_x) <= 0.01)
        row["selection"] = {"selected": bool(ok1 and ok2), "x_plus1": x1, "x_back": x2,
                            "attempts": {"plus1": att1, "back": att2}}
        if not (ok1 and ok2):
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
            x_after, _, att = arrow_move(win, xcf, read_py, x_cur, dose, 3)
            dx = round(x_after - x_cur, 4) if (x_after is not None and x_cur is not None) else None
            step_row = {"step": st, "png": str(png.relative_to(ROOT)).replace("\\", "/"),
                        "x_before": x_cur, "target_x": target_x, "dose": dose,
                        "x_after": x_after, "dx": dx, "dx_expected": float(dose),
                        "dx_ok": bool(dx is not None and abs(dx - dose) <= 0.01),
                        "err_after": round(abs(target_x - x_after), 4) if x_after is not None else None,
                        "attempts": att}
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
        row["sha_before"] = sha_before[:16]
        row["sha_after"] = sha(xcf)[:16]
        row["render"] = {}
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
    n_gen = generate_all_xcfs(tasks, XCF_DIR)
    print(f"[gen] {n_gen} XCFs generated under {XCF_DIR}", flush=True)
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
            r = run_task(spec)
            rows.append(r)
            leftover_all.update(r["remaining_pids"])
            print(f"[task {r['task']:02d}/30] reset={r['reset_ok']} red={bool(r['red'])} "
                  f"sel={r['selection']['selected']} steps={len(r['steps'])} final={r['final_x']} "
                  f"err={r['final_err']} success={r['success']} error={r['error']}", flush=True)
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
               "bad_png": len(bad_png), "dx_bad": len(dx_bad),
               "resets_ok": sum(1 for r in rows if r["reset_ok"]),
               "selection_ok": sum(1 for r in rows if r["selection"]["selected"]),
               "remaining_pids": sorted(leftover_all), "qgis_ok": qg_ok,
               "qgis_minimized": qg_min, "qgis_restored": qg_restored, "verdict": verdict}
    manifest = {
        "meta": {"note": "M420 GIMP 3 pixel task v1 dataset: 30 tasks seed20; 392x248 observations + numeric "
                         "target_x; red layer x control via Move tool pixel click + arrow keys (1 px/key); "
                         "headless XCF offsets verifier; oracle dose clamp +-15; 1 collection session, 0 training",
                 "seed": SEED, "n_tasks": N_TASKS, "img_wh": [IMG_W, IMG_H], "tol": TOL,
                 "max_steps": MAX_STEPS, "max_keys_per_step": MAX_KEYS_PER_STEP,
                 "k_choices": K_CHOICES, "seconds": round(time.time() - t_all, 1)},
        "summary": summary, "tasks": rows,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok",
           "meta": {"note": "M420 GIMP 3 pixel task v1 data collection (30 tasks seed20; 392x248 PNGs + numeric "
                            "target_x; headless XCF offsets verifier; 1 collection session, 0 train)",
                    "seconds": round(time.time() - t_all, 1),
                    "manifest": str(MANIFEST.relative_to(ROOT)).replace("\\", "/"),
                    "n_xcfs_generated": n_gen},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
