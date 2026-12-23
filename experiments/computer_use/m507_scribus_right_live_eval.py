"""M507: live re-eval (same 20 tasks seed31 as M498) of Scribus combined-data right-fix checkpoint (scribus_v1_dense_wd01_bestlr_bs64_m451.pt) on 10 tasks seed13.

Prereg: results/paper/M455_PREREG.md
Same protocol as M406/M404: single headless Scribus Scripter generates 10 fresh 1-page 1-red-rect SLAs; per task
launch Scribus GUI, handle dialogs, wait white page, focus_scribus, red detect, click red center, selection verify
Right1+CtrlS/Left1+CtrlS max3, then policy loop <=8 steps: 392x248 window screenshot + target_x/400 -> pred_x ->
dose=clamp(round(target_x-pred_x),-15,15) -> arrow keys -> Ctrl+S 1.0s -> parse SLA page-relative x; success
|x-target|<=1.0. 0 train, 0 collection (no saved screenshots).
"""
import ctypes
import json
import random
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows  # noqa: E402
from m401_scribus_pixel_action_sla_link import focus_window_no_restore, detect_white_page  # noqa: E402
from m402_scribus_task_calibration import handle_dialogs  # noqa: E402
from m403_scribus_minimal_red_rect_probe import detect_red  # noqa: E402
from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly  # noqa: E402

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m507_scribus_right_live_eval.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/scribus_scratch"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint3_scribus_v1"
MANIFEST = DATA_DIR / "manifest.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint4_scribus_right_v1/policy_scribus_right_v1_m506.pt"
GEN_PY = SCRATCH / "m507_gen_slas.py"
EXE = Path(r"C:\Program Files\Scribus 1.6.6\Scribus.exe")
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]

SEED = 31
N_TASKS = 20
K_CHOICES = [6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]
MAX_STEPS = 8
MAX_KEYS = 15
TOL = 1.0
IMG_W, IMG_H = 392, 248


def load_existing_pairs():
    pairs = set()
    if MANIFEST.exists():
        man = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for t in man.get("tasks", []):
            if t.get("start_x") is not None and t.get("target_x") is not None:
                pairs.add((float(t["start_x"]), float(t["target_x"])))
    return pairs


def gen_tasks(seed, n, exclude):
    rng = random.Random(seed)
    tasks, seen = [], set()
    attempts = 0
    while len(tasks) < n and attempts < 5000:
        attempts += 1
        start = rng.randint(24, 216)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + k
        if not (12 <= target <= 236):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in exclude:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks


def generate_live_slas(tasks):
    specs = [(t["task"], t["start_x"], str(SCRATCH / f"m507_live_task{t['task']:02d}.sla")) for t in tasks]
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


def focus_scribus(hwnd, max_attempts=4):
    """focus_window_no_restore with titlebar click clamped to actual window top (not screen top)."""
    info = {"fg_before": int(win32gui.GetForegroundWindow()), "attempts": 0}
    try:
        win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0,
                              win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW)
    except Exception:
        pass
    r = safe_rect(hwnd) or [0, 0, 1200, 800]
    wx, wy, ww, wh = r
    ty = wy + 14 if wy >= 0 else 20
    for attempt in range(1, max_attempts + 1):
        info["attempts"] = attempt
        if win32gui.GetForegroundWindow() == hwnd:
            break
        try:
            win32gui.SetForegroundWindow(hwnd)
        except Exception:
            pass
        try:
            ctypes.windll.user32.SwitchToThisWindow(hwnd, True)
        except Exception:
            pass
        time.sleep(0.25)
        if win32gui.GetForegroundWindow() == hwnd:
            break
        try:
            pyautogui.click(wx + ww // 2, ty)
        except Exception:
            pass
        time.sleep(0.3)
    fg = int(win32gui.GetForegroundWindow())
    info["fg_after"] = fg
    info["fg_ok"] = bool(fg == hwnd)
    return info


def load_policy():
    if not CKPT.exists():
        raise SystemExit(f"missing checkpoint: {CKPT}")
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    model = PixelPolicyInkscapeXOnly()
    model.load_state_dict(ck["state_dict"])
    model.eval()
    if torch.cuda.is_available():
        model = model.cuda()
    return model, ck, float(ck.get("x_norm", 400.0))


def shot_tensor(rect, dev):
    vx, vy, vw, vh = visible_rect(rect)
    im = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1).unsqueeze(0).to(dev)



def prior_live_pairs(patterns):
    pairs = set()
    for pat in patterns:
        for fp in (ROOT / "results/computer_use").glob(pat):
            try:
                d = json.loads(fp.read_text(encoding="utf-8"))
                for t in d.get("tasks", []):
                    if t.get("start_x") is not None and t.get("target_x") is not None:
                        pairs.add((float(t["start_x"]), float(t["target_x"])))
            except Exception:
                pass
    return pairs


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    model, ck, x_norm = load_policy()
    dev = next(model.parameters()).device
    existing = load_existing_pairs() | prior_live_pairs(['m406_scribus_policy_v1_live_eval.json', 'm407_scribus_policy_v1_near_target_live_eval.json', 'm408_scribus_policy_v1_mixed_offset_live_replication.json', 'm455_scribus_best_live_eval.json'])
    tasks = gen_tasks(SEED, N_TASKS, existing)
    n_gen = generate_live_slas(tasks)
    print(f"[policy] ckpt={CKPT.name} version={ck.get('version')} lr={ck.get('lr')} batch={ck.get('batch')} "
          f"wd={ck.get('weight_decay')} x_norm={x_norm} existing_pairs={len(existing)} eval_tasks={len(tasks)} "
          f"gen={n_gen}", flush=True)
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
    resets_ok = 0
    try:
        for spec in tasks:
            tid = spec["task"]
            start_x, target_x = float(spec["start_x"]), float(spec["target_x"])
            sla = SCRATCH / f"m507_live_task{tid:02d}.sla"
            r0 = page0_rel_x(sla)
            reset_ok = bool(r0 is not None and abs(r0 - start_x) <= 0.01)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_x": start_x, "target_x": target_x, "reset_ok": reset_ok,
                   "dialogs": [], "page_bbox": None, "load_seconds": None, "fg_ok": False,
                   "red": None, "selection": {"attempts": 0, "selected": False},
                   "steps": [], "final_x": None, "final_err": None, "success": False, "error": None,
                   "remaining_pids": []}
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
                row["dialogs"] = [{"title": d["window"]["title"], "clicked": d.get("clicked"),
                                   "closed": d.get("closed")} for d in dialogs]
                pids = {own_pid} | descendants(own_pid)
                ws = enum_windows(pids)
                big = [w for w in ws if w["rect"][2] >= 900 and w["rect"][3] >= 600]
                if not big:
                    row["error"] = "no_main_window"
                    rows.append(row)
                    continue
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
                    rows.append(row)
                    continue
                focus = focus_scribus(win["hwnd"], 4)
                row["fg_ok"] = bool(focus.get("fg_ok"))
                time.sleep(0.4)
                red = None
                for _rtry in range(12):
                    shot = pyautogui.screenshot(region=(vx, vy, vw, vh)).convert("RGB")
                    red, _ = detect_red(shot)
                    if red and red["area"] >= 5000:
                        break
                    if int(win32gui.GetForegroundWindow()) != win["hwnd"]:
                        focus_scribus(win["hwnd"], 2)
                    time.sleep(0.7)
                row["red"] = red
                if not (red and red["area"] >= 5000):
                    row["error"] = "red_not_detected"
                    rows.append(row)
                    continue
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
                    rows.append(row)
                    continue
                x_cur = start_x
                for st in range(1, MAX_STEPS + 1):
                    if abs(target_x - x_cur) <= TOL:
                        break
                    im = shot_tensor(win["rect"], dev)
                    tf = torch.tensor([[target_x / x_norm]], dtype=torch.float32, device=dev)
                    with torch.no_grad():
                        px = model(im, tf)
                    pred_x = float(px.item()) * x_norm
                    dose = int(max(-MAX_KEYS, min(MAX_KEYS, round(target_x - pred_x))))
                    key = "right" if dose > 0 else "left"
                    for _ in range(abs(dose)):
                        pyautogui.press(key)
                        time.sleep(0.08)
                    time.sleep(0.25)
                    pyautogui.hotkey("ctrl", "s")
                    time.sleep(1.0)
                    x_after = page0_rel_x(sla)
                    step_row = {"step": st, "pred_x": round(pred_x, 3), "action_dose": dose,
                                "x_before": x_cur, "x_after": x_after,
                                "step_err_after": round(abs(target_x - x_after), 4) if x_after is not None else None}
                    row["steps"].append(step_row)
                    if x_after is None:
                        row["error"] = "parse_failed_after_step"
                        break
                    x_cur = x_after
                    if abs(target_x - x_cur) <= TOL:
                        break
                row["final_x"] = x_cur
                row["final_err"] = round(abs(target_x - x_cur), 4)
                row["success"] = bool(row["final_err"] <= TOL and len(row["steps"]) <= MAX_STEPS)
            except Exception as e:
                row["error"] = repr(e)
            finally:
                kill_pids, remaining = kill_own(own_pid)
                row["remaining_pids"] = remaining
                leftover_all.update(remaining)
            rows.append(row)
            print(f"[task {tid:02d}/10] reset={row['reset_ok']} red={bool(row['red'])} "
                  f"sel={row['selection']['selected']}({row['selection']['attempts']}) steps={len(row['steps'])} "
                  f"final={row['final_x']} err={row['final_err']} success={row['success']} error={row['error']}",
                  flush=True)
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
    n_success = sum(1 for r in rows if r["success"])
    selection_ok = sum(1 for r in rows if r["selection"]["selected"])
    restored_ok = bool(resets_ok == N_TASKS and selection_ok == N_TASKS and len(leftover_all) == 0 and qg_ok)
    if n_success >= 8 and restored_ok:
        verdict = "strong"
    elif n_success >= 6 and restored_ok:
        verdict = "partial"
    else:
        verdict = "fail"
    total_steps = sum(len(r["steps"]) for r in rows)
    summary = {"n": len(rows), "success": n_success, "restored_ok": restored_ok,
               "resets_ok": resets_ok, "selection_ok": selection_ok,
               "remaining_pids": sorted(leftover_all),
               "total_steps": total_steps, "verdict": verdict}
    res = {"status": "ok",
           "meta": {"note": "M455 live pixel-only eval of Scribus best-recipe checkpoint "
                            "(scribus_v1_dense_wd01_bestlr_bs64_m451.pt: dense+wd0.1+lr3e-4 bs64 seed0) on 10 new "
                            "tasks seed13 excluding M404 seed12 pairs; same M406/M404 protocol; 0 train/0 collect "
                            "(no saved screenshots)",
                    "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                    "qgis_restored": qg_restored, "ckpt": CKPT.name, "ckpt_version": ck.get("version"),
                    "ckpt_lr": ck.get("lr"), "ckpt_batch": ck.get("batch"), "ckpt_wd": ck.get("weight_decay"),
                    "x_norm": x_norm, "n_sla_generated": n_gen},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
