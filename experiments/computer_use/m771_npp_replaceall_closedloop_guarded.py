"""M771: Notepad++ Replace All reversible multi-step disk-semantic-feedback closed loop.

Prereg: results/paper/M770_PREREG.md
- Single frozen M765 recipe v2 checkpoint policy_gui_ground_m765_npp_v2.pt
  (V_task=12, GuiGroundV5(12)=188,588 params, split=fresh; 0 training/fine-tune).
- Own Notepad++ (-multiInst -nosession) + own scratch ASCII file per trial
  (2x M770_OLD); abort if existing user Notepad++ process present; desktop
  probe 2560x1440 required.
- Screenshot-only sliding raw_max (M749/M736/M754 stride 128x96, cell 4px,
  crop 512x288, NPP mask [2,0,2558,1390]) grounds Find what: /
  Replace with: / Replace All on the Replace dialog; UIA is used only for
  safety/verification, never for policy clicks. If a predicted point is not
  in its GT rect / client mask, do not blind-click; record failure and safely
  close own dialog.
- Forward phase: Ctrl+H -> fill M770_OLD/M770_NEW via pure ASCII keyboard typing
  (Ctrl+A, pyautogui.write/_ shift helper; no clipboard) -> click grounded
  Replace All -> handle own message box (Enter/OK only) -> Esc -> Ctrl+S ->
  READ DISK: exact expected_forward (NEW=2, OLD=0).
- Reverse phase: same with Find=M770_NEW/Replace=M770_OLD -> Ctrl+S ->
  READ DISK: exact original bytes/sha256 (OLD=2, NEW=0, len equal).
- Own kill_tree -> re-read disk after kill exact original -> delete own scratch
  temp -> own cleanup/guard0/nonown0/errors[].
- 0 training/0 collection; 1 live session; 3 trials; old M758/M767/M768 and
  capstone v3.1 unchanged.

Usage:
  python -u experiments/computer_use/m771_npp_replaceall_closedloop_guarded.py --dry-run
  python -u experiments/computer_use/m771_npp_replaceall_closedloop_guarded.py
Output: results/computer_use/m771_npp_replaceall_closedloop_guarded.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m771_scratch/
"""
import argparse
import hashlib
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

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m767_npp_live_suite_guarded as M767  # noqa: E402
import m764_npp_capture_round2 as CAP  # noqa: E402

OUT = ROOT / "results/computer_use/m771_npp_replaceall_closedloop_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m771_scratch"
M770_PREREG = ROOT / "results/paper/M770_PREREG.md"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
W0, H0 = 2560, 1440
TRIALS = 3
TOKEN_OLD = "M770_OLD"
TOKEN_NEW = "M770_NEW"
ORIGINAL_TEXT = "M770_OLD alpha\r\nM770_OLD beta\r\nkeep M770 tail\r\n"
EXPECTED_FORWARD = ORIGINAL_TEXT.replace(TOKEN_OLD, TOKEN_NEW)
CONTROL_GT = {
    "Find what:": [1086, 602, 226, 21],
    "Replace with:": [1086, 631, 255, 21],
    "Replace All": [1419, 660, 137, 23],
}
CONTROL_ORDER = ["Find what:", "Replace with:", "Replace All"]
BASE_STABLE_PIXDIFF = 0.01


def load_state():
    try:
        s = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return s.get("version"), s.get("budget", {})
    except Exception:
        return None, {}


def sha256_text(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def type_ascii(text):
    """Pure ASCII keyboard typing (no clipboard); handles uppercase and underscore."""
    for ch in text:
        if ch == "_":
            pyautogui.keyDown("shift")
            pyautogui.press("-")
            pyautogui.keyUp("shift")
        else:
            pyautogui.write(ch)
        time.sleep(0.03)


def stable_shot(max_tries=5, interval=0.6, move_xy=(1280, 720)):
    pyautogui.moveTo(move_xy[0], move_xy[1])
    time.sleep(0.25)
    prev = pyautogui.screenshot().convert("RGB")
    tries = 0
    while tries < max_tries:
        time.sleep(interval)
        cur = pyautogui.screenshot().convert("RGB")
        if M767.M720.pixdiff_f32(cur, prev) <= BASE_STABLE_PIXDIFF:
            return cur, tries + 1
        prev = cur
        tries += 1
    return prev, max_tries


def find_replace_dialog(pid, main_h, timeout=5.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        extras = CAP.own_extra_windows(pid, main_h)
        for dh in extras:
            try:
                t = win32gui.GetWindowText(dh) or ""
                c = win32gui.GetClassName(dh) or ""
                if c == "#32770" or "replace" in t.lower() or "替换" in t:
                    return dh, t, c
            except Exception:
                pass
        if extras:
            dh = extras[0]
            try:
                return dh, win32gui.GetWindowText(dh) or "", win32gui.GetClassName(dh) or ""
            except Exception:
                pass
        time.sleep(0.25)
    return None


def close_own_dialog(dh, main_h):
    info = {"closed": False, "attempts": []}
    try:
        if win32gui.IsWindowVisible(dh):
            pyautogui.press("esc")
            time.sleep(0.5)
            info["attempts"].append("esc")
    except Exception:
        pass
    try:
        if win32gui.IsWindowVisible(dh):
            pyautogui.press("esc")
            time.sleep(0.4)
            info["attempts"].append("esc2")
    except Exception:
        pass
    try:
        if win32gui.IsWindowVisible(dh):
            win32gui.PostMessage(dh, win32con.WM_CLOSE, 0, 0)
            time.sleep(0.4)
            info["attempts"].append("wm_close")
    except Exception:
        pass
    try:
        info["closed"] = not bool(win32gui.IsWindowVisible(dh))
    except Exception:
        info["closed"] = False
    return info


def handle_own_message_box(pid, main_h, dh, before_wins):
    """Only handle own new dialog (e.g. Replace All result box): Enter/OK only."""
    info = {"detected": False, "title": None, "class": None, "texts": [], "closed": True, "method": None}
    extras = [h for h in CAP.own_extra_windows(pid, main_h) if h != dh]
    if not extras:
        return info
    mh = extras[0]
    info["detected"] = True
    try:
        info["title"] = win32gui.GetWindowText(mh) or ""
        info["class"] = win32gui.GetClassName(mh) or ""
    except Exception:
        pass
    try:
        cands, _, _ = M247.capture_uia(M.wrap(mh))
        info["texts"] = [str(c.get("text")) for c in cands if c.get("text")][:8]
        okb = M.find_cand(cands, ["OK", "确定", "是(Y)", "Yes", "是"], {"Button"})
        if okb is not None:
            x, y, w, h = okb["rect"]
            pyautogui.click(x + w // 2, y + h // 2)
            info["method"] = "ok_button"
        else:
            pyautogui.press("enter")
            info["method"] = "enter"
    except Exception:
        try:
            pyautogui.press("enter")
            info["method"] = "enter_except"
        except Exception:
            pass
    time.sleep(0.6)
    try:
        info["closed"] = not any(win32gui.IsWindowVisible(h) for h in [mh])
    except Exception:
        info["closed"] = False
    if not info["closed"]:
        try:
            win32gui.PostMessage(mh, win32con.WM_CLOSE, 0, 0)
            time.sleep(0.4)
            info["method"] = (info["method"] or "") + "+wm_close"
            info["closed"] = not bool(win32gui.IsWindowVisible(mh))
        except Exception:
            pass
    return info


def predict_controls(model, vmap, dev, shot):
    img_t = torch.from_numpy(np.asarray(shot).copy()).permute(2, 0, 1).contiguous()
    preds = {}
    for lab in CONTROL_ORDER:
        preds[lab] = M767.predict_single(model, img_t, vmap[lab], dev, CONTROL_GT[lab])
    return preds


def run_phase(model, vmap, dev, proc, h, trial_i, phase, find_txt, rep_txt, original_text, steps):
    """One Replace All phase. Returns info with predictions, clicks, message box, disk verify."""
    info = {
        "phase": phase, "ok": False, "find_txt": find_txt, "rep_txt": rep_txt,
        "predictions": {}, "controls_ok": {}, "clicks": {}, "message_box": None,
        "dialog": None, "dialog_closed": False, "save_ok": False,
        "disk": None, "errors": [], "failure_reasons": [],
    }
    pid = proc.pid
    try:
        if win32gui.GetForegroundWindow() != h:
            ok_fg, _ = CAP.ensure_fg_retry(h, tries=2, sleep_s=0.4)
            if not ok_fg or win32gui.GetForegroundWindow() != h:
                info["failure_reasons"].append("not_foreground_before_ctrl_h")
                return info
        steps.append(f"{phase}:ensure_fg")
        CAP.focus_editor(h)
        steps.append(f"{phase}:focus_editor")
        pyautogui.hotkey("ctrl", "h")
        steps.append(f"{phase}:ctrl_h")
        dlg = find_replace_dialog(pid, h, timeout=5.0)
        if dlg is None:
            info["failure_reasons"].append("replace_dialog_not_found")
            return info
        dh, dt, dc = dlg
        info["dialog"] = {"hwnd": dh, "title": dt, "class": dc}
        steps.append(f"{phase}:dialog_found")
        time.sleep(0.8)
        shot, stab_tries = stable_shot(max_tries=5, interval=0.6, move_xy=(2000, 1200))
        info["dialog_stability_tries"] = stab_tries
        dp = SCRATCH / f"m771_t{trial_i+1}_{phase}_dialog.png"
        shot.save(dp)
        info["screenshot_dialog"] = str(dp.relative_to(ROOT)).replace("\\", "/")
        preds = predict_controls(model, vmap, dev, shot)
        info["predictions"] = preds
        steps.append(f"{phase}:predict_3_controls")
        all_ok = True
        for lab in CONTROL_ORDER:
            p = preds[lab]
            ok = bool(p.get("in_gt") and p.get("in_client"))
            info["controls_ok"][lab] = ok
            if not ok:
                all_ok = False
                info["failure_reasons"].append(f"pred_not_in_gt_or_client:{lab}")
        if not all_ok:
            # do NOT blind click; safely close dialog and fail phase
            cl = close_own_dialog(dh, h)
            info["dialog_closed"] = cl["closed"]
            steps.append(f"{phase}:no_blind_click_safe_close")
            return info
        # fill Find what
        px, py = preds["Find what:"]["pred_xy"]
        pyautogui.click(int(round(px)), int(round(py)))
        time.sleep(0.3)
        pyautogui.hotkey("ctrl", "a")
        type_ascii(find_txt)
        steps.append(f"{phase}:click_find_type_old")
        time.sleep(0.25)
        # fill Replace with
        px2, py2 = preds["Replace with:"]["pred_xy"]
        pyautogui.click(int(round(px2)), int(round(py2)))
        time.sleep(0.3)
        pyautogui.hotkey("ctrl", "a")
        type_ascii(rep_txt)
        steps.append(f"{phase}:click_replace_with_type_new")
        time.sleep(0.25)
        # click Replace All
        pxa, pya = preds["Replace All"]["pred_xy"]
        pyautogui.click(int(round(pxa)), int(round(pya)))
        info["clicks"]["replace_all"] = [round(pxa, 1), round(pya, 1)]
        steps.append(f"{phase}:click_replace_all")
        time.sleep(1.0)
        before_wins = CAP.visible_windows()
        msg = handle_own_message_box(pid, h, dh, before_wins)
        info["message_box"] = msg
        steps.append(f"{phase}:handle_message_box")
        # close Replace dialog (Esc/own WM_CLOSE only; never click Replace/Replace All again)
        cl = close_own_dialog(dh, h)
        info["dialog_closed"] = cl["closed"]
        steps.append(f"{phase}:close_dialog")
        # ensure main window foreground before Ctrl+S
        if win32gui.GetForegroundWindow() != h:
            CAP.ensure_fg_retry(h, tries=2, sleep_s=0.4)
        if dh and win32gui.IsWindowVisible(dh):
            info["errors"].append("dialog_still_visible_before_save")
            return info
        pyautogui.hotkey("ctrl", "s")
        steps.append(f"{phase}:ctrl_s")
        time.sleep(0.7)
        # unexpected own dialog after Ctrl+S?
        extras_after_save = CAP.own_extra_windows(pid, h)
        if extras_after_save:
            info["errors"].append("unexpected_own_dialog_after_save:" + str(extras_after_save))
            for eh in extras_after_save:
                try:
                    win32gui.PostMessage(eh, win32con.WM_CLOSE, 0, 0)
                except Exception:
                    pass
            time.sleep(0.4)
            return info
        info["save_ok"] = True
        # disk verify
        p = info_disk_path = SCRATCH / f"m771_t{trial_i+1}.txt"
        raw_b = p.read_bytes()
        txt = raw_b.decode("utf-8", errors="replace")
        disk = {
            "path": str(p.relative_to(ROOT)).replace("\\", "/"),
            "bytes_len": len(raw_b), "sha256": sha256_bytes(raw_b),
            "old_count": txt.count(TOKEN_OLD), "new_count": txt.count(TOKEN_NEW),
            "text_preview": txt[:120],
        }
        if phase == "forward":
            expected = EXPECTED_FORWARD
            disk["expected_new_count"] = 2
            disk["equals_expected_forward"] = bool(txt == expected)
            info["ok"] = bool(txt == expected and disk["new_count"] == 2 and disk["old_count"] == 0)
        else:
            disk["equals_original"] = bool(raw_b == original_text.encode("utf-8"))
            disk["orig_sha256"] = sha256_text(original_text)
            info["ok"] = bool(raw_b == original_text.encode("utf-8") and disk["old_count"] == 2 and disk["new_count"] == 0)
        info["disk"] = disk
        steps.append(f"{phase}:disk_verify")
        if not info["ok"]:
            info["failure_reasons"].append(f"{phase}_disk_verify_failed")
    except Exception as e:
        info["errors"].append(repr(e))
    return info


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
    assert M770_PREREG.exists(), "M770_PREREG missing"
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "m770_prereg_exists": True,
        "checkpoint": str(M767.CKPT.relative_to(ROOT)).replace("\\", "/"),
        "checkpoint_bytes": M767.CKPT.stat().st_size,
        "arch": ck.get("arch"), "params": n_params, "expected_params": 188588,
        "vocab_size": len(vocab), "vocab": vocab, "split": ck.get("split"),
        "trials": TRIALS, "tokens": {"old": TOKEN_OLD, "new": TOKEN_NEW},
        "original_text": ORIGINAL_TEXT, "expected_forward": EXPECTED_FORWARD,
        "original_sha256": sha256_text(ORIGINAL_TEXT),
        "control_gt": CONTROL_GT,
        "mask_rect": M767.NPP_MASK_RECT,
        "note": "M771 dry-run only: checkpoint/vocab/params/controls/GT validated; no desktop/live/output",
    }
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.dry_run:
        dry_run()
        return

    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    assert M770_PREREG.exists(), "M770_PREREG missing"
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
                              "note": "M771 abort: unexpected desktop size"}})
        return
    existing = M767.existing_npp_processes()
    if existing:
        write_abort("existing_notepadpp_process", "existing user Notepad++ process present; never touch user process", t_all,
                    {"existing": existing, "meta": {"desktop_probe_size": probe_size,
                                                    "state_version_before": state_v,
                                                    "budget_before": budget,
                                                    "no_training": True, "no_collection": True,
                                                    "no_live": True, "desktop_untouched": True,
                                                    "note": "M771 abort: existing user NPP process"}})
        return

    model, vocab, vmap, ck = M767.load_model()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(dev).eval()
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] {M767.CKPT.name} params={n_params} vocab={len(vocab)} dev={dev}", flush=True)

    before_all_wins = CAP.visible_windows()
    trials = []
    errors = []
    launched_pids = []
    guard_violations = 0
    nonown_total = 0
    for ti in range(TRIALS):
        t_tr = time.time()
        path = SCRATCH / f"m771_t{ti+1}.txt"
        proc = None
        row = {
            "trial": ti + 1, "success": False, "forward_ok": False, "reverse_ok": False,
            "after_kill_ok": False, "error": None, "errors": [], "failure_reasons": [],
            "steps": [], "prediction_list": [],
        }
        try:
            existing = M767.existing_npp_processes()
            if existing:
                row["error"] = "existing_notepadpp_process_before_trial"
                errors.append({"trial": ti + 1, "error": row["error"], "existing": existing})
                trials.append(row)
                break
            path.write_bytes(ORIGINAL_TEXT.encode("utf-8"))
            row["original_sha256"] = sha256_text(ORIGINAL_TEXT)
            row["original_len"] = len(ORIGINAL_TEXT.encode("utf-8"))
            before_wins = CAP.visible_windows()
            proc = subprocess.Popen([str(M.APPS["notepadpp"]), "-multiInst", "-nosession", str(path)])
            launched_pids.append(proc.pid)
            steps = row["steps"]
            steps.append("launch_own_npp")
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
            steps.append("maximize")
            ok_fg, fg_tries = CAP.ensure_fg_retry(h, tries=3, sleep_s=0.5)
            row["foreground_tries"] = fg_tries
            if not ok_fg or win32gui.GetForegroundWindow() != h:
                row["error"] = "window_not_foreground"
                raise RuntimeError("window_not_foreground")
            time.sleep(0.8)
            steps.append("ensure_fg")
            base_shot, base_tries = stable_shot(max_tries=5, interval=0.6, move_xy=(1280, 720))
            row["base_stability_tries"] = base_tries
            bp = SCRATCH / f"m771_t{ti+1}_base.png"
            base_shot.save(bp)
            row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
            steps.append("base_stable")
            # forward phase
            fwd = run_phase(model, vmap, dev, proc, h, ti, "forward", TOKEN_OLD, TOKEN_NEW, ORIGINAL_TEXT, steps)
            row["forward"] = fwd
            row["forward_ok"] = bool(fwd.get("ok"))
            # reverse phase (run even if forward failed, to keep 6 Replace All predictions; trial success still requires both)
            rev = run_phase(model, vmap, dev, proc, h, ti, "reverse", TOKEN_NEW, TOKEN_OLD, ORIGINAL_TEXT, steps)
            row["reverse"] = rev
            row["reverse_ok"] = bool(rev.get("ok"))
            row["success"] = bool(row["forward_ok"] and row["reverse_ok"])
            for phase_name, ph in (("forward", fwd), ("reverse", rev)):
                for lab in CONTROL_ORDER:
                    p = ph.get("predictions", {}).get(lab)
                    if p:
                        row["prediction_list"].append({
                            "phase": phase_name, "label": lab, "pred_xy": p.get("pred_xy"),
                            "in_gt": p.get("in_gt"), "in_client": p.get("in_client"),
                            "logit": p.get("logit"), "gt_rank_masked": p.get("gt_rank_masked"),
                            "gt_margin_to_masked_top1": p.get("gt_margin_to_masked_top1"),
                            "infer_seconds": p.get("infer_seconds"),
                        })
            row["failure_reasons"] = (fwd.get("failure_reasons", []) + rev.get("failure_reasons", []))
            row["errors"] = (fwd.get("errors", []) + rev.get("errors", []))
            row["trial_errors"] = list(row["errors"])
            if row["trial_errors"]:
                errors.extend({"trial": ti + 1, "error": e} for e in row["trial_errors"])
            # kill own NPP and verify disk after kill
            try:
                M.kill_tree(proc.pid)
            except Exception:
                pass
            steps.append("kill_own_npp")
            time.sleep(0.6)
            try:
                after_txt = path.read_bytes()
                row["after_kill"] = {
                    "bytes_len": len(after_txt), "sha256": sha256_bytes(after_txt),
                    "equals_original": bool(after_txt == ORIGINAL_TEXT.encode("utf-8")),
                    "old_count": after_txt.decode("utf-8", errors="replace").count(TOKEN_OLD),
                    "new_count": after_txt.decode("utf-8", errors="replace").count(TOKEN_NEW),
                }
                row["after_kill_ok"] = bool(after_txt == ORIGINAL_TEXT.encode("utf-8"))
            except Exception as e:
                row["after_kill"] = {"error": repr(e)}
                row["after_kill_ok"] = False
            steps.append("after_kill_disk_verify")
            # non-own new window guard
            after_wins = CAP.visible_windows()
            own_pids = {proc.pid}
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
                guard_violations += 1
                nonown_total += len(nonown_new)
                for w in nonown_new:
                    try:
                        if "安全" in (w.get("title") or "") or "Security" in (w.get("title") or ""):
                            win32gui.PostMessage(w["hwnd"], win32con.WM_CLOSE, 0, 0)
                    except Exception:
                        pass
            else:
                row["guard_violation"] = False
            # delete own temp scratch file
            try:
                path.unlink(missing_ok=True)
                row["temp_txt_removed"] = not path.exists()
            except Exception:
                row["temp_txt_removed"] = False
            steps.append("delete_scratch")
            # NPP process check / visible window cleanup
            time.sleep(0.3)
            row["npp_processes_after_trial"] = M767.existing_npp_processes()
            own_vis = []
            for hh, info in CAP.visible_windows().items():
                if "notepad" in ((info.get("title") or "") + " " + (info.get("class") or "")).lower():
                    own_vis.append({"hwnd": hh, **info})
            row["own_visible_windows_after_trial"] = own_vis
            row["cleanup_ok_trial"] = bool(row["temp_txt_removed"] and len(row["npp_processes_after_trial"]) == 0 and len(own_vis) == 0)
            row["steps_count"] = len(steps)
            row["seconds"] = round(time.time() - t_tr, 2)
            print(f"[trial {ti+1}/{TRIALS}] forward={row['forward_ok']} reverse={row['reverse_ok']} "
                  f"after_kill={row['after_kill_ok']} success={row['success']} "
                  f"steps={row['steps_count']} sec={row['seconds']} "
                  f"fwd_fail={fwd.get('failure_reasons')} rev_fail={rev.get('failure_reasons')} "
                  f"errors={row['errors']}", flush=True)
        except Exception as e:
            row["error"] = repr(e)
            errors.append({"trial": ti + 1, "error": repr(e)})
            row["seconds"] = round(time.time() - t_tr, 2)
            if "steps_count" not in row:
                row["steps_count"] = len(row.get("steps", []))
            print(f"[trial {ti+1}/{TRIALS}] ERROR {e!r}", flush=True)
        finally:
            if proc is not None:
                try:
                    M.kill_tree(proc.pid)
                except Exception:
                    pass
                time.sleep(0.5)
            try:
                path.unlink(missing_ok=True)
            except Exception:
                pass
        trials.append(row)

    # global cleanup snapshot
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
    temp_left = [str(p) for p in SCRATCH.glob("m771_t*.txt")]
    global_cleanup_ok = bool(len(alive) == 0 and len(npp_left) == 0 and len(temp_left) == 0 and len(global_nonown_new) == 0)
    trial_cleanup_ok = all(r.get("cleanup_ok_trial", False) for r in trials)
    cleanup_ok = bool(global_cleanup_ok and trial_cleanup_ok)

    # summaries
    closed_loop = sum(1 for r in trials if r.get("success") and r.get("after_kill_ok"))
    forward_ok = sum(1 for r in trials if r.get("forward_ok"))
    reverse_ok = sum(1 for r in trials if r.get("reverse_ok"))
    after_kill_ok = sum(1 for r in trials if r.get("after_kill_ok"))
    preds_all = [p for r in trials for p in r.get("prediction_list", [])]
    pred_by_label = {}
    for lab in CONTROL_ORDER:
        sub = [p for p in preds_all if p["label"] == lab]
        pred_by_label[lab] = {
            "n": len(sub),
            "in_gt": sum(1 for p in sub if p.get("in_gt")),
            "in_client": sum(1 for p in sub if p.get("in_client")),
            "in_gt_rate": round(sum(1 for p in sub if p.get("in_gt")) / max(1, len(sub)), 4),
            "preds": sub,
        }
    replace_all_in_gt = pred_by_label["Replace All"]["in_gt"]
    replace_all_n = pred_by_label["Replace All"]["n"]
    infer_vals = [p.get("infer_seconds") for p in preds_all if p.get("infer_seconds") is not None]
    criteria = {
        "gate_m770_prereg_exists": True,
        "trials_completed_3": bool(len(trials) == TRIALS),
        "no_training_no_collection": True,
        "disk_closed_loop_success_ge_2": bool(closed_loop >= 2),
        "replace_all_predictions_eq_6": bool(replace_all_n == 6),
        "replace_all_in_gt_ge_5": bool(replace_all_in_gt >= 5),
        "cleanup_ok": cleanup_ok,
        "guard_violations_zero": bool(guard_violations == 0),
        "nonown_new_windows_zero": bool(nonown_total == 0),
        "errors_empty": bool(len(errors) == 0),
    }
    verdict = "771-ok" if all(criteria.values()) else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": (
                "M771 Notepad++ Replace All reversible multi-step disk-semantic-feedback closed loop "
                "(0 training/0 collection; 1 live session): single frozen M765 recipe v2 checkpoint "
                "policy_gui_ground_m765_npp_v2.pt (V_task=12, GuiGroundV5(12)=188,588 params, split=fresh; "
                "no training/fine-tune); own NPP -multiInst -nosession + own scratch ASCII file per trial "
                "(2x M770_OLD); desktop probe 2560x1440; screenshot-only M749/M736/M754 sliding raw_max "
                "stride128x96 cell4px 512x288 mask [2,0,2558,1390] grounds Find what:/Replace with:/Replace All; "
                "pure ASCII keyboard typing (no clipboard); if pred not in GT/client no blind click; own "
                "message box Enter/OK only; Esc/own WM_CLOSE close; Ctrl+S save; disk verify exact forward "
                "NEW=2/OLD=0 and reverse exact original bytes/sha256; own kill_tree; after-kill exact original; "
                "own temp delete/cleanup/guard0/nonown0/errors[]."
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
            "trials": TRIALS,
            "tokens": {"old": TOKEN_OLD, "new": TOKEN_NEW},
            "original_sha256": sha256_text(ORIGINAL_TEXT),
            "original_len": len(ORIGINAL_TEXT.encode("utf-8")),
            "control_gt": CONTROL_GT,
            "mask_rect": M767.NPP_MASK_RECT,
            "criteria": criteria,
            "summary": {
                "closed_loop_success": closed_loop, "forward_disk_ok": forward_ok,
                "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
                "replace_all_in_gt": [replace_all_in_gt, replace_all_n],
                "find_what_in_gt": [pred_by_label["Find what:"]["in_gt"], pred_by_label["Find what:"]["n"]],
                "replace_with_in_gt": [pred_by_label["Replace with:"]["in_gt"], pred_by_label["Replace with:"]["n"]],
                "infer_seconds_min": float(min(infer_vals)) if infer_vals else None,
                "infer_seconds_max": float(max(infer_vals)) if infer_vals else None,
                "guard_violations": guard_violations, "nonown_new_windows_total": nonown_total,
                "errors": errors, "cleanup_ok": cleanup_ok,
                "launched_pids": launched_pids, "alive_launched_pids_after": alive,
                "npp_processes_after": npp_left, "temp_txt_left": temp_left,
                "global_nonown_new_windows": global_nonown_new,
            },
        },
        "trials": trials,
        "predictions_by_label": pred_by_label,
        "errors": errors,
        "summary": {
            "closed_loop_success": closed_loop, "forward_disk_ok": forward_ok,
            "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
            "replace_all_in_gt": replace_all_in_gt, "replace_all_n": replace_all_n,
            "cleanup_ok": cleanup_ok, "guard_violations": guard_violations,
            "nonown_new_windows_total": nonown_total, "errors": errors,
        },
        "verdict": verdict,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} closed_loop={closed_loop}/{TRIALS} forward_ok={forward_ok}/{TRIALS} "
          f"reverse_ok={reverse_ok}/{TRIALS} after_kill_ok={after_kill_ok}/{TRIALS} "
          f"ReplaceAll_in_gt={replace_all_in_gt}/{replace_all_n} "
          f"FindWhat_in_gt={pred_by_label['Find what:']['in_gt']}/{pred_by_label['Find what:']['n']} "
          f"ReplaceWith_in_gt={pred_by_label['Replace with:']['in_gt']}/{pred_by_label['Replace with:']['n']} "
          f"guard={guard_violations} nonown={nonown_total} cleanup_ok={cleanup_ok} errors={len(errors)} "
          f"elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
