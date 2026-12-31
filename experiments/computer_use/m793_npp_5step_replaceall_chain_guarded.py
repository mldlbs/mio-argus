"""M793: Notepad++ combined chain: 3-step reversible menu sequence + Replace All
reversible multi-step disk-semantic-feedback closed loop (same own NPP/doc session).

Prereg: results/paper/M792_PREREG.md
- Single frozen M765 recipe v2 checkpoint policy_gui_ground_m765_npp_v2.pt
  (V_task=12, GuiGroundV5(12)=188,588 params, split=fresh; 0 training/fine-tune).
- Own Notepad++ (-multiInst -nosession) + own scratch ASCII doc m793_live_doc.txt
  (M770_OLD alpha / M770_OLD beta / keep M770 tail, CRLF, 2x M770_OLD, len47,
  sha256 7f39230c...; recreated per trial/deleted; abort if existing user NPP;
  desktop probe 2560x1440; own kill_tree/temp cleanup/guard0/nonown0/errors[]).
- Per trial (3 trials), same own NPP/doc sequential:
  Part 1: 3-step reversible menu sequence File -> View -> Settings
    (M776 protocol: baseline double-screenshot stability max5/0.6s/pd<=0.01 ->
    screenshot-only sliding raw_max mask [2,0,2558,1390] predict target menu ->
    click pred if in GT/client (no blind click; GT scoring only) -> wait 1.2s
    verify menu opened -> Esc -> restore loop<=3 no own new windows/no visible
    menu/dialog/own foreground/pd_restore<0.05 -> next step same NPP/doc).
  Part 2: Replace All reversible multi-step disk closed loop
    (M773 protocol: Ctrl+H own Replace dialog #32770 -> screenshot-only predict
    Find what:/Replace with:/Replace All -> input strategy A UIA Edit
    set_edit_text+readback==token; B clipboard save/restore paste fallback only
    text/empty never log content immediate restore nontext disabled; C no
    readback -> DO NOT click Replace All safe close input_readback_failed;
    Replace All click policy pred -> wait -> own message box Enter/OK or safe
    close -> Esc/WM_CLOSE close -> own main foreground -> Ctrl+S -> disk verify
    forward exact expected_forward NEW=2/OLD=0; reverse Find=M770_NEW/
    Replace=M770_OLD -> readback gate -> Replace All -> msgbox/close/Ctrl+S ->
    disk verify exact original bytes/sha256; own kill_tree -> after-kill disk
    exact original -> delete own temp).
- 0 training/0 collection; 1 live session; old results/M758/M767/M768/M771/
  M773/M776/v3.3 capstone unchanged.

Usage:
  python -u experiments/computer_use/m793_npp_5step_replaceall_chain_guarded.py --dry-run
  python -u experiments/computer_use/m793_npp_5step_replaceall_chain_guarded.py
Output: results/computer_use/m793_npp_5step_replaceall_chain_guarded.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m793_scratch/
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

import psutil  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m672_noncanvas_multiapp as M  # noqa: E402
import m764_npp_capture_round2 as CAP  # noqa: E402
import m767_npp_live_suite_guarded as M767  # noqa: E402
import m773_npp_replaceall_closedloop_v2_guarded as M773  # noqa: E402

OUT = ROOT / "results/computer_use/m793_npp_5step_replaceall_chain_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m793_scratch"
M792_PREREG = ROOT / "results/paper/M792_PREREG.md"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
W0, H0 = 2560, 1440
TRIALS = 3
MENU_SEQUENCE = ["File", "Edit", "Search", "View", "Settings"]
MENU_GT = {
    "File": [0, 23, 33, 19],
    "Edit": [33, 23, 36, 19],
    "Search": [69, 23, 53, 19],
    "View": [122, 23, 41, 19],
    "Settings": [302, 23, 60, 19],
}
TOKEN_OLD = M773.TOKEN_OLD
TOKEN_NEW = M773.TOKEN_NEW
ORIGINAL_TEXT = M773.ORIGINAL_TEXT
EXPECTED_FORWARD = M773.EXPECTED_FORWARD
CONTROL_GT = M773.CONTROL_GT
CONTROL_ORDER = M773.CONTROL_ORDER
BASE_STABLE_PIXDIFF = 0.01
RESTORE_PIXDIFF = 0.05


def load_state():
    try:
        s = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return s.get("version"), s.get("budget", {})
    except Exception:
        return None, {}


def sha256_text(t):
    return M773.sha256_text(t)


def sha256_bytes(b):
    return M773.sha256_bytes(b)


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
    assert M792_PREREG.exists(), "M792_PREREG missing"
    for t in MENU_SEQUENCE:
        assert t in vmap, t
    for t in CONTROL_ORDER:
        assert t in vmap, t
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "m792_prereg_exists": True,
        "checkpoint": str(M767.CKPT.relative_to(ROOT)).replace("\\", "/"),
        "checkpoint_bytes": M767.CKPT.stat().st_size,
        "arch": ck.get("arch"), "params": n_params, "expected_params": 188588,
        "vocab_size": len(vocab), "split": ck.get("split"),
        "trials": TRIALS, "menu_sequence": MENU_SEQUENCE,
        "menu_steps_total": TRIALS * len(MENU_SEQUENCE),
        "replace_phases_total": TRIALS * 2,
        "tokens": {"old": TOKEN_OLD, "new": TOKEN_NEW},
        "original_sha256": sha256_text(ORIGINAL_TEXT),
        "original_len": len(ORIGINAL_TEXT.encode("utf-8")),
        "menu_gt": MENU_GT, "control_gt": CONTROL_GT, "mask_rect": M767.NPP_MASK_RECT,
        "note": "M793 dry-run only: checkpoint/vocab/params/targets/GT/chain plan validated; no desktop/live/output",
    }
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)


def new_nonown_windows(trial_before_wins, own_pids, seen):
    out = []
    for hh, info in CAP.visible_windows().items():
        if hh in trial_before_wins or hh in seen:
            continue
        if info.get("pid") in own_pids:
            continue
        seen.add(hh)
        out.append({"hwnd": hh, **info})
    return out


def run_menu_step(model, vmap, dev, proc, h, trial_i, step_i, target, steps, trial_before_wins, seen_nonown):
    pid = proc.pid
    row = {
        "step": step_i + 1, "target": target, "strict": False,
        "pred_in_gt": False, "pred_in_client": False, "menu_opened": False,
        "restored": False, "guard_violation": False, "error": None,
        "failure_reasons": [], "nonown_new_windows": [],
    }
    t0 = time.time()
    try:
        vis = M773.W.close_own_dialog.__globals__ and None  # no-op keep imports simple
        extras = CAP.own_extra_windows(pid, h)
        if extras:
            try:
                pyautogui.press("esc")
                time.sleep(0.5)
            except Exception:
                pass
            extras = CAP.own_extra_windows(pid, h)
            for oh in extras:
                try:
                    win32gui.PostMessage(oh, win32con.WM_CLOSE, 0, 0)
                except Exception:
                    pass
            if extras:
                time.sleep(0.4)
            extras = CAP.own_extra_windows(pid, h)
        if extras:
            row["failure_reasons"].append("own_extra_window_before_step:" + str(extras))
            row["error"] = "own_extra_window_before_step"
            return row
        if win32gui.GetForegroundWindow() != h:
            ok_fg, fg_tries = CAP.ensure_fg_retry(h, tries=3, sleep_s=0.5)
            row["foreground_tries"] = fg_tries
            if not ok_fg or win32gui.GetForegroundWindow() != h:
                row["failure_reasons"].append("not_foreground_before_step")
                row["error"] = "not_foreground_before_step"
                return row
        steps.append(f"menu_t{trial_i+1}s{step_i+1}:ensure_fg")
        base_shot, base_tries = M767.stable_base_screenshot(max_tries=5, interval=0.6)
        row["base_stability_tries"] = base_tries
        if tuple(base_shot.size) != (W0, H0):
            row["error"] = f"base_size_{base_shot.size}"
            row["failure_reasons"].append(row["error"])
            return row
        steps.append(f"menu_t{trial_i+1}s{step_i+1}:baseline_stable")
        img_t = torch.from_numpy(__import__("numpy").asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
        pred = M767.predict_single(model, img_t, vmap[target], dev, MENU_GT[target])
        row.update({
            "pred_xy": pred.get("pred_xy"), "logit": pred.get("logit"),
            "pred_in_gt": bool(pred.get("in_gt")), "pred_in_client": bool(pred.get("in_client")),
            "gt_rank_masked": pred.get("gt_rank_masked"),
            "gt_margin_to_masked_top1": pred.get("gt_margin_to_masked_top1"),
            "infer_seconds": pred.get("infer_seconds"),
        })
        steps.append(f"menu_t{trial_i+1}s{step_i+1}:screenshot_predict")
        if not (row["pred_in_gt"] and row["pred_in_client"]):
            row["failure_reasons"].append("pred_not_in_gt_or_client")
            return row
        px, py = row["pred_xy"]
        bp = SCRATCH / f"m793_t{trial_i+1}_s{step_i+1}_{target}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        pyautogui.click(int(round(px)), int(round(py)))
        row["clicked"] = True
        steps.append(f"menu_t{trial_i+1}s{step_i+1}:click_target_menu")
        time.sleep(1.2)
        after_shot = pyautogui.screenshot().convert("RGB")
        row["pd_after"] = M773.M767.M720.pixdiff_f32(after_shot, base_shot)
        ap = SCRATCH / f"m793_t{trial_i+1}_s{step_i+1}_{target}_after.png"
        after_shot.save(ap)
        row["screenshot_after"] = str(ap.relative_to(ROOT)).replace("\\", "/")
        wins_click = CAP.own_extra_windows(pid, h)
        row["own_new_windows_after_click"] = len(wins_click)
        row["menu_opened"] = bool(len(wins_click) > 0 or row["pd_after"] > BASE_STABLE_PIXDIFF)
        steps.append(f"menu_t{trial_i+1}s{step_i+1}:verify_menu_opened")
        pyautogui.press("esc")
        time.sleep(0.6)
        wins_esc = CAP.own_extra_windows(pid, h)
        row["wins_after_esc"] = len(wins_esc)
        steps.append(f"menu_t{trial_i+1}s{step_i+1}:esc_close")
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
            pd_restore = M773.M767.M720.pixdiff_f32(restore_shot, base_shot)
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
        rp = SCRATCH / f"m793_t{trial_i+1}_s{step_i+1}_{target}_restore.png"
        if restore_shot is not None:
            restore_shot.save(rp)
            row["screenshot_restore"] = str(rp.relative_to(ROOT)).replace("\\", "/")
        row["restore_attempts"] = restore_attempts
        row["pd_restore"] = pd_restore
        row["new_windows_after_close"] = len(wins2)
        row["foreground_after_restore"] = bool(win32gui.GetForegroundWindow() == h)
        row["restored"] = restored_ok
        steps.append(f"menu_t{trial_i+1}s{step_i+1}:restore_attempt_{restore_attempts}")
        own_pids = set(M.tree_pids(pid))
        nn = new_nonown_windows(trial_before_wins, own_pids, seen_nonown)
        if nn:
            row["nonown_new_windows"] = nn
            row["guard_violation"] = True
            for w in nn:
                try:
                    if "安全" in (w.get("title") or "") or "Security" in (w.get("title") or ""):
                        win32gui.PostMessage(w["hwnd"], win32con.WM_CLOSE, 0, 0)
                except Exception:
                    pass
        steps.append(f"menu_t{trial_i+1}s{step_i+1}:nonown_guard")
        row["strict"] = bool(row["pred_in_gt"] and row["menu_opened"] and row["restored"])
        if not row["menu_opened"]:
            row["failure_reasons"].append("menu_not_opened")
        if not row["restored"]:
            row["failure_reasons"].append("not_restored")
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


def run_replace_phase(model, vmap, dev, proc, h, trial_i, phase, find_txt, rep_txt, original_text, steps, path,
                      trial_before_wins, seen_nonown):
    info = {
        "phase": phase, "ok": False, "find_txt": find_txt, "rep_txt": rep_txt,
        "predictions": {}, "controls_ok": {}, "clicks": {}, "inputs": {},
        "replace_all_clicked": False, "message_box": None, "dialog": None,
        "dialog_closed": False, "save_ok": False, "disk": None,
        "errors": [], "failure_reasons": [], "nonown_new_windows": [],
    }
    pid = proc.pid
    try:
        if win32gui.GetForegroundWindow() != h:
            ok_fg, _ = CAP.ensure_fg_retry(h, tries=2, sleep_s=0.4)
            if not ok_fg or win32gui.GetForegroundWindow() != h:
                info["failure_reasons"].append("not_foreground_before_ctrl_h")
                return info
        steps.append(f"replace_{phase}:ensure_fg")
        CAP.focus_editor(h)
        steps.append(f"replace_{phase}:focus_editor")
        pyautogui.hotkey("ctrl", "h")
        steps.append(f"replace_{phase}:ctrl_h")
        dlg_h = M773.W.find_replace_dialog(pid, h, timeout=5.0)
        if dlg_h is None:
            info["failure_reasons"].append("replace_dialog_not_found")
            return info
        dh, dt, dc = dlg_h
        info["dialog"] = {"hwnd": dh, "title": dt, "class": dc}
        steps.append(f"replace_{phase}:dialog_found")
        time.sleep(0.8)
        shot, stab_tries = M773.W.stable_shot(max_tries=5, interval=0.6, move_xy=(2000, 1200))
        info["dialog_stability_tries"] = stab_tries
        dp = SCRATCH / f"m793_t{trial_i+1}_{phase}_dialog.png"
        shot.save(dp)
        info["screenshot_dialog"] = str(dp.relative_to(ROOT)).replace("\\", "/")
        preds = M773.W.predict_controls(model, vmap, dev, shot)
        info["predictions"] = preds
        steps.append(f"replace_{phase}:predict_3_controls")
        all_ok = True
        for lab in CONTROL_ORDER:
            p = preds[lab]
            ok = bool(p.get("in_gt") and p.get("in_client"))
            info["controls_ok"][lab] = ok
            if not ok:
                all_ok = False
                info["failure_reasons"].append(f"pred_not_in_gt_or_client:{lab}")
        if not all_ok:
            cl = M773.W.close_own_dialog(dh, h)
            info["dialog_closed"] = cl["closed"]
            steps.append(f"replace_{phase}:no_blind_click_safe_close")
            nn = new_nonown_windows(trial_before_wins, set(M.tree_pids(pid)), seen_nonown)
            if nn:
                info["nonown_new_windows"] = nn
            return info
        try:
            dlg = M.wrap(dh)
        except Exception as e:
            info["failure_reasons"].append("uia_wrap_failed:" + repr(e))
            cl = M773.W.close_own_dialog(dh, h)
            info["dialog_closed"] = cl["closed"]
            return info
        for label, token in (("Find what:", find_txt), ("Replace with:", rep_txt)):
            inp = M773.input_field_v2(dlg, label, token, preds[label], steps)
            info["inputs"][label] = inp
            if not inp.get("readback_ok") or inp.get("readback_value") != token:
                info["failure_reasons"].append("input_readback_failed:" + label)
                info["failure_reasons"].append(inp.get("failure_reason") or "readback_mismatch")
        both_ok = all(
            info["inputs"].get(lab, {}).get("readback_ok") and
            info["inputs"].get(lab, {}).get("readback_value") == tok
            for lab, tok in (("Find what:", find_txt), ("Replace with:", rep_txt))
        )
        if not both_ok:
            cl = M773.W.close_own_dialog(dh, h)
            info["dialog_closed"] = cl["closed"]
            steps.append(f"replace_{phase}:input_readback_fail_no_replaceall_click_safe_close")
            return info
        steps.append(f"replace_{phase}:inputs_readback_ok")
        pxa, pya = preds["Replace All"]["pred_xy"]
        pyautogui.click(int(round(pxa)), int(round(pya)))
        info["replace_all_clicked"] = True
        info["clicks"]["replace_all"] = [round(pxa, 1), round(pya, 1)]
        steps.append(f"replace_{phase}:click_replace_all")
        time.sleep(1.0)
        before_wins = CAP.visible_windows()
        msg = M773.W.handle_own_message_box(pid, h, dh, before_wins)
        info["message_box"] = msg
        steps.append(f"replace_{phase}:handle_message_box")
        cl = M773.W.close_own_dialog(dh, h)
        info["dialog_closed"] = cl["closed"]
        steps.append(f"replace_{phase}:close_dialog")
        if win32gui.GetForegroundWindow() != h:
            CAP.ensure_fg_retry(h, tries=2, sleep_s=0.4)
        if dh and win32gui.IsWindowVisible(dh):
            info["errors"].append("dialog_still_visible_before_save")
            return info
        pyautogui.hotkey("ctrl", "s")
        steps.append(f"replace_{phase}:ctrl_s")
        time.sleep(0.7)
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
        raw_b = path.read_bytes()
        txt = raw_b.decode("utf-8", errors="replace")
        disk = {
            "path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "bytes_len": len(raw_b), "sha256": sha256_bytes(raw_b),
            "old_count": txt.count(TOKEN_OLD), "new_count": txt.count(TOKEN_NEW),
            "text_preview": txt[:120],
        }
        if phase == "forward":
            disk["expected_new_count"] = 2
            disk["equals_expected_forward"] = bool(txt == EXPECTED_FORWARD)
            info["ok"] = bool(txt == EXPECTED_FORWARD and disk["new_count"] == 2 and disk["old_count"] == 0)
        else:
            disk["equals_original"] = bool(raw_b == original_text.encode("utf-8"))
            disk["orig_sha256"] = sha256_text(original_text)
            info["ok"] = bool(raw_b == original_text.encode("utf-8") and disk["old_count"] == 2 and disk["new_count"] == 0)
        info["disk"] = disk
        steps.append(f"replace_{phase}:disk_verify")
        if not info["ok"]:
            info["failure_reasons"].append(f"{phase}_disk_verify_failed")
        own_pids = set(M.tree_pids(pid))
        nn = new_nonown_windows(trial_before_wins, own_pids, seen_nonown)
        if nn:
            info["nonown_new_windows"] = nn
    except Exception as e:
        info["errors"].append(repr(e))
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.dry_run:
        dry_run()
        return

    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    assert M792_PREREG.exists(), "M792_PREREG missing"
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
                              "note": "M793 abort: unexpected desktop size"}})
        return
    existing = M767.existing_npp_processes()
    if existing:
        write_abort("existing_notepadpp_process", "existing user Notepad++ process present; never touch user process", t_all,
                    {"existing": existing, "meta": {"desktop_probe_size": probe_size,
                                                    "state_version_before": state_v,
                                                    "budget_before": budget,
                                                    "no_training": True, "no_collection": True,
                                                    "no_live": True, "desktop_untouched": True,
                                                    "note": "M793 abort: existing user NPP process"}})
        return

    model, vocab, vmap, ck = M767.load_model()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(dev).eval()
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] {M767.CKPT.name} params={n_params} vocab={len(vocab)} dev={dev}", flush=True)

    txt_path = SCRATCH / "m793_live_doc.txt"
    before_all_wins = CAP.visible_windows()
    trials = []
    errors = []
    launched_pids = []
    guard_violations = 0
    nonown_total = 0
    clipboard_used_any = False
    clipboard_left_own_any = False
    clipboard_all_restored = True
    for ti in range(TRIALS):
        t_tr = time.time()
        proc = None
        row = {
            "trial": ti + 1, "success": False, "menu_strict_all": False,
            "menu_steps": [], "forward_ok": False, "reverse_ok": False,
            "after_kill_ok": False, "menu_commands": [],
            "failure_reasons": [], "errors": [], "nonown_new_windows": [],
        }
        steps = []
        seen_nonown = set()
        try:
            existing = M767.existing_npp_processes()
            if existing:
                row["error"] = "existing_notepadpp_process_before_trial"
                errors.append({"trial": ti + 1, "error": row["error"], "existing": existing})
                trials.append(row)
                break
            txt_path.write_bytes(ORIGINAL_TEXT.encode("utf-8"))
            row["original_sha256"] = sha256_text(ORIGINAL_TEXT)
            row["original_len"] = len(ORIGINAL_TEXT.encode("utf-8"))
            trial_before_wins = CAP.visible_windows()
            proc = subprocess.Popen([str(M.APPS["notepadpp"]), "-multiInst", "-nosession", str(txt_path)])
            launched_pids.append(proc.pid)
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
            # Part 1: 5-step menu sequence
            menu_strict_all = True
            for si, target in enumerate(MENU_SEQUENCE):
                step_row = run_menu_step(model, vmap, dev, proc, h, ti, si, target, steps,
                                         trial_before_wins, seen_nonown)
                row["menu_steps"].append(step_row)
                row["failure_reasons"].extend(
                    [f"menu_step{si+1}:{target}:{x}" for x in step_row.get("failure_reasons", [])])
                if step_row.get("nonown_new_windows"):
                    row["nonown_new_windows"].extend(step_row["nonown_new_windows"])
                if step_row.get("error"):
                    row["errors"].append(f"menu_step{si+1}:{step_row['error']}")
                    errors.append({"trial": ti + 1, "stage": "menu", "step": si + 1,
                                   "target": target, "error": step_row["error"]})
                if not step_row.get("strict"):
                    menu_strict_all = False
                print(f"[trial {ti+1}/{TRIALS} menu {si+1}/5 {target}] pred={step_row.get('pred_xy')} "
                      f"in_gt={step_row.get('pred_in_gt')} menu={step_row.get('menu_opened')} "
                      f"restored={step_row.get('restored')} strict={step_row.get('strict')} "
                      f"pd_r={step_row.get('pd_restore')} err={step_row.get('error')}", flush=True)
                if (not (step_row.get("pred_in_gt") and step_row.get("pred_in_client"))) or step_row.get("error"):
                    break
            row["menu_strict_all"] = bool(menu_strict_all and len(row["menu_steps"]) == len(MENU_SEQUENCE))
            # Part 2: Replace All reversible disk closed loop (forward + reverse)
            fwd = run_replace_phase(model, vmap, dev, proc, h, ti, "forward", TOKEN_OLD, TOKEN_NEW,
                                    ORIGINAL_TEXT, steps, txt_path, trial_before_wins, seen_nonown)
            row["forward"] = fwd
            row["forward_ok"] = bool(fwd.get("ok"))
            if fwd.get("nonown_new_windows"):
                row["nonown_new_windows"].extend(fwd["nonown_new_windows"])
            try:
                pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m793_t{ti+1}_after_forward.png")
            except Exception:
                pass
            rev = run_replace_phase(model, vmap, dev, proc, h, ti, "reverse", TOKEN_NEW, TOKEN_OLD,
                                    ORIGINAL_TEXT, steps, txt_path, trial_before_wins, seen_nonown)
            row["reverse"] = rev
            row["reverse_ok"] = bool(rev.get("ok"))
            if rev.get("nonown_new_windows"):
                row["nonown_new_windows"].extend(rev["nonown_new_windows"])
            try:
                pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m793_t{ti+1}_after_reverse.png")
            except Exception:
                pass
            row["failure_reasons"].extend([f"replace_forward:{x}" for x in fwd.get("failure_reasons", [])])
            row["failure_reasons"].extend([f"replace_reverse:{x}" for x in rev.get("failure_reasons", [])])
            for ph_name, ph in (("forward", fwd), ("reverse", rev)):
                if ph.get("errors"):
                    row["errors"].extend([f"replace_{ph_name}:{e}" for e in ph["errors"]])
                    errors.extend({"trial": ti + 1, "stage": "replace_" + ph_name, "error": e} for e in ph["errors"])
                for lab, inp in (ph.get("inputs") or {}).items():
                    if inp.get("clipboard_used"):
                        clipboard_used_any = True
                        cr = inp.get("clipboard_restore") or {}
                        if not cr.get("restored"):
                            clipboard_all_restored = False
                        if cr.get("left_own_token"):
                            clipboard_left_own_any = True
            # kill own NPP and verify disk after kill exact original
            try:
                M.kill_tree(proc.pid)
            except Exception:
                pass
            steps.append("kill_own_npp")
            time.sleep(0.6)
            try:
                after_txt = txt_path.read_bytes()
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
            # nonown guard final
            own_pids = {proc.pid}
            nn = new_nonown_windows(trial_before_wins, own_pids, seen_nonown)
            if nn:
                row["nonown_new_windows"].extend(nn)
            if row["nonown_new_windows"]:
                row["guard_violation"] = True
                guard_violations += 1
                nonown_total += len(row["nonown_new_windows"])
                for w in row["nonown_new_windows"]:
                    try:
                        if "安全" in (w.get("title") or "") or "Security" in (w.get("title") or ""):
                            win32gui.PostMessage(w["hwnd"], win32con.WM_CLOSE, 0, 0)
                    except Exception:
                        pass
            else:
                row["guard_violation"] = False
            try:
                txt_path.unlink(missing_ok=True)
                row["temp_txt_removed"] = not txt_path.exists()
            except Exception:
                row["temp_txt_removed"] = False
            steps.append("delete_scratch")
            time.sleep(0.3)
            row["npp_processes_after_trial"] = M767.existing_npp_processes()
            own_vis = []
            for hh, info in CAP.visible_windows().items():
                if "notepad" in ((info.get("title") or "") + " " + (info.get("class") or "")).lower():
                    own_vis.append({"hwnd": hh, **info})
            row["own_visible_windows_after_trial"] = own_vis
            row["cleanup_ok_trial"] = bool(row["temp_txt_removed"] and len(row["npp_processes_after_trial"]) == 0 and len(own_vis) == 0)
            row["success"] = bool(row["menu_strict_all"] and row["forward_ok"] and row["reverse_ok"] and row["after_kill_ok"])
            row["steps_count"] = len(steps)
            row["step_actions"] = steps
            row["seconds"] = round(time.time() - t_tr, 2)
            print(f"[trial {ti+1}/{TRIALS}] menu_strict_all={row['menu_strict_all']} "
                  f"forward_ok={row['forward_ok']} reverse_ok={row['reverse_ok']} after_kill={row['after_kill_ok']} "
                  f"success={row['success']} steps={row['steps_count']} sec={row['seconds']} "
                  f"cleanup_trial={row['cleanup_ok_trial']} fail={row['failure_reasons'][:6]}", flush=True)
        except Exception as e:
            row["error"] = repr(e)
            errors.append({"trial": ti + 1, "error": repr(e)})
            row["seconds"] = round(time.time() - t_tr, 2)
            if "steps_count" not in row:
                row["steps_count"] = len(steps)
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
    temp_left = [str(p) for p in SCRATCH.glob("m793_live_doc.txt")]
    global_cleanup_ok = bool(len(alive) == 0 and len(npp_left) == 0 and len(temp_left) == 0 and len(global_nonown_new) == 0)
    trial_cleanup_ok = all(r.get("cleanup_ok_trial", False) for r in trials)
    cleanup_ok = bool(global_cleanup_ok and trial_cleanup_ok)
    clip_ok = bool((not clipboard_left_own_any) and ((not clipboard_used_any) or clipboard_all_restored))

    # aggregates
    all_menu_steps = [s for r in trials for s in r.get("menu_steps", [])]
    total_menu_steps = len(all_menu_steps)
    menu_strict = sum(1 for s in all_menu_steps if s.get("strict"))
    menu_restored = sum(1 for s in all_menu_steps if s.get("restored"))
    menu_pic = sum(1 for s in all_menu_steps if s.get("pred_in_client"))
    menu_pig = sum(1 for s in all_menu_steps if s.get("pred_in_gt"))
    # Replace All predictions/input readback
    replace_preds = []
    readback_checked = []
    all_readback_ok = True
    for r in trials:
        for pname in ("forward", "reverse"):
            ph = r.get(pname) or {}
            preds = ph.get("predictions") or {}
            for lab in CONTROL_ORDER:
                p = preds.get(lab)
                if p:
                    replace_preds.append({"trial": r.get("trial"), "phase": pname, "label": lab,
                                          "pred_xy": p.get("pred_xy"), "in_gt": p.get("in_gt"),
                                          "in_client": p.get("in_client"), "logit": p.get("logit"),
                                          "gt_rank_masked": p.get("gt_rank_masked"),
                                          "gt_margin_to_masked_top1": p.get("gt_margin_to_masked_top1"),
                                          "infer_seconds": p.get("infer_seconds")})
            if ph.get("replace_all_clicked"):
                for lab, tok in (("Find what:", ph.get("find_txt")), ("Replace with:", ph.get("rep_txt"))):
                    inp = (ph.get("inputs") or {}).get(lab) or {}
                    ok = bool(inp.get("readback_ok") and inp.get("readback_value") == tok)
                    readback_checked.append({"trial": r.get("trial"), "phase": pname, "label": lab,
                                             "input_method": inp.get("input_method"),
                                             "readback_ok": ok, "readback_value": inp.get("readback_value")})
                    if not ok:
                        all_readback_ok = False
    ra_preds = [p for p in replace_preds if p["label"] == "Replace All"]
    ra_n = len(ra_preds)
    ra_in_gt = sum(1 for p in ra_preds if p.get("in_gt"))
    replace_by_label = {}
    for lab in CONTROL_ORDER:
        sub = [p for p in replace_preds if p["label"] == lab]
        replace_by_label[lab] = {
            "n": len(sub), "in_gt": sum(1 for p in sub if p.get("in_gt")),
            "in_client": sum(1 for p in sub if p.get("in_client")),
            "preds": sub,
        }
    combined_trials = sum(1 for r in trials if r.get("success"))
    forward_ok = sum(1 for r in trials if r.get("forward_ok"))
    reverse_ok = sum(1 for r in trials if r.get("reverse_ok"))
    after_kill_ok = sum(1 for r in trials if r.get("after_kill_ok"))
    menu_strict_trials = sum(1 for r in trials if r.get("menu_strict_all"))
    criteria = {
        "gate_m792_prereg_exists": True,
        "trials_completed_3": bool(len(trials) == TRIALS),
        "no_training_no_collection": True,
        "combined_chain_trials_ge_2": bool(combined_trials >= 2),
        "menu_step_strict_ge_14_of_15": bool(menu_strict >= 14 and total_menu_steps == 15),
        "menu_restored_eq_15": bool(menu_restored == 15),
        "menu_pred_in_client_eq_15": bool(menu_pic == 15),
        "replace_all_predictions_eq_6": bool(ra_n == 6),
        "replace_all_in_gt_eq_6": bool(ra_in_gt == 6),
        "input_readback_all_ok": bool(all_readback_ok),
        "clipboard_ok": bool(clip_ok),
        "cleanup_ok": cleanup_ok,
        "guard_violations_zero": bool(guard_violations == 0),
        "nonown_new_windows_zero": bool(nonown_total == 0),
        "errors_empty": bool(len(errors) == 0),
    }
    verdict = "793-ok" if all(criteria.values()) else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": (
                "M793 NPP 5-step menu + Replace All combined chain (0 training/0 collection; 1 live session): "
                "single frozen M765 recipe v2 checkpoint policy_gui_ground_m765_npp_v2.pt (V_task=12, 188,588 "
                "params, split=fresh; no training); own NPP -multiInst -nosession + own scratch ASCII doc "
                "m793_live_doc.txt (2x M770_OLD, CRLF, len47, sha 7f39230c...; recreated per trial/deleted); "
                "per trial same own NPP/doc: Part1 5-step reversible menu sequence File->Edit->Search->View->"
                "Settings (M788 protocol pure screenshot-only sliding mask [2,0,2558,1390], baseline stability, "
                "menu opened verify, Esc, restore loop<=3 pd_restore<0.05); Part2 Replace All reversible "
                "multi-step disk closed loop (M773 v2 protocol: Ctrl+H own Replace dialog, screenshot-only "
                "ground Find what:/Replace with:/Replace All; input A UIA Edit set_edit_text+readback==token; "
                "B clipboard save/restore fallback only text/empty never log immediate restore; C no readback "
                "-> no Replace All click; forward exact expected_forward NEW=2/OLD=0; reverse exact original "
                "bytes/sha256; own kill_tree after-kill exact original; temp delete; cleanup/guard0/nonown0/errors[])."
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
            "trials": TRIALS, "menu_sequence": MENU_SEQUENCE, "menu_steps_total": TRIALS * len(MENU_SEQUENCE),
            "replace_phases_total": TRIALS * 2,
            "tokens": {"old": TOKEN_OLD, "new": TOKEN_NEW},
            "original_sha256": sha256_text(ORIGINAL_TEXT),
            "original_len": len(ORIGINAL_TEXT.encode("utf-8")),
            "menu_gt": MENU_GT, "control_gt": CONTROL_GT, "mask_rect": M767.NPP_MASK_RECT,
            "criteria": criteria,
            "clipboard": {
                "used_any": clipboard_used_any,
                "all_restored": clipboard_all_restored if clipboard_used_any else True,
                "left_own_token_any": clipboard_left_own_any,
                "content_never_logged": True,
            },
            "readback_checked": readback_checked,
            "summary": {
                "combined_chain_trials": combined_trials,
                "menu_strict_trials": menu_strict_trials,
                "forward_disk_ok": forward_ok, "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
                "menu_total_steps": total_menu_steps, "menu_step_strict": menu_strict,
                "menu_restored": menu_restored, "menu_pred_in_client": menu_pic, "menu_pred_in_gt": menu_pig,
                "replace_all_in_gt": [ra_in_gt, ra_n],
                "replace_all_by_label": {k: [v["in_gt"], v["n"]] for k, v in replace_by_label.items()},
                "input_readback_all_ok": all_readback_ok,
                "guard_violations": guard_violations, "nonown_new_windows_total": nonown_total,
                "errors": errors, "cleanup_ok": cleanup_ok,
                "launched_pids": launched_pids, "alive_launched_pids_after": alive,
                "npp_processes_after": npp_left, "temp_txt_left": temp_left,
                "global_nonown_new_windows": global_nonown_new,
            },
        },
        "trials": trials,
        "replace_predictions_by_label": replace_by_label,
        "errors": errors,
        "summary": {
            "combined_chain_trials": combined_trials,
            "menu_strict_trials": menu_strict_trials,
            "menu_step_strict": menu_strict, "menu_total_steps": total_menu_steps,
            "menu_restored": menu_restored, "menu_pred_in_client": menu_pic,
            "replace_all_in_gt": ra_in_gt, "replace_all_n": ra_n,
            "forward_disk_ok": forward_ok, "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
            "input_readback_all_ok": all_readback_ok,
            "clipboard_used_any": clipboard_used_any,
            "clipboard_all_restored": clipboard_all_restored if clipboard_used_any else True,
            "clipboard_left_own_token_any": clipboard_left_own_any,
            "cleanup_ok": cleanup_ok, "guard_violations": guard_violations,
            "nonown_new_windows_total": nonown_total, "errors": errors,
        },
        "verdict": verdict,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} combined_trials={combined_trials}/{TRIALS} "
          f"menu_strict={menu_strict}/{total_menu_steps} menu_restored={menu_restored}/{total_menu_steps} "
          f"menu_pic={menu_pic}/{total_menu_steps} ReplaceAll_in_gt={ra_in_gt}/{ra_n} "
          f"fwd={forward_ok}/{TRIALS} rev={reverse_ok}/{TRIALS} after_kill={after_kill_ok}/{TRIALS} "
          f"readback_all_ok={all_readback_ok} clipboard_ok={clip_ok} guard={guard_violations} "
          f"nonown={nonown_total} cleanup_ok={cleanup_ok} errors={len(errors)} "
          f"elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
