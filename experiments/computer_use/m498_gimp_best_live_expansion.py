"""M498: expanded live eval (20 new tasks seed41) of GIMP best-recipe checkpoint (gimp_v1_dense_wd01_bestlr_s2_m450.pt) on 10 tasks seed21.

Prereg: results/paper/M454_PREREG.md
Same protocol as M422/M420: single headless GIMP Python generates 10 fresh XCF; per task launch GUI, wait main
excl splash, close small dialogs, MoveWindow [120,80,1800,1050], focus, red detect area>=5000, Move tool pixel
click (32,103), click red center, selection verify Right1/Left1 with retries max3, policy loop <=8 steps:
392x248 screenshot (memory only) + target/400 -> pred_x -> dose=clamp(round(target-pred_x),-15,15) ->
Right/Left x dose -> Ctrl+S 1.8s -> headless XCF offsets; success |x-target|<=1.0.
0 train, 0 collection (no saved dataset screenshots).
"""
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
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from m365_inkscape_doc_window_probe import visible_rect, safe_rect  # noqa: E402
from m366_inkscape_zoom_calibration import descendants  # noqa: E402
from m368_inkscape_dose_response_calibration import find_qgis_window  # noqa: E402
from m400_scribus_pixel_task_probe import enum_windows, uia_nodes  # noqa: E402
from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly  # noqa: E402
from m418_gimp_fourth_category_probe import (  # noqa: E402
    GIMP_GUI, SCRATCH, focus_fixed, kill_own,
)
from m419_gimp_task_calibration import (  # noqa: E402
    run_batch, read_offsets, wait_red, arrow_move, READ_CODE,
)
from m420_gimp_v1_collection import (  # noqa: E402
    K_CHOICES, generate_all_xcfs, CANON_EXT,
)

pyautogui.FAILSAFE = False

OUT = ROOT / "results/computer_use/m498_gimp_best_live_expansion.json"
LIVE_DIR = SCRATCH / "m498_live"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint3_gimp_v1"
MANIFEST = DATA_DIR / "manifest.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation/gimp_v1_dense_wd01_bestlr_s2_m450.pt"
TRAIN_RES = ROOT / "results/computer_use/m450_best_recipe_multiseed.json"

SEED = 41
N_TASKS = 20
MAX_STEPS = 8
MAX_KEYS = 15
TOL = 1.0
IMG_W, IMG_H = 392, 248


def gen_tasks(seed, n, exclude):
    rng = random.Random(seed)
    tasks, seen = [], set()
    attempts = 0
    while len(tasks) < n and attempts < 5000:
        attempts += 1
        start = rng.randint(24, 196)
        k = rng.choice(K_CHOICES) * rng.choice([-1, 1])
        target = start + k
        if not (12 <= target <= 216):
            continue
        pair = (float(start), float(target))
        if pair in seen or pair in exclude:
            continue
        seen.add(pair)
        tasks.append({"task": len(tasks) + 1, "start_x": float(start), "target_x": float(target)})
    return tasks


def load_existing_pairs():
    pairs = set()
    if MANIFEST.exists():
        man = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for t in man.get("tasks", []):
            if t.get("start_x") is not None and t.get("target_x") is not None:
                pairs.add((float(t["start_x"]), float(t["target_x"])))
    return pairs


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
    LIVE_DIR.mkdir(parents=True, exist_ok=True)
    model, ck, x_norm = load_policy()
    dev = next(model.parameters()).device
    existing = load_existing_pairs() | prior_live_pairs(['m422_gimp_policy_v1_live_eval.json', 'm423_gimp_policy_v1_live_replication.json', 'm424_gimp_policy_v1_near_target_live.json', 'm454_gimp_best_live_eval.json'])
    tasks = gen_tasks(SEED, N_TASKS, existing)
    n_gen = generate_all_xcfs(tasks, LIVE_DIR)
    print(f"[policy] ckpt={CKPT.name} version={ck.get('version')} lr={ck.get('lr')} wd={ck.get('weight_decay')} "
          f"x_norm={x_norm} existing_pairs={len(existing)} eval_tasks={len(tasks)} gen={n_gen}", flush=True)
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
            xcf = LIVE_DIR / f"task{tid:02d}.xcf"
            read_py = SCRATCH / f"m498_read_{tid:02d}.py"
            read_py.write_text(READ_CODE.replace("__XCF__", str(xcf)), encoding="utf-8")
            x0, _, _ = read_offsets(read_py)
            reset_ok = bool(x0 is not None and abs(x0 - start_x) <= 0.01)
            resets_ok += int(reset_ok)
            row = {"task": tid, "start_x": start_x, "target_x": target_x, "reset_x": x0, "reset_ok": reset_ok,
                   "dialogs": [], "window": None, "focus": {}, "red": None,
                   "selection": {"selected": False, "attempts": {}},
                   "steps": [], "final_x": None, "final_err": None, "success": False, "error": None,
                   "remaining_pids": []}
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
                    rows.append(row)
                    continue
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
                    rows.append(row)
                    continue
                x1, _, att1 = arrow_move(win, xcf, read_py, start_x, 1, 3)
                ok1 = bool(x1 is not None and abs(x1 - (start_x + 1.0)) <= 0.01)
                x2, _, att2 = arrow_move(win, xcf, read_py, x1 if x1 is not None else start_x, -1, 3)
                ok2 = bool(x2 is not None and abs(x2 - start_x) <= 0.01)
                row["selection"] = {"selected": bool(ok1 and ok2), "x_plus1": x1, "x_back": x2,
                                    "attempts": {"plus1": att1, "back": att2}}
                if not (ok1 and ok2):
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
                    x_after, _, att = arrow_move(win, xcf, read_py, x_cur, dose, 3)
                    step_row = {"step": st, "pred_x": round(pred_x, 4), "action_dose": dose,
                                "x_before": x_cur, "x_after": x_after,
                                "step_err_after": round(abs(target_x - x_after), 4) if x_after is not None else None,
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
                row["success"] = bool(row["final_err"] <= TOL and len(row["steps"]) <= MAX_STEPS)
            except Exception as e:
                row["error"] = repr(e)
            finally:
                kill_pids, remaining = kill_own(own_pid)
                row["remaining_pids"] = remaining
                leftover_all.update(remaining)
            rows.append(row)
            print(f"[task {tid:02d}/10] reset={row['reset_ok']} red={bool(row['red'])} "
                  f"sel={row['selection']['selected']} steps={len(row['steps'])} final={row['final_x']} "
                  f"err={row['final_err']} success={row['success']} error={row['error']}", flush=True)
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
               "remaining_pids": sorted(leftover_all), "total_steps": total_steps, "verdict": verdict}
    res = {"status": "ok",
           "meta": {"note": "M454 live pixel-only eval of GIMP best-recipe checkpoint "
                            "(gimp_v1_dense_wd01_bestlr_s2_m450.pt: dense+wd0.1+lr1e-3 seed2) on 10 new tasks seed21 "
                            "excluding M420 seed20 pairs; same M422/M420 protocol; 0 train/0 collect (no saved "
                            "dataset screenshots)",
                   "seconds": round(time.time() - t_all, 1), "qgis_minimized": qg_min,
                   "qgis_restored": qg_restored, "ckpt": CKPT.name, "ckpt_version": ck.get("version"),
                   "ckpt_lr": ck.get("lr"), "ckpt_wd": ck.get("weight_decay"), "x_norm": x_norm,
                   "n_xcfs_generated": n_gen},
           "summary": summary, "tasks": rows}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[elapsed] {round(time.time() - t_all, 1)}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
