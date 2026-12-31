"""M788: Notepad++ multi-step reversible menu sequence guarded live.

Prereg: results/paper/M787_PREREG.md
- Single frozen M765 recipe v2 checkpoint policy_gui_ground_m765_npp_v2.pt
  (V_task=12, GuiGroundV5(12)=188,588 params, split=fresh; 0 train/fine-tune).
- Own Notepad++ (-multiInst -nosession) + own scratch ASCII temp doc per trial;
  abort if existing user NPP process; desktop probe 2560x1440 required.
- Per trial: same own NPP/doc sequential 5 reversible menu steps fixed order
  File -> Edit -> Search -> View -> Settings (3 trials x5 steps = 15 sequential steps).
- Each step: baseline double-screenshot stability max5/0.6s/pd<=0.01 ->
  screenshot-only sliding raw_max mask [2,0,2558,1390] predict target menu
  (GT scoring only; no blind click if pred not in GT/client) -> click pred ->
  wait 1.2s verify menu opened (own popup/extra or pd_after>0.01) -> Esc ->
  restore loop<=3 requiring no own new windows/no visible menu/dialog/own
  foreground/pd_restore<0.05 -> next step same NPP/doc.
- Own kill_tree/temp delete/cleanup/guard0/nonown0/errors[]; 0 train/0 collect;
  old M758/M767/M768/M771/M773/v3.2 capstone unchanged.

Usage:
  python -u experiments/computer_use/m788_npp_multistep_menu_sequence_guarded.py --dry-run
  python -u experiments/computer_use/m788_npp_multistep_menu_sequence_guarded.py
Output: results/computer_use/m788_npp_5step_menu_sequence_guarded.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m788_scratch/
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m672_noncanvas_multiapp as M  # noqa: E402
import m764_npp_capture_round2 as CAP  # noqa: E402
import m767_npp_live_suite_guarded as M767  # noqa: E402

OUT = ROOT / "results/computer_use/m788_npp_5step_menu_sequence_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m788_scratch"
M787_PREREG = ROOT / "results/paper/M787_PREREG.md"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
W0, H0 = 2560, 1440
TRIALS = 3
SEQUENCE = ["File", "Edit", "Search", "View", "Settings"]
GT_RECTS = {
    "File": [0, 23, 33, 19],
    "Edit": [33, 23, 36, 19],
    "Search": [69, 23, 53, 19],
    "View": [122, 23, 41, 19],
    "Settings": [302, 23, 60, 19],
}
BASE_STABLE_PIXDIFF = 0.01
RESTORE_PIXDIFF = 0.05


def load_state():
    try:
        s = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return s.get("version"), s.get("budget", {})
    except Exception:
        return None, {}


def write_abort(status, note, t_all, extra=None):
    state_v, budget = load_state()
    res = {
        "status": status, "verdict": "partial",
        "meta": {
            "note": note, "seconds": round(time.time() - t_all, 1),
            "state_version_before": state_v, "budget_before": budget,
            "no_training": True, "no_collection": True, "no_live": True,
            "desktop_untouched": True,
        },
        "trials": [], "summary": {}, "errors": [],
    }
    if extra:
        res.update(extra)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[abort] {status} {note} -> {OUT}", flush=True)


def dry_run():
    model, vocab, vmap, ck = M767.load_model()
    n_params = sum(p.numel() for p in model.parameters())
    assert M787_PREREG.exists(), "M787_PREREG missing"
    for t in SEQUENCE:
        assert t in vmap, t
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "m787_prereg_exists": True,
        "checkpoint": str(M767.CKPT.relative_to(ROOT)).replace("\\", "/"),
        "checkpoint_bytes": M767.CKPT.stat().st_size,
        "arch": ck.get("arch"), "params": n_params, "expected_params": 188588,
        "vocab_size": len(vocab), "split": ck.get("split"),
        "trials": TRIALS, "sequence": SEQUENCE, "steps_total": TRIALS * len(SEQUENCE),
        "gt_rects": GT_RECTS, "mask_rect": M767.NPP_MASK_RECT,
        "note": "M788 dry-run only: frozen M765 v2 checkpoint/vocab/params/targets/GT/5-step sequence validated; no desktop/live/output",
    }
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)


def ensure_no_extra(pid, h):
    """If any own extra window (menu/dialog) visible, try Esc/WM_CLOSE; return remaining list."""
    vis = CAP.own_extra_windows(pid, h)
    if vis:
        try:
            pyautogui.press("esc")
            time.sleep(0.5)
        except Exception:
            pass
        vis = CAP.own_extra_windows(pid, h)
        for oh in vis:
            try:
                win32gui.PostMessage(oh, win32con.WM_CLOSE, 0, 0)
            except Exception:
                pass
        if vis:
            time.sleep(0.4)
        vis = CAP.own_extra_windows(pid, h)
    return vis


def run_step(model, vmap, dev, proc, h, trial_i, step_i, target, steps, trial_steps):
    pid = proc.pid
    row = {
        "trial": trial_i + 1, "step": step_i + 1, "target": target,
        "strict": False, "pred_in_gt": False, "pred_in_client": False,
        "menu_opened": False, "restored": False, "guard_violation": False,
        "error": None, "failure_reasons": [],
    }
    t0 = time.time()
    try:
        # ensure foreground and no extra own window
        vis = ensure_no_extra(pid, h)
        if vis:
            row["failure_reasons"].append("own_extra_window_before_step:" + str(vis))
            row["error"] = "own_extra_window_before_step"
            return row
        if win32gui.GetForegroundWindow() != h:
            ok_fg, fg_tries = CAP.ensure_fg_retry(h, tries=3, sleep_s=0.5)
            row["foreground_tries"] = fg_tries
            if not ok_fg or win32gui.GetForegroundWindow() != h:
                row["failure_reasons"].append("not_foreground_before_step")
                row["error"] = "not_foreground_before_step"
                return row
        steps.append(f"t{trial_i+1}s{step_i+1}:ensure_fg")
        # baseline double-screenshot stability gate
        base_shot, base_tries = M767.stable_base_screenshot(max_tries=5, interval=0.6)
        row["base_stability_tries"] = base_tries
        if tuple(base_shot.size) != (W0, H0):
            row["error"] = f"base_size_{base_shot.size}"
            row["failure_reasons"].append(row["error"])
            return row
        steps.append(f"t{trial_i+1}s{step_i+1}:baseline_stable")
        base_f = base_shot
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        pred = M767.predict_single(model, img_t, vmap[target], dev, GT_RECTS[target])
        row.update({
            "pred_xy": pred.get("pred_xy"), "logit": pred.get("logit"),
            "pred_in_gt": bool(pred.get("in_gt")), "pred_in_client": bool(pred.get("in_client")),
            "gt_rank_masked": pred.get("gt_rank_masked"),
            "gt_margin_to_masked_top1": pred.get("gt_margin_to_masked_top1"),
            "topk_hit_gt": pred.get("topk_hit_gt"),
            "infer_seconds": pred.get("infer_seconds"),
        })
        steps.append(f"t{trial_i+1}s{step_i+1}:screenshot_predict")
        # strict rule: no blind click
        if not (row["pred_in_gt"] and row["pred_in_client"]):
            row["failure_reasons"].append("pred_not_in_gt_or_client")
            build_fail_shot = SCRATCH / f"m788_t{trial_i+1}_s{step_i+1}_{target}_base.png"
            base_shot.save(build_fail_shot)
            row["screenshot_base"] = str(build_fail_shot.relative_to(ROOT)).replace("\\", "/")
            return row
        px, py = row["pred_xy"]
        before_wins = CAP.visible_windows()
        bp = SCRATCH / f"m788_t{trial_i+1}_s{step_i+1}_{target}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        pyautogui.click(int(round(px)), int(round(py)))
        row["clicked"] = True
        steps.append(f"t{trial_i+1}s{step_i+1}:click_target_menu")
        time.sleep(1.2)
        after_shot = pyautogui.screenshot().convert("RGB")
        row["pd_after"] = M767.M720.pixdiff_f32(after_shot, base_f)
        ap = SCRATCH / f"m788_t{trial_i+1}_s{step_i+1}_{target}_after.png"
        after_shot.save(ap)
        row["screenshot_after"] = str(ap.relative_to(ROOT)).replace("\\", "/")
        wins_click = CAP.own_extra_windows(pid, h)
        row["own_new_windows_after_click"] = len(wins_click)
        row["menu_opened"] = bool(len(wins_click) > 0 or row["pd_after"] > BASE_STABLE_PIXDIFF)
        steps.append(f"t{trial_i+1}s{step_i+1}:verify_menu_opened")
        steps.append(f"t{trial_i+1}s{step_i+1}:esc_close")
        pyautogui.press("esc")
        time.sleep(0.6)
        wins_esc = CAP.own_extra_windows(pid, h)
        row["wins_after_esc"] = len(wins_esc)
        # restore loop <=3
        restore_attempts = 0
        wins2 = []
        restore_shot = None
        pd_restore = None
        restored_ok = False
        while restore_attempts < 3:
            restore_attempts += 1
            vis2 = CAP.own_extra_windows(pid, h)
            if vis2:
                try:
                    pyautogui.press("esc")
                    time.sleep(0.5)
                except Exception:
                    pass
                vis2 = CAP.own_extra_windows(pid, h)
                for oh in vis2:
                    try:
                        win32gui.PostMessage(oh, win32con.WM_CLOSE, 0, 0)
                    except Exception:
                        pass
                if vis2:
                    time.sleep(0.4)
            if win32gui.GetForegroundWindow() != h:
                try:
                    CAP.ensure_fg_retry(h, tries=2, sleep_s=0.4)
                except Exception:
                    pass
            try:
                pyautogui.moveTo(1280, 720)
            except Exception:
                pass
            time.sleep(1.0)
            wins2 = CAP.own_extra_windows(pid, h)
            restore_shot = pyautogui.screenshot().convert("RGB")
            pd_restore = M767.M720.pixdiff_f32(restore_shot, base_f)
            fg_ok = bool(win32gui.GetForegroundWindow() == h)
            restored_ok = bool(len(wins2) == 0 and pd_restore < RESTORE_PIXDIFF and fg_ok)
            if restored_ok:
                break
            if restore_attempts < 3:
                try:
                    pyautogui.press("esc")
                except Exception:
                    pass
                time.sleep(0.6)
        rp = SCRATCH / f"m788_t{trial_i+1}_s{step_i+1}_{target}_restore.png"
        if restore_shot is not None:
            restore_shot.save(rp)
            row["screenshot_restore"] = str(rp.relative_to(ROOT)).replace("\\", "/")
        row["restore_attempts"] = restore_attempts
        row["pd_restore"] = pd_restore
        row["new_windows_after_close"] = len(wins2)
        row["foreground_after_restore"] = bool(win32gui.GetForegroundWindow() == h)
        row["restored"] = restored_ok
        steps.append(f"t{trial_i+1}s{step_i+1}:restore_attempt_{restore_attempts}")
        # non-own new window strict guard
        after_wins = CAP.visible_windows()
        own_pids = set(M.tree_pids(proc.pid))
        nonown_new = []
        for hh, info in after_wins.items():
            if hh in before_wins:
                continue
            if info.get("pid") in own_pids:
                continue
            nonown_new.append({"hwnd": hh, **info})
        row["nonown_new_windows"] = nonown_new
        if nonown_new:
            row["guard_violation"] = True
            for w in nonown_new:
                try:
                    if "安全" in (w.get("title") or "") or "Security" in (w.get("title") or ""):
                        win32gui.PostMessage(w["hwnd"], win32con.WM_CLOSE, 0, 0)
                except Exception:
                    pass
        steps.append(f"t{trial_i+1}s{step_i+1}:nonown_guard")
        row["strict"] = bool(row["pred_in_gt"] and row["menu_opened"] and row["restored"])
        if not row["strict"]:
            if not row["menu_opened"]:
                row["failure_reasons"].append("menu_not_opened")
            if not row["restored"]:
                row["failure_reasons"].append("not_restored")
        row["steps_count"] = len(steps)
        row["seconds"] = round(time.time() - t0, 2)
    except Exception as e:
        row["error"] = repr(e)
        row["failure_reasons"].append("exception")
        row["seconds"] = round(time.time() - t0, 2)
        try:
            pyautogui.press("esc")
        except Exception:
            pass
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.dry_run:
        dry_run()
        return

    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    assert M787_PREREG.exists(), "M787_PREREG missing"
    state_v, budget = load_state()
    try:
        probe = pyautogui.screenshot()
        probe_size = list(probe.size)
    except Exception as e:
        write_abort("desktop_unavailable", f"desktop screenshot failed: {e!r}", t_all)
        return
    if tuple(probe_size) != (W0, H0):
        write_abort("desktop_unexpected_size", f"desktop size {probe_size} != {(W0, H0)}", t_all,
                    {"meta": {"desktop_probe_size": probe_size, "state_version_before": state_v,
                              "budget_before": budget, "no_training": True, "no_collection": True,
                              "no_live": True, "desktop_untouched": True,
                              "note": "M788 abort: unexpected desktop size"}})
        return
    existing = M767.existing_npp_processes()
    if existing:
        write_abort("existing_notepadpp_process", "existing user Notepad++ process present; never touch user process", t_all,
                    {"existing": existing, "meta": {"desktop_probe_size": probe_size,
                                                    "state_version_before": state_v,
                                                    "budget_before": budget,
                                                    "no_training": True, "no_collection": True,
                                                    "no_live": True, "desktop_untouched": True,
                                                    "note": "M788 abort: existing user NPP process"}})
        return

    model, vocab, vmap, ck = M767.load_model()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(dev).eval()
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] {M767.CKPT.name} params={n_params} vocab={len(vocab)} dev={dev}", flush=True)

    txt_path = SCRATCH / "m788_live_doc.txt"
    lines = [f"M788 multi-step doc line {i:02d}: reversible menu sequence" for i in range(1, 9)]
    txt_path.write_text("\n".join(lines) + "\r\n", encoding="utf-8")

    before_all_wins = CAP.visible_windows()
    trials = []
    errors = []
    launched_pids = []
    guard_violations = 0
    nonown_total = 0
    for ti in range(TRIALS):
        t_tr = time.time()
        proc = None
        row = {
            "trial": ti + 1, "trial_strict": False, "steps": [],
            "failure_reasons": [], "errors": [], "success": False,
        }
        steps_list = []
        trial_steps = []
        try:
            existing = M767.existing_npp_processes()
            if existing:
                row["error"] = "existing_notepadpp_process_before_trial"
                errors.append({"trial": ti + 1, "error": row["error"], "existing": existing})
                trials.append(row)
                break
            # write own temp doc per trial (previous trial deletes it after verification)
            txt_path.write_text("\n".join(lines) + "\r\n", encoding="utf-8")
            before_wins = CAP.visible_windows()
            proc = subprocess.Popen([str(M.APPS["notepadpp"]), "-multiInst", "-nosession", str(txt_path)])
            launched_pids.append(proc.pid)
            steps_list.append("launch_own_npp")
            hwnd = M.wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)
            if hwnd is None:
                for oh, ot, oc in M.hwnds_for(proc.pid):
                    if "notepad" in ((ot or "") + " " + (oc or "")).lower():
                        hwnd = (oh, ot, oc)
                        break
            if hwnd is None:
                row["error"] = "window_not_found"
                raise RuntimeError("window_not_found")
            h, title, cls = hwnd
            row["title"] = title
            row["class"] = cls
            try:
                win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
                time.sleep(0.7)
            except Exception:
                pass
            steps_list.append("maximize")
            ok_fg, fg_tries = CAP.ensure_fg_retry(h, tries=3, sleep_s=0.5)
            row["foreground_tries"] = fg_tries
            if not ok_fg or win32gui.GetForegroundWindow() != h:
                row["error"] = "window_not_foreground"
                raise RuntimeError("window_not_foreground")
            time.sleep(0.8)
            steps_list.append("ensure_fg")
            trial_strict = True
            for si, target in enumerate(SEQUENCE):
                step_row = run_step(model, vmap, dev, proc, h, ti, si, target, steps_list, trial_steps)
                trial_steps.append(step_row)
                row["failure_reasons"].extend(
                    [f"step{si+1}:{target}:{x}" for x in step_row.get("failure_reasons", [])])
                if step_row.get("guard_violation"):
                    guard_violations += 1
                    nonown_total += len(step_row.get("nonown_new_windows") or [])
                if step_row.get("error"):
                    row["errors"].append(f"step{si+1}:{step_row['error']}")
                    errors.append({"trial": ti + 1, "step": si + 1, "target": target,
                                   "error": step_row["error"]})
                if not step_row.get("strict"):
                    trial_strict = False
                print(f"[trial {ti+1}/{TRIALS} step {si+1}/5 {target}] pred={step_row.get('pred_xy')} "
                      f"in_gt={step_row.get('pred_in_gt')} in_client={step_row.get('pred_in_client')} "
                      f"menu={step_row.get('menu_opened')} restored={step_row.get('restored')} "
                      f"strict={step_row.get('strict')} pd_r={step_row.get('pd_restore')} "
                      f"infer={step_row.get('infer_seconds')}s err={step_row.get('error')} "
                      f"fail={step_row.get('failure_reasons')}", flush=True)
                if not step_row.get("strict") and step_row.get("error"):
                    break
                if not (step_row.get("pred_in_gt") and step_row.get("pred_in_client")):
                    # no blind click; stop sequence for this trial
                    break
            row["steps"] = trial_steps
            row["trial_strict"] = bool(trial_strict and len(trial_steps) == len(SEQUENCE))
            row["success"] = row["trial_strict"]
            # kill own NPP / temp cleanup
            try:
                M.kill_tree(proc.pid)
            except Exception:
                pass
            steps_list.append("kill_own_npp")
            time.sleep(0.6)
            try:
                txt_path.unlink(missing_ok=True)
                row["temp_txt_removed"] = not txt_path.exists()
            except Exception:
                row["temp_txt_removed"] = False
            steps_list.append("delete_scratch")
            time.sleep(0.3)
            row["npp_processes_after_trial"] = M767.existing_npp_processes()
            own_vis = []
            for hh, info in CAP.visible_windows().items():
                if "notepad" in ((info.get("title") or "") + " " + (info.get("class") or "")).lower():
                    own_vis.append({"hwnd": hh, **info})
            row["own_visible_windows_after_trial"] = own_vis
            row["cleanup_ok_trial"] = bool(row["temp_txt_removed"] and len(row["npp_processes_after_trial"]) == 0 and len(own_vis) == 0)
            row["steps_count"] = len(steps_list)
            row["step_actions"] = steps_list
            row["seconds"] = round(time.time() - t_tr, 2)
            print(f"[trial {ti+1}/{TRIALS}] trial_strict={row['trial_strict']} "
                  f"steps_ok={sum(1 for s in trial_steps if s.get('strict'))}/{len(SEQUENCE)} "
                  f"steps_count={row['steps_count']} sec={row['seconds']} "
                  f"cleanup_trial={row['cleanup_ok_trial']} fail={row['failure_reasons']}", flush=True)
        except Exception as e:
            row["error"] = repr(e)
            errors.append({"trial": ti + 1, "error": repr(e)})
            row["seconds"] = round(time.time() - t_tr, 2)
            if "steps_count" not in row:
                row["steps_count"] = len(steps_list)
            print(f"[trial {ti+1}/{TRIALS}] ERROR {e!r}", flush=True)
        finally:
            if proc is not None:
                try:
                    M.kill_tree(proc.pid)
                except Exception:
                    pass
                time.sleep(0.5)
            try:
                txt_path.unlink(missing_ok=True)
            except Exception:
                pass
        trials.append(row)

    # cleanup global
    time.sleep(0.4)
    alive = []
    for pid in launched_pids:
        try:
            if psutil.pid_exists(pid):
                alive.append(pid)
        except Exception:
            pass
    npp_left = M767.existing_npp_processes()
    after_all_wins = CAP.visible_windows()
    global_nonown_new = []
    for hh, info in after_all_wins.items():
        if hh in before_all_wins:
            continue
        title_class = ((info.get("title") or "") + " " + (info.get("class") or "")).lower()
        if "notepad" in title_class:
            continue
        global_nonown_new.append({"hwnd": hh, **info})
    if global_nonown_new:
        nonown_total += len(global_nonown_new)
        guard_violations += 1
    temp_left = [str(p) for p in SCRATCH.glob("m788_live_doc.txt")]
    global_cleanup_ok = bool(len(alive) == 0 and len(npp_left) == 0 and len(temp_left) == 0 and len(global_nonown_new) == 0)
    trial_cleanup_ok = all(r.get("cleanup_ok_trial", False) for r in trials)
    cleanup_ok = bool(global_cleanup_ok and trial_cleanup_ok)

    all_steps = [s for r in trials for s in r.get("steps", [])]
    total_steps = len(all_steps)
    trials_full = sum(1 for r in trials if r.get("trial_strict"))
    step_strict = sum(1 for s in all_steps if s.get("strict"))
    restored_steps = sum(1 for s in all_steps if s.get("restored"))
    pic_steps = sum(1 for s in all_steps if s.get("pred_in_client"))
    pig_steps = sum(1 for s in all_steps if s.get("pred_in_gt"))
    opened_steps = sum(1 for s in all_steps if s.get("menu_opened"))
    infer_vals = [s.get("infer_seconds") for s in all_steps if s.get("infer_seconds") is not None]
    by_target = {}
    for t in SEQUENCE:
        sub = [s for s in all_steps if s.get("target") == t]
        by_target[t] = {
            "n": len(sub), "strict": sum(1 for s in sub if s.get("strict")),
            "restored": sum(1 for s in sub if s.get("restored")),
            "pred_in_gt": sum(1 for s in sub if s.get("pred_in_gt")),
            "pred_xy": [s.get("pred_xy") for s in sub],
            "pd_restore": [s.get("pd_restore") for s in sub],
            "infer_seconds": [s.get("infer_seconds") for s in sub],
        }
    criteria = {
        "gate_m787_prereg_exists": True,
        "trials_completed_3": bool(len(trials) == TRIALS),
        "no_training_no_collection": True,
        "trials_full_5step_strict_ge_2": bool(trials_full >= 2),
        "step_strict_ge_14_of_15": bool(step_strict >= 14 and total_steps == 15),
        "restored_eq_15": bool(restored_steps == 15),
        "pred_in_client_eq_15": bool(pic_steps == 15),
        "menu_opened_ge_14": bool(opened_steps >= 14),
        "cleanup_ok": cleanup_ok,
        "guard_violations_zero": bool(guard_violations == 0),
        "nonown_new_windows_zero": bool(nonown_total == 0),
        "errors_empty": bool(len(errors) == 0),
    }
    verdict = "788-ok" if all(criteria.values()) else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": (
                "M788 Notepad++ 5-step reversible menu sequence guarded live (0 training/0 collection; "
                "1 live session; fallback after M786 Firefox partial): single frozen M765 recipe v2 checkpoint "
                "policy_gui_ground_m765_npp_v2.pt (V_task=12, 188,588 params, split=fresh; no training/fine-tune); "
                "own NPP -multiInst -nosession + own scratch ASCII doc m788_live_doc.txt; per trial same own "
                "NPP/doc sequential 5 steps fixed order File -> Edit -> Search -> View -> Settings (3 trials x5 = "
                "15 sequential steps); each step baseline double-screenshot stability max5/0.6s/pd<=0.01 -> "
                "screenshot-only M749/M736/M754 sliding raw_max stride128x96 cell4px 512x288 mask [2,0,2558,1390] "
                "predict target menu (GT scoring File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,"
                "23,41,19]/Settings[302,23,60,19]; no blind click if pred not in GT/client) -> click pred -> wait "
                "1.2s verify menu opened (popup/extra or pd_after>0.01) -> Esc -> restore loop<=3 no own new "
                "windows/no visible menu/dialog/own foreground/pd_restore<0.05 -> next step same NPP/doc; own "
                "kill_tree/temp delete/cleanup/guard0/nonown0/errors[]; clipboard not used."
            ),
            "seconds": round(time.time() - t_all, 1),
            "state_version_before": state_v,
            "budget_before": budget,
            "no_training": True, "no_collection": True,
            "desktop_probe_size": probe_size,
            "checkpoint": str(M767.CKPT.relative_to(ROOT)).replace("\\", "/"),
            "checkpoint_bytes": M767.CKPT.stat().st_size,
            "arch": ck.get("arch"), "params": n_params, "vocab_size": len(vocab),
            "split": ck.get("split"),
            "trials": TRIALS, "sequence": SEQUENCE, "steps_total": TRIALS * len(SEQUENCE),
            "gt_rects": GT_RECTS, "mask_rect": M767.NPP_MASK_RECT,
            "base_stable_pixdiff": BASE_STABLE_PIXDIFF,
            "restore_pixdiff_threshold": RESTORE_PIXDIFF,
            "criteria": criteria,
            "summary": {
                "trials_full_5step_strict": trials_full,
                "total_steps": total_steps,
                "step_strict_success": step_strict,
                "restored_steps": restored_steps,
                "pred_in_client_steps": pic_steps,
                "pred_in_gt_steps": pig_steps,
                "menu_opened_steps": opened_steps,
                "by_target": by_target,
                "infer_seconds_min": float(min(infer_vals)) if infer_vals else None,
                "infer_seconds_max": float(max(infer_vals)) if infer_vals else None,
                "guard_violations": guard_violations,
                "nonown_new_windows_total": nonown_total,
                "errors": errors, "cleanup_ok": cleanup_ok,
                "launched_pids": launched_pids, "alive_launched_pids_after": alive,
                "npp_processes_after": npp_left, "temp_txt_left": temp_left,
                "global_nonown_new_windows": global_nonown_new,
            },
        },
        "trials": trials,
        "errors": errors,
        "summary": {
            "trials_full_5step_strict": trials_full,
            "total_steps": total_steps,
            "step_strict_success": step_strict,
            "restored_steps": restored_steps,
            "pred_in_client_steps": pic_steps,
            "pred_in_gt_steps": pig_steps,
            "menu_opened_steps": opened_steps,
            "cleanup_ok": cleanup_ok,
            "guard_violations": guard_violations,
            "nonown_new_windows_total": nonown_total,
            "errors": errors,
        },
        "verdict": verdict,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} trials_full_5step={trials_full}/{TRIALS} "
          f"step_strict={step_strict}/{total_steps} restored={restored_steps}/{total_steps} "
          f"pred_in_client={pic_steps}/{total_steps} pred_in_gt={pig_steps}/{total_steps} "
          f"menu_opened={opened_steps}/{total_steps} "
          f"guard={guard_violations} nonown={nonown_total} cleanup_ok={cleanup_ok} "
          f"errors={len(errors)} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
