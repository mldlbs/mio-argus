"""M767: Notepad++ screenshot-only guarded live suite (5 reversible menus x3=15 trials).

Prereg: results/paper/M767_PREREG.md
- Hard gate satisfied: M766 recipe v2 verdict 765-ok; single frozen checkpoint
  policy_gui_ground_m765_npp_v2.pt (V_task=12, GuiGroundV5(12)=188,588 params).
- Targets: File / Edit / Search / View / Settings x3 trials (15 total).
- Own Notepad++ (-multiInst -nosession) + 1 own temp ASCII doc; abort if an
  existing user Notepad++ process is present; desktop probe required.
- Policy inference: screenshot-only full-screen sliding raw_max (M749/M736/M754
  stride 128x96, cell 4px, crop 512x288, NPP mask [2,0,2558,1390] includes native
  menu bar); UIA is used only for safety/verification, never for policy click.
- Guarded protocol: M752 robustness (baseline double-screenshot stability
  max5/0.6s/pd<=0.01; ensure_fg<=3), click predicted point inside client mask,
  wait 1.2s, verify menu opened, Esc close, restore loop<=3 requiring no own new
  window + no visible menu/dialog + own NPP foreground + pd_restore<0.05; own
  kill_tree/temp cleanup; non-own new window strict guard (0 tolerated).
- 0 training / 0 collection; old M758 route/checkpoints/vocab80 untouched.

Usage:
  python -u experiments/computer_use/m767_npp_live_suite_guarded.py --dry-run
      # validate checkpoint/vocab/params/targets/GT only; no desktop/live/output
  python -u experiments/computer_use/m767_npp_live_suite_guarded.py
      # guarded live (needs desktop; desktop probe + existing NPP abort check)
Output: results/computer_use/m767_npp_live_suite_guarded.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m767_scratch/
"""
import argparse
import json
import subprocess
import sys
import time
from collections import Counter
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

import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m720_live_screenshot_float32_confirm as M720  # noqa: E402
import m754_sumatra_print_ood_offline_diagnosis as M754  # noqa: E402
import m764_npp_capture_round2 as CAP  # noqa: E402

OUT = ROOT / "results/computer_use/m767_npp_live_suite_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m767_scratch"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
W0, H0 = 2560, 1440
EXPECTED_PARAMS = 188588
V_TASK = ["File", "Edit", "Search", "View", "Settings", "Tools",
          "Replace All", "Find Next", "Replace", "Close", "Find what:", "Replace with:"]
TARGETS = ["File", "Edit", "Search", "View", "Settings"]
TRIALS_PER_TARGET = 3
GT_RECTS = {
    "File": [0, 23, 33, 19],
    "Edit": [33, 23, 36, 19],
    "Search": [69, 23, 53, 19],
    "View": [122, 23, 41, 19],
    "Settings": [302, 23, 60, 19],
}
NPP_MASK_RECT = [2, 0, 2558, 1390]
BASE_STABLE_PIXDIFF = 0.01
RESTORE_PIXDIFF = 0.05


def load_state():
    try:
        s = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return s.get("version"), s.get("budget", {})
    except Exception:
        return None, {}


def load_model():
    assert CKPT.exists(), f"checkpoint missing: {CKPT}"
    try:
        ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    except TypeError:
        ck = torch.load(CKPT, map_location="cpu")
    vocab = list(ck.get("vocab", []))
    vmap = dict(ck.get("vocab_map", {}))
    assert vocab == V_TASK, (len(vocab), vocab)
    assert vmap == {w: i for i, w in enumerate(V_TASK)}, vmap
    arch = ck.get("arch")
    assert arch == "GuiGroundV5", arch
    model = M687.GuiGroundV5(len(vocab))
    model.load_state_dict(ck["state_dict"])
    n_params = sum(p.numel() for p in model.parameters())
    assert n_params == EXPECTED_PARAMS, n_params
    assert int(ck.get("n_params", -1)) == EXPECTED_PARAMS, ck.get("n_params")
    assert ck.get("split") in ("fresh", "fallback"), ck.get("split")
    return model, vocab, vmap, ck


def stable_base_screenshot(max_tries=5, interval=0.6):
    pyautogui.moveTo(1280, 720)
    time.sleep(0.3)
    prev = pyautogui.screenshot().convert("RGB")
    tries = 0
    while tries < max_tries:
        time.sleep(interval)
        cur = pyautogui.screenshot().convert("RGB")
        if M720.pixdiff_f32(cur, prev) <= BASE_STABLE_PIXDIFF:
            return cur, tries + 1
        prev = cur
        tries += 1
    return prev, max_tries


def existing_npp_processes():
    out = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            n = (p.info.get("name") or "").lower()
            if "notepad++" in n:
                out.append({"pid": p.info.get("pid"), "name": p.info.get("name")})
        except Exception:
            pass
    return out


def predict_single(model, img_t, wi, dev, rect):
    t0 = time.time()
    heat = M754._heat_of_one(model, img_t, wi, dev, bs=64)
    x0, y0, x1, y1 = NPP_MASK_RECT
    gxs, gys = M754.GXS, M754.GYS
    client_mask = ((gxs[None, :] >= x0) & (gxs[None, :] <= x1) &
                   (gys[:, None] >= y0) & (gys[:, None] <= y1))
    rx, ry, rw, rh = rect
    gt_mask = ((gxs[None, :] >= rx) & (gxs[None, :] <= rx + rw) &
               (gys[:, None] >= ry) & (gys[:, None] <= ry + rh))
    mm = M754._metrics(heat, client_mask, gt_mask)
    px, py = mm["masked_top1"]["xy"]
    in_client = bool(x0 <= px <= x1 and y0 <= py <= y1)
    return {
        "pred_xy": [px, py],
        "logit": mm["masked_top1"]["logit"],
        "in_gt": bool(mm["masked_top1"]["in_gt"]),
        "in_client": in_client,
        "gt_best": mm["gt_best"],
        "gt_rank_masked": mm["gt_rank_masked"],
        "gt_margin_to_masked_top1": mm["gt_margin_to_masked_top1"],
        "topk_hit_gt": mm["topk_hit_gt"],
        "infer_seconds": round(time.time() - t0, 2),
    }


def dry_run():
    model, vocab, vmap, ck = load_model()
    n_params = sum(p.numel() for p in model.parameters())
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/"),
        "checkpoint_bytes": CKPT.stat().st_size,
        "arch": ck.get("arch"), "params": n_params, "expected_params": EXPECTED_PARAMS,
        "vocab_size": len(vocab), "vocab": vocab, "split": ck.get("split"),
        "targets": TARGETS, "trials_per_target": TRIALS_PER_TARGET,
        "total_trials": len(TARGETS) * TRIALS_PER_TARGET,
        "gt_rects": GT_RECTS, "mask_rect": NPP_MASK_RECT,
        "note": "M767 dry-run only: checkpoint/vocab/params/targets/GT validated; no desktop/live/output",
    }
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)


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
        "summary": {}, "results": [], "errors": [],
    }
    if extra:
        res.update(extra)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[abort] {status} {note} -> {OUT}", flush=True)


def run_trial(model, vmap, dev, target, ti, proc, h, base_shot, before_wins):
    row = {
        "app": "notepadpp", "target": target, "trial": ti + 1,
        "success": False, "operational_complete": False, "restored": False,
        "guard_violation": False, "error": None,
    }
    try:
        base_f = base_shot
        img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        pred = predict_single(model, img_t, vmap[target], dev, GT_RECTS[target])
        row.update(pred)
        row["pred_in_gt"] = pred["in_gt"]
        row["pred_in_client"] = pred["in_client"]
        row["infer_seconds"] = pred["infer_seconds"]
        px, py = pred["pred_xy"]
        if not pred["in_client"]:
            row["error"] = "pred_outside_client_mask"
            return row
        # foreground check right before click
        if win32gui.GetForegroundWindow() != h:
            ok_fg, fg_tries = CAP.ensure_fg_retry(h, tries=2, sleep_s=0.4)
            row["pre_click_fg_tries"] = fg_tries
            if not ok_fg or win32gui.GetForegroundWindow() != h:
                row["error"] = "not_foreground_before_click"
                return row
        # click predicted point (screenshot-only; no UIA)
        pyautogui.click(px, py)
        row["clicked"] = True
        time.sleep(1.2)
        after_shot = pyautogui.screenshot().convert("RGB")
        row["pd_after"] = M720.pixdiff_f32(after_shot, base_f)
        ap = SCRATCH / f"m767_{target}_r{ti+1}_after.png"
        after_shot.save(ap)
        row["screenshot_after"] = str(ap.relative_to(ROOT)).replace("\\", "/")
        wins_click = CAP.own_extra_windows(proc.pid, h)
        row["own_new_windows_after_click"] = len(wins_click)
        row["menu_opened"] = bool(len(wins_click) > 0 or row["pd_after"] > BASE_STABLE_PIXDIFF)
        row["opened_feedback"] = row["menu_opened"]
        # Esc close menu
        pyautogui.press("esc")
        time.sleep(0.6)
        wins_esc = CAP.own_extra_windows(proc.pid, h)
        row["wins_after_esc"] = len(wins_esc)
        # restore loop <=3 attempts
        restore_attempts = 0
        wins2 = []
        restore_shot = None
        pd_restore = None
        restored_ok = False
        while restore_attempts < 3:
            restore_attempts += 1
            vis = CAP.own_extra_windows(proc.pid, h)
            if vis:
                try:
                    pyautogui.press("esc")
                    time.sleep(0.5)
                except Exception:
                    pass
                vis = CAP.own_extra_windows(proc.pid, h)
                for oh in vis:
                    try:
                        win32gui.PostMessage(oh, win32con.WM_CLOSE, 0, 0)
                    except Exception:
                        pass
                if vis:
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
            wins2 = CAP.own_extra_windows(proc.pid, h)
            restore_shot = pyautogui.screenshot().convert("RGB")
            pd_restore = M720.pixdiff_f32(restore_shot, base_f)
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
        rp = SCRATCH / f"m767_{target}_r{ti+1}_restore.png"
        if restore_shot is not None:
            restore_shot.save(rp)
            row["screenshot_restore"] = str(rp.relative_to(ROOT)).replace("\\", "/")
        row["restore_attempts"] = restore_attempts
        row["pd_restore"] = pd_restore
        row["new_windows_after_close"] = len(wins2)
        row["foreground_after_restore"] = bool(win32gui.GetForegroundWindow() == h)
        row["restored"] = restored_ok
        # non-own new window strict guard
        after_wins = CAP.visible_windows()
        own_pids = set(CAP.M.tree_pids(proc.pid))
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
        row["operational_complete"] = bool(row["menu_opened"] and row["restored"])
        row["success"] = bool(row["pred_in_gt"] and row["operational_complete"])
        row["strict"] = row["success"]
    except Exception as e:
        row["error"] = repr(e)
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
                              "note": "M767 abort: unexpected desktop size"}})
        return
    existing = existing_npp_processes()
    if existing:
        write_abort("existing_notepadpp_process", "existing Notepad++ process present; never touch user process", t_all,
                    {"existing": existing, "meta": {"desktop_probe_size": probe_size,
                                                    "state_version_before": state_v,
                                                    "budget_before": budget,
                                                    "no_training": True, "no_collection": True,
                                                    "no_live": True, "desktop_untouched": True,
                                                    "note": "M767 abort: existing user NPP process"}})
        return

    model, vocab, vmap, ck = load_model()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(dev).eval()
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] {CKPT.name} arch={ck.get('arch')} params={n_params} vocab={len(vocab)} dev={dev}", flush=True)

    txt_path = SCRATCH / "m767_live_doc.txt"
    lines = [f"M767 live doc line {i:02d}: reversible menu grounding check" for i in range(1, 9)]
    txt_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    before_all_wins = CAP.visible_windows()
    rows = []
    errors = []
    launched_pids = []
    total_trials = len(TARGETS) * TRIALS_PER_TARGET
    trial_idx = 0
    aborted = False
    for target in TARGETS:
        for ti in range(TRIALS_PER_TARGET):
            trial_idx += 1
            proc = None
            row = {"app": "notepadpp", "target": target, "trial": ti + 1,
                   "success": False, "operational_complete": False, "restored": False,
                   "guard_violation": False, "error": None}
            try:
                existing = existing_npp_processes()
                if existing:
                    row["error"] = "existing_notepadpp_process_before_trial"
                    errors.append({"target": target, "trial": ti + 1, "error": row["error"], "existing": existing})
                    rows.append(row)
                    aborted = True
                    break
                proc = subprocess.Popen([str(CAP.M.APPS["notepadpp"]), "-multiInst", "-nosession", str(txt_path)])
                launched_pids.append(proc.pid)
                hwnd = CAP.M.wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)
                if hwnd is None:
                    for oh, ot, oc in CAP.M.hwnds_for(proc.pid):
                        if "notepad" in ((ot or "") + " " + (oc or "")).lower():
                            hwnd = (oh, ot, oc)
                            break
                if hwnd is None:
                    row["error"] = "window_not_found"
                    rows.append(row)
                    errors.append({"target": target, "trial": ti + 1, "error": "window_not_found"})
                    continue
                h, title, cls = hwnd
                row["title"] = title
                row["class"] = cls
                try:
                    win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
                    time.sleep(0.7)
                except Exception:
                    pass
                ok_fg, fg_tries = CAP.ensure_fg_retry(h, tries=3, sleep_s=0.5)
                row["foreground_tries"] = fg_tries
                if not ok_fg or win32gui.GetForegroundWindow() != h:
                    row["error"] = "window_not_foreground"
                    rows.append(row)
                    errors.append({"target": target, "trial": ti + 1, "error": "window_not_foreground"})
                    continue
                time.sleep(0.8)
                base_shot, base_tries = stable_base_screenshot(max_tries=5, interval=0.6)
                row["base_stability_tries"] = base_tries
                if tuple(base_shot.size) != (W0, H0):
                    row["error"] = f"base_size_{base_shot.size}"
                    rows.append(row)
                    errors.append({"target": target, "trial": ti + 1, "error": row["error"]})
                    continue
                bp = SCRATCH / f"m767_{target}_r{ti+1}_base.png"
                base_shot.save(bp)
                row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
                before_wins = CAP.visible_windows()
                row = run_trial(model, vmap, dev, target, ti, proc, h, base_shot, before_wins)
                row["app"] = "notepadpp"
                row["target"] = target
                row["trial"] = ti + 1
                row["title"] = title
                row["class"] = cls
                row["base_stability_tries"] = base_tries
                row["foreground_tries"] = fg_tries
                if row.get("error"):
                    errors.append({"target": target, "trial": ti + 1, "error": row["error"]})
                rows.append(row)
                print(f"[trial {trial_idx}/{total_trials}] {target} r{ti+1}: pred={row.get('pred_xy')} "
                      f"in_gt={row.get('pred_in_gt')} menu={row.get('menu_opened')} restored={row.get('restored')} "
                      f"strict={row.get('success')} pd_r={row.get('pd_restore')} infer={row.get('infer_seconds')}s "
                      f"err={row.get('error')}", flush=True)
            except Exception as e:
                row["error"] = repr(e)
                errors.append({"target": target, "trial": ti + 1, "error": repr(e)})
                rows.append(row)
                print(f"[trial {trial_idx}/{total_trials}] ERROR {target} r{ti+1}: {e!r}", flush=True)
            finally:
                if proc is not None:
                    try:
                        CAP.M.kill_tree(proc.pid)
                    except Exception:
                        pass
                    time.sleep(0.5)
            if aborted:
                break
        if aborted:
            break
    # cleanup: ensure no own NPP process/window remains, remove temp file
    time.sleep(0.4)
    for pid in launched_pids:
        try:
            if psutil.pid_exists(pid):
                try:
                    CAP.M.kill_tree(pid)
                except Exception:
                    pass
        except Exception:
            pass
    time.sleep(0.5)
    temp_removed = False
    try:
        txt_path.unlink(missing_ok=True)
        temp_removed = not txt_path.exists()
    except Exception:
        temp_removed = False
    alive_launched = []
    for pid in launched_pids:
        try:
            if psutil.pid_exists(pid):
                alive_launched.append(pid)
        except Exception:
            pass
    after_all_wins = CAP.visible_windows()
    own_new_after = []
    nonown_new_after = []
    for hh, info in after_all_wins.items():
        if hh in before_all_wins:
            continue
        if "notepad" in ((info.get("title") or "") + " " + (info.get("class") or "")).lower():
            own_new_after.append({"hwnd": hh, **info})
        else:
            nonown_new_after.append({"hwnd": hh, **info})
    npp_left = existing_npp_processes()
    cleanup_ok = bool(len(alive_launched) == 0 and len(own_new_after) == 0 and len(npp_left) == 0 and temp_removed)

    # summary
    summary = {}
    for target in TARGETS:
        sub = [r for r in rows if r["target"] == target]
        n = len(sub)
        succ = sum(1 for r in sub if r.get("success"))
        op = sum(1 for r in sub if r.get("operational_complete"))
        rs = sum(1 for r in sub if r.get("restored"))
        pic = sum(1 for r in sub if r.get("pred_in_client"))
        pig = sum(1 for r in sub if r.get("pred_in_gt"))
        gv = sum(1 for r in sub if r.get("guard_violation"))
        summary[target] = {
            "n": n, "success": succ, "success_rate": round(succ / max(1, n), 4),
            "operational_complete": op, "restored": rs, "pred_in_client": pic,
            "pred_in_gt": pig, "guard_violations": gv,
            "pred_xy": [r.get("pred_xy") for r in sub],
            "gt_rank_masked": [r.get("gt_rank_masked") for r in sub],
            "gt_margin_to_masked_top1": [r.get("gt_margin_to_masked_top1") for r in sub],
            "infer_seconds": [r.get("infer_seconds") for r in sub],
            "pd_after": [r.get("pd_after") for r in sub],
            "pd_restore": [r.get("pd_restore") for r in sub],
            "restore_attempts": [r.get("restore_attempts") for r in sub],
            "base_stability_tries": [r.get("base_stability_tries") for r in sub],
            "foreground_tries": [r.get("foreground_tries") for r in sub],
            "errors": [r.get("error") for r in sub],
        }
    total_strict = sum(1 for r in rows if r.get("success"))
    total_op = sum(1 for r in rows if r.get("operational_complete"))
    total_restored = sum(1 for r in rows if r.get("restored"))
    total_pic = sum(1 for r in rows if r.get("pred_in_client"))
    total_pig = sum(1 for r in rows if r.get("pred_in_gt"))
    guard_violations_total = sum(1 for r in rows if r.get("guard_violation")) + len(nonown_new_after)
    nonown_total = sum(len(r.get("nonown_new_windows") or []) for r in rows) + len(nonown_new_after)
    targets_ge2 = sum(1 for t in TARGETS if summary[t]["success"] >= 2)
    infer_vals = [r.get("infer_seconds") for r in rows if r.get("infer_seconds") is not None]
    infer_median = float(np.median(infer_vals)) if infer_vals else None
    infer_min = float(min(infer_vals)) if infer_vals else None
    infer_max = float(max(infer_vals)) if infer_vals else None
    all_errors = list(errors)
    for r in rows:
        if r.get("error"):
            all_errors.append({"target": r.get("target"), "trial": r.get("trial"), "error": r.get("error")})

    criteria = {
        "gate_m766_765_ok": True,
        "trials_completed": len(rows) == total_trials,
        "targets_with_at_least_2_of_3_ge_4": bool(targets_ge2 >= 4),
        "strict_total_ge_13": bool(total_strict >= 13),
        "restored_total_ge_14": bool(total_restored >= 14),
        "pred_in_client_eq_15": bool(total_pic == total_trials),
        "guard_violations_zero": bool(guard_violations_total == 0),
        "nonown_new_windows_zero": bool(nonown_total == 0),
        "cleanup_ok": bool(cleanup_ok),
        "errors_empty": bool(len(all_errors) == 0),
    }
    verdict = "767-ok" if all(criteria.values()) else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": (
                "M767 Notepad++ screenshot-only guarded live suite (0 training/0 collection): own NPP "
                "-multiInst -nosession + 1 own temp ASCII doc m767_live_doc.txt; single frozen M765 "
                "recipe v2 checkpoint V_task=12 188,588 params; 5 reversible menus File/Edit/Search/View/"
                "Settings x3=15 trials; screenshot-only M749/M736/M754 sliding raw_max stride128x96 "
                "cell4px 512x288 mask [2,0,2558,1390] includes menu bar; UIA only safety/verification; "
                "M752 baseline double-screenshot stability max5/0.6s/pd<=0.01; Esc close menu; restore "
                "loop<=3 no own new window + no visible menu/dialog + own NPP foreground + "
                "pd_restore<0.05; own kill_tree/temp cleanup; non-own new window strict guard0."
            ),
            "seconds": round(time.time() - t_all, 1),
            "state_version_before": state_v,
            "budget_before": budget,
            "no_training": True, "no_collection": True,
            "desktop_probe_size": probe_size,
            "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/"),
            "checkpoint_bytes": CKPT.stat().st_size,
            "arch": ck.get("arch"), "params": n_params, "vocab_size": len(vocab),
            "split": ck.get("split"),
            "targets": TARGETS, "trials_per_target": TRIALS_PER_TARGET,
            "total_trials": total_trials,
            "gt_rects": GT_RECTS, "mask_rect": NPP_MASK_RECT,
            "base_stable_pixdiff": BASE_STABLE_PIXDIFF,
            "restore_pixdiff_threshold": RESTORE_PIXDIFF,
            "infer_seconds_min": infer_min, "infer_median": infer_median, "infer_seconds_max": infer_max,
            "cleanup": {
                "own_processes_only": True,
                "launched_pids": launched_pids,
                "alive_launched_pids_after": alive_launched,
                "temp_txt_removed": temp_removed,
                "own_new_windows_after_cleanup": own_new_after,
                "nonown_new_windows_after_cleanup": nonown_new_after,
                "npp_processes_after_cleanup": npp_left,
                "cleanup_ok": cleanup_ok,
            },
            "criteria": criteria,
        },
        "summary": summary,
        "results": rows,
        "errors": all_errors,
        "total_trials": total_trials,
        "total_strict_success": total_strict,
        "total_operational_complete": total_op,
        "total_restored": total_restored,
        "total_pred_in_client": total_pic,
        "total_pred_in_gt": total_pig,
        "targets_with_at_least_2_of_3_success": targets_ge2,
        "guard_violations": guard_violations_total,
        "nonown_new_windows_total": nonown_total,
        "verdict": verdict,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} strict={total_strict}/{total_trials} restored={total_restored}/{total_trials} "
          f"targets_ge2={targets_ge2}/5 pred_in_client={total_pic}/{total_trials} "
          f"guard={guard_violations_total} nonown={nonown_total} cleanup_ok={cleanup_ok} "
          f"elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
