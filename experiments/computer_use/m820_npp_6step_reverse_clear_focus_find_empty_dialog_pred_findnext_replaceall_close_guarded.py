"""M820: Notepad++ restricted live chain using M811 partial checkpoint: 6-step reversible menu
sequence (incl Tools) + forward empty-dialog 5-control pre-prediction + reverse reopened
pre-filled Replace dialog clear (predicted field centers + Ctrl+A + Backspace) then focus-only
click stored preclear Find field center [1158,614] to restore Find-field focus pixel state,
then cleared+focus-restored dialog 5-control pre-prediction + predicted Find Next click
(dialog alive) + Replace All reversible disk closed loop + predicted Close button click
verifying dialog_closed (same own NPP/doc session), SendInput Unicode pure keyboard token input
(NO clipboard use at all, NO UIA, NO readback gate, NO OCR).

Prereg: results/paper/M819_PREREG.md
- Checkpoint: M811 partial checkpoint policy_gui_ground_m811_npp_v4.pt (V_task=12, GuiGroundV5(12)=188,588 params, split=fresh;
  759,973 bytes sha256 319f24fe...; NOT retroactively 811-ok/807-ok; old M765 v2 canonical untouched).
- Own Notepad++ (-multiInst -nosession) + own scratch ASCII doc m820_live_doc.txt
  (M770_OLD alpha / M770_OLD beta / keep M770 tail, CRLF, 2x M770_OLD, len47,
  sha256 7f39230c...; recreated per trial/deleted; failure restore original bytes;
  abort if existing user NPP; desktop probe 2560x1440; own kill_tree/temp cleanup/
  guard0/nonown0/errors[]).
- NO clipboard use at all: no clipboard API calls, no Ctrl+C/Ctrl+V, no reads/
  writes/logging (clipboard_touched=false, paste_count=0, copy_count=0,
  api_calls=0, content_never_logged=true). NO UIA Edit input/control addressing.
  Reverse clearing uses pure keyboard Ctrl+A + Backspace only; reverse focus restore
  uses one mouse click on the stored preclear Find-field predicted center (focus-only,
  no text input, no field readback/OCR); effectiveness constrained by subsequent
  5-control prediction gate and disk semantic verifier.
- Per trial (3 trials), same own NPP/doc sequential:
  Part 1: 6-step reversible menu sequence File -> Edit -> Search -> View -> Settings -> Tools
    (screenshot-only sliding raw_max mask [2,0,2558,1390] predict target menu; View
    only in menu/main states non-replace_dialog; Tools GT [362,23,46,19]; baseline
    double-screenshot stability -> click if in GT/client -> 1.2s menu_opened -> Esc ->
    restore loop<=3 pd_restore<0.05 -> next step).
  Part 2 forward: Ctrl+H #32770 -> stable empty-dialog screenshot -> predict 5 controls
    Find what:/Replace with:/Replace All/Find Next GT [1419,602,137,23]/Close GT
    [1419,729,137,23] (all in_gt/in_client else safe close fail) -> click predicted
    Find field center Ctrl+A SendInput Unicode M770_OLD -> Replace field M770_NEW ->
    click stored Find Next (verify dialog alive excluding dh) -> stored Replace All ->
    msgbox safe -> stored Close -> dialog_closed_by_close -> main foreground Ctrl+S ->
    disk verify forward exact expected_forward NEW=2/OLD=0 sha 9e78d289.
  Part 2 reverse (if forward ok): Ctrl+H reopened pre-filled dialog -> stable screenshot ->
    predict Find what:/Replace with:/Replace All 3 controls (all in_gt/in_client else
    safe close fail) -> click predicted Find field center Ctrl+A Backspace -> click
    predicted Replace field center Ctrl+A Backspace (record clear_actions method
    keyboard:pyautogui_ctrl_a_backspace clipboard_used=false uia_used=false) -> click
    stored preclear Find field predicted center [1158,614] focus-only (record
    focus_restore method mouse:pyautogui_click_focus_only text_input=false
    field_readback=false clipboard_used=false uia_used=false) -> 0.5s stable screenshot
    -> predict 5 controls on cleared+focus-restored dialog (all in_gt/in_client else safe
    close fail; prediction_timing=cleared_focus_find_dialog_before_typing) -> fill reverse
    Find=M770_NEW/Replace=M770_OLD SendInput Unicode -> stored Find Next click dialog
    alive -> stored Replace All -> msgbox safe -> stored Close -> dialog_closed_by_close
    -> Ctrl+S -> disk verify exact original bytes/sha 7f39230c; on failure restore own
    scratch original bytes; own kill_tree -> after-kill disk exact original -> delete
    own temp.
- 0 training/0 collection; 1 live session; old results/checkpoints/M805/M807/M809/M811/M813/M815/M818/
  v3.7/v3.8 capstone unchanged.

Usage:
  python -u experiments/computer_use/m820_npp_6step_reverse_clear_focus_find_empty_dialog_pred_findnext_replaceall_close_guarded.py --dry-run
  python -u experiments/computer_use/m820_npp_6step_reverse_clear_focus_find_empty_dialog_pred_findnext_replaceall_close_guarded.py
Output: results/computer_use/m820_npp_6step_reverse_clear_focus_find_empty_dialog_pred_findnext_replaceall_close_guarded.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m820_scratch/
"""
import argparse
import ctypes
from ctypes import wintypes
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

import psutil  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m672_noncanvas_multiapp as M  # noqa: E402
import m764_npp_capture_round2 as CAP  # noqa: E402
import m767_npp_live_suite_guarded as M767  # noqa: E402
import m773_npp_replaceall_closedloop_v2_guarded as M773  # noqa: E402

OUT = ROOT / "results/computer_use/m820_npp_6step_reverse_clear_focus_find_empty_dialog_pred_findnext_replaceall_close_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m820_scratch"
M819_PREREG = ROOT / "results/paper/M819_PREREG.md"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
CKPT_811 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m811_npp_v4.pt"
CKPT_811_SHA256 = "319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616"
CKPT_811_BYTES = 759973
W0, H0 = 2560, 1440
TRIALS = 3
MENU_SEQUENCE = ["File", "Edit", "Search", "View", "Settings", "Tools"]
MENU_GT = {
    "File": [0, 23, 33, 19],
    "Edit": [33, 23, 36, 19],
    "Search": [69, 23, 53, 19],
    "View": [122, 23, 41, 19],
    "Settings": [302, 23, 60, 19],
    "Tools": [362, 23, 46, 19],
}
CLOSE_GT = [1419, 729, 137, 23]
FIND_NEXT_GT = [1419, 602, 137, 23]
TOKEN_OLD = M773.TOKEN_OLD
TOKEN_NEW = M773.TOKEN_NEW
ORIGINAL_TEXT = M773.ORIGINAL_TEXT
EXPECTED_FORWARD = M773.EXPECTED_FORWARD
CONTROL_GT = M773.CONTROL_GT
CONTROL_ORDER = M773.CONTROL_ORDER
BASE_STABLE_PIXDIFF = 0.01
RESTORE_PIXDIFF = 0.05
STRATEGY = "keyboard:sendinput_unicode"
INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
SENDINPUT_CHAR_SLEEP_S = 0.05


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", INPUT_UNION)]


_user32 = ctypes.WinDLL("user32", use_last_error=True)
_user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
_user32.SendInput.restype = wintypes.UINT


def sendinput_unicode_char(ch, sleep_s=SENDINPUT_CHAR_SLEEP_S):
    code = ord(ch)
    events = (INPUT * 2)()
    events[0].type = INPUT_KEYBOARD
    events[0].u.ki = KEYBDINPUT(0, code, KEYEVENTF_UNICODE, 0, 0)
    events[1].type = INPUT_KEYBOARD
    events[1].u.ki = KEYBDINPUT(0, code, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0, 0)
    sent = _user32.SendInput(2, events, ctypes.sizeof(INPUT))
    if sent != 2:
        raise RuntimeError("SendInput failed sent=%s err=%s" % (sent, ctypes.get_last_error()))
    time.sleep(sleep_s)


def sendinput_unicode_text(text):
    for ch in text:
        sendinput_unicode_char(ch)
    return len(text), 2 * len(text)


def input_field_sendinput(label, token, pred, field_steps):
    info = {
        "label": label, "token": token, "token_len": len(token),
        "input_method": STRATEGY, "typed_len": None,
        "sendinput_chars_sent": 0, "sendinput_units": 0,
        "clipboard_used": False, "clipboard_paste_used": False,
        "uia_used": False, "ok": False, "failure_reason": None, "errors": [],
        "pred_xy": None, "in_gt": False, "in_client": False,
    }
    px, py = (None, None)
    if pred:
        pp = pred.get("pred_xy") or [None, None]
        px, py = pp[0], pp[1]
        info["pred_xy"] = [px, py]
        info["in_gt"] = bool(pred.get("in_gt"))
        info["in_client"] = bool(pred.get("in_client"))
    if px is None or py is None or not (pred.get("in_gt") and pred.get("in_client")):
        info["failure_reason"] = "field_pred_not_in_gt"
        return info
    try:
        pyautogui.click(int(round(px)), int(round(py)))
        time.sleep(0.3)
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.12)
        chars_sent, units_sent = sendinput_unicode_text(token)
        info["sendinput_chars_sent"] = chars_sent
        info["sendinput_units"] = units_sent
        time.sleep(0.3)
        info["typed_len"] = chars_sent
        field_steps.append("input_%s:%s_no_clipboard" % (label, STRATEGY))
        info["ok"] = True
    except Exception as e:
        info["errors"].append("input_exception:" + repr(e))
        info["failure_reason"] = "input_exception"
    return info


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


def verify_ckpt_807():
    assert CKPT_811.exists(), f"checkpoint missing: {CKPT_811}"
    raw = CKPT_811.read_bytes()
    assert len(raw) == CKPT_811_BYTES, len(raw)
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == CKPT_811_SHA256, sha
    return len(raw), sha


def load_model_807():
    verify_ckpt_807()
    M767.CKPT = CKPT_811
    model, vocab, vmap, ck = M767.load_model()
    n_params = sum(p.numel() for p in model.parameters())
    assert n_params == 188588, n_params
    return model, vocab, vmap, ck


def predict_label_rect(model, vmap, dev, shot, label, rect):
    import numpy as np
    img_t = torch.from_numpy(np.asarray(shot).copy()).permute(2, 0, 1).contiguous()
    return M767.predict_single(model, img_t, vmap[label], dev, rect)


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
    ckpt_bytes, ckpt_sha = verify_ckpt_807()
    model, vocab, vmap, ck = load_model_807()
    n_params = sum(p.numel() for p in model.parameters())
    assert M819_PREREG.exists(), "M819_PREREG missing"
    for t in MENU_SEQUENCE:
        assert t in vmap, t
    for t in CONTROL_ORDER:
        assert t in vmap, t
    assert "Close" in vmap, "Close missing"
    assert "Find Next" in vmap, "Find Next missing"
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "m819_prereg_exists": True,
        "checkpoint": str(CKPT_811.relative_to(ROOT)).replace("\\", "/"),
        "checkpoint_bytes": ckpt_bytes, "checkpoint_sha256": ckpt_sha,
        "checkpoint_expected_sha256": CKPT_811_SHA256,
        "arch": ck.get("arch"), "params": n_params, "expected_params": 188588,
        "vocab_size": len(vocab), "split": ck.get("split"),
        "model_version": ck.get("version"),
        "trials": TRIALS, "menu_sequence": MENU_SEQUENCE,
        "menu_steps_total": TRIALS * len(MENU_SEQUENCE),
        "replace_phases_total": TRIALS * 2,
        "tokens": {"old": TOKEN_OLD, "new": TOKEN_NEW},
        "original_sha256": sha256_text(ORIGINAL_TEXT),
        "original_len": len(ORIGINAL_TEXT.encode("utf-8")),
        "menu_gt": MENU_GT, "control_gt": CONTROL_GT, "close_gt": CLOSE_GT, "find_next_gt": FIND_NEXT_GT,
        "mask_rect": M767.NPP_MASK_RECT,
        "clipboard_touched": False, "clipboard_api_calls": 0,
        "input_injection": {
            "method": STRATEGY,
            "mechanism": "ctypes user32.SendInput KEYEVENTF_UNICODE per char keydown 0x0004 + keyup 0x0006; wVk=0; wScan=ord(ch); sleep 0.05s; bypasses keyboard layout/Shift/IME; no clipboard/no UIA",
        },
        "reverse_clear_plan": {
            "prediction_timing_preclear": "prefilled_dialog_before_clearing",
            "fields_to_clear": ["Find what:", "Replace with:"],
            "method": "keyboard:pyautogui_ctrl_a_backspace",
            "clipboard_used": False,
            "uia_used": False,
            "ocr_or_field_readback": False,
            "after_clear": "click stored preclear Find field predicted center [1158,614] focus-only then 0.5s stable screenshot then predict 5 controls (all in_gt/in_client else safe close fail); prediction_timing=cleared_focus_find_dialog_before_typing",
        },
        "reverse_focus_restore_plan": {
            "label": "Find what:",
            "predicted_center_source": "preclear 3-control predictions (Find what: pred_xy; must be in_gt/in_client)",
            "expected_center": [1158.0, 614.0],
            "method": "mouse:pyautogui_click_focus_only",
            "text_input": False,
            "field_readback": False,
            "clipboard_used": False,
            "uia_used": False,
            "purpose": "restore focus to Find field matching forward empty-dialog focus pixel state before cleared-dialog 5-control prediction",
        },
        "note": "M820 dry-run only: 811 checkpoint filename/sha256/params/vocab/menu GT incl Tools/controls GT/Find Next GT/Close GT/reverse preclear-3 then Ctrl+A+Backspace clear fields then focus-only click stored preclear Find field center then cleared+focus-restored 5-control prediction/chain/SendInput-Unicode plan validated; no desktop/clipboard/live/output",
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
        bp = SCRATCH / f"m820_t{trial_i+1}_s{step_i+1}_{target}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        pyautogui.click(int(round(px)), int(round(py)))
        row["clicked"] = True
        steps.append(f"menu_t{trial_i+1}s{step_i+1}:click_target_menu")
        time.sleep(1.2)
        after_shot = pyautogui.screenshot().convert("RGB")
        row["pd_after"] = M773.M767.M720.pixdiff_f32(after_shot, base_shot)
        ap = SCRATCH / f"m820_t{trial_i+1}_s{step_i+1}_{target}_after.png"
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
        rp = SCRATCH / f"m820_t{trial_i+1}_s{step_i+1}_{target}_restore.png"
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
        "predictions_initial": {}, "predictions": {}, "predictions_timing": None,
        "screenshot_dialog_preclear": None, "screenshot_dialog_for_prediction": None,
        "screenshot_dialog_cleared": None,
        "preclear_predictions": None, "preclear_controls_ok": {}, "preclear_predictions_ok": None,
        "clear_actions": [], "clear_ok": False,
        "focus_restore": None, "focus_restore_ok": False,
        "controls_ok": {}, "clicks": {}, "inputs": {},
        "replace_all_clicked": False, "message_box": None, "dialog": None,
        "dialog_closed": False, "save_ok": False, "disk": None, "close": None, "find_next": None,
        "keyboard_strategy": STRATEGY, "keyboard_method": STRATEGY,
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
        dp = SCRATCH / f"m820_t{trial_i+1}_{phase}_dialog.png"
        shot.save(dp)
        info["screenshot_dialog"] = str(dp.relative_to(ROOT)).replace("\\", "/")
        info["screenshot_dialog_preclear"] = info["screenshot_dialog"]
        info["screenshot_dialog_for_prediction"] = info["screenshot_dialog"]
        info["predictions_timing"] = "empty_dialog_before_typing" if phase == "forward" else "prefilled_dialog_before_clearing"
        preds = M773.W.predict_controls(model, vmap, dev, shot)
        info["predictions_initial"] = preds
        if phase == "reverse":
            # Reopened NPP Replace dialog retains previous Find/Replace text: predict 3 controls on the
            # pre-filled dialog, then clear both fields via predicted centers + Ctrl+A + Backspace (pure
            # keyboard, no clipboard, no UIA, no OCR/readback) and re-predict 5 controls on the cleared dialog.
            info["preclear_predictions"] = preds
            pre_ok = True
            for lab in CONTROL_ORDER:
                p = preds[lab]
                ok_pre = bool(p.get("in_gt") and p.get("in_client"))
                info["preclear_controls_ok"][lab] = ok_pre
                if not ok_pre:
                    pre_ok = False
                    info["failure_reasons"].append(f"preclear_pred_not_in_gt_or_client:{lab}")
            info["preclear_predictions_ok"] = pre_ok
            steps.append(f"replace_{phase}:predict_3_controls_on_prefilled_dialog")
            if not pre_ok:
                cl = M773.W.close_own_dialog(dh, h)
                info["dialog_closed"] = bool(cl.get("closed"))
                steps.append(f"replace_{phase}:preclear_no_blind_click_safe_close")
                nn = new_nonown_windows(trial_before_wins, set(M.tree_pids(pid)), seen_nonown)
                if nn:
                    info["nonown_new_windows"] = nn
                return info
            clear_actions = []
            clear_ok = True
            for lab in ("Find what:", "Replace with:"):
                p = preds[lab]
                px, py = p["pred_xy"]
                act = {
                    "label": lab, "pred_xy": [round(px, 1), round(py, 1)],
                    "in_gt": bool(p.get("in_gt")), "in_client": bool(p.get("in_client")),
                    "click_xy": None, "method": "keyboard:pyautogui_ctrl_a_backspace",
                    "clipboard_used": False, "uia_used": False, "ok": False, "errors": [],
                }
                try:
                    pyautogui.click(int(round(px)), int(round(py)))
                    act["click_xy"] = [round(px, 1), round(py, 1)]
                    time.sleep(0.3)
                    pyautogui.hotkey("ctrl", "a")
                    time.sleep(0.12)
                    pyautogui.press("backspace")
                    time.sleep(0.3)
                    act["ok"] = True
                    steps.append(f"replace_{phase}:clear_field:{lab}:keyboard_ctrl_a_backspace")
                except Exception as e:
                    act["errors"].append(repr(e))
                    clear_ok = False
                    info["failure_reasons"].append(f"clear_field_failed:{lab}")
                clear_actions.append(act)
            info["clear_actions"] = clear_actions
            info["clear_ok"] = bool(clear_ok and len(clear_actions) == 2 and all(a.get("ok") for a in clear_actions))
            if not info["clear_ok"]:
                cl = M773.W.close_own_dialog(dh, h)
                info["dialog_closed"] = bool(cl.get("closed"))
                steps.append(f"replace_{phase}:clear_failed_safe_close")
                nn = new_nonown_windows(trial_before_wins, set(M.tree_pids(pid)), seen_nonown)
                if nn:
                    info["nonown_new_windows"] = nn
                return info
            # Focus-only click stored preclear Find field predicted center to restore Find-field focus
            # pixel state matching the forward empty-dialog distribution (no text input/readback/clipboard/UIA).
            find_pre = preds.get("Find what:") or {}
            fpx, fpy = find_pre.get("pred_xy") or [None, None]
            focus_info = {
                "label": "Find what:", "pred_xy": [round(fpx, 1), round(fpy, 1)] if fpx is not None and fpy is not None else None,
                "in_gt": bool(find_pre.get("in_gt")), "in_client": bool(find_pre.get("in_client")),
                "click_xy": None, "method": "mouse:pyautogui_click_focus_only",
                "clipboard_used": False, "uia_used": False, "text_input": False,
                "field_readback": False, "ok": False, "errors": [],
            }
            try:
                if fpx is None or fpy is None or not (focus_info["in_gt"] and focus_info["in_client"]):
                    raise RuntimeError("find_field_pred_not_in_gt_or_client")
                pyautogui.click(int(round(fpx)), int(round(fpy)))
                focus_info["click_xy"] = [round(fpx, 1), round(fpy, 1)]
                time.sleep(0.45)
                focus_info["ok"] = True
                steps.append(f"replace_{phase}:focus_restore_find_field:mouse_click_focus_only")
            except Exception as e:
                focus_info["errors"].append(repr(e))
                info["failure_reasons"].append("focus_restore_failed")
            info["focus_restore"] = focus_info
            info["focus_restore_ok"] = bool(focus_info.get("ok") and focus_info.get("in_gt") and
                                            focus_info.get("in_client") and
                                            focus_info.get("method") == "mouse:pyautogui_click_focus_only" and
                                            focus_info.get("text_input") is False and
                                            focus_info.get("field_readback") is False and
                                            focus_info.get("clipboard_used") is False and
                                            focus_info.get("uia_used") is False)
            if not info["focus_restore_ok"]:
                cl = M773.W.close_own_dialog(dh, h)
                info["dialog_closed"] = bool(cl.get("closed"))
                steps.append(f"replace_{phase}:focus_restore_failed_safe_close")
                nn = new_nonown_windows(trial_before_wins, set(M.tree_pids(pid)), seen_nonown)
                if nn:
                    info["nonown_new_windows"] = nn
                return info
            time.sleep(0.5)
            shot_cleared, stab2 = M773.W.stable_shot(max_tries=5, interval=0.6, move_xy=(2000, 1200))
            info["dialog_stability_tries_after_clear"] = stab2
            cp = SCRATCH / f"m820_t{trial_i+1}_{phase}_dialog_cleared_focus_find.png"
            shot_cleared.save(cp)
            info["screenshot_dialog_cleared"] = str(cp.relative_to(ROOT)).replace("\\", "/")
            info["screenshot_dialog_cleared_focus_find"] = info["screenshot_dialog_cleared"]
            info["screenshot_dialog_for_prediction"] = info["screenshot_dialog_cleared"]
            shot = shot_cleared
            preds = M773.W.predict_controls(model, vmap, dev, shot)
            info["predictions"] = preds
            info["predictions_timing"] = "cleared_focus_find_dialog_before_typing"
            steps.append(f"replace_{phase}:predict_3_controls_on_cleared_focus_find_dialog")
        else:
            info["predictions"] = preds
            steps.append(f"replace_{phase}:predict_3_controls_on_empty_dialog")

        # Empty/cleared-dialog pre-prediction of Find Next and Close on the SAME pre-typing screenshot (matches offline eval distribution)
        pred_shot_label = info["screenshot_dialog_for_prediction"]
        pred_timing = info["predictions_timing"]
        fn_pred_empty = predict_label_rect(model, vmap, dev, shot, "Find Next", FIND_NEXT_GT)
        close_pred_empty = predict_label_rect(model, vmap, dev, shot, "Close", CLOSE_GT)
        fn_info = {
            "gt": FIND_NEXT_GT, "pred": fn_pred_empty, "pred_xy": fn_pred_empty.get("pred_xy"),
            "in_gt": bool(fn_pred_empty.get("in_gt")), "in_client": bool(fn_pred_empty.get("in_client")),
            "logit": fn_pred_empty.get("logit"), "gt_rank_masked": fn_pred_empty.get("gt_rank_masked"),
            "gt_margin_to_masked_top1": fn_pred_empty.get("gt_margin_to_masked_top1"),
            "infer_seconds": fn_pred_empty.get("infer_seconds"),
            "prediction_screenshot": pred_shot_label, "prediction_timing": pred_timing,
            "clicked": False, "dialog_alive_after_find_next": False,
            "dialog_visible_after_find_next": None, "own_extra_windows_after_find_next": None,
            "own_extra_windows_including_dialog_after_find_next": None,
            "failure_reason": None,
        }
        close_info = {
            "gt": CLOSE_GT, "pred": close_pred_empty, "pred_xy": close_pred_empty.get("pred_xy"),
            "in_gt": bool(close_pred_empty.get("in_gt")), "in_client": bool(close_pred_empty.get("in_client")),
            "logit": close_pred_empty.get("logit"), "gt_rank_masked": close_pred_empty.get("gt_rank_masked"),
            "gt_margin_to_masked_top1": close_pred_empty.get("gt_margin_to_masked_top1"),
            "infer_seconds": close_pred_empty.get("infer_seconds"),
            "prediction_screenshot": pred_shot_label, "prediction_timing": pred_timing,
            "close_clicked": False, "dialog_closed_by_close": False,
            "dialog_visible_after_close": None, "own_extra_windows_after_close": None,
            "failure_reason": None,
        }
        info["find_next"] = fn_info
        info["close"] = close_info
        steps.append(f"replace_{phase}:predict_5_controls_{pred_timing}")
        all_ok = True
        for lab in CONTROL_ORDER:
            p = preds[lab]
            ok = bool(p.get("in_gt") and p.get("in_client"))
            info["controls_ok"][lab] = ok
            if not ok:
                all_ok = False
                info["failure_reasons"].append(f"pred_not_in_gt_or_client:{lab}")
        fn_empty_ok = bool(fn_info["in_gt"] and fn_info["in_client"])
        close_empty_ok = bool(close_info["in_gt"] and close_info["in_client"])
        info["controls_ok"]["Find Next"] = fn_empty_ok
        info["controls_ok"]["Close"] = close_empty_ok
        if not fn_empty_ok:
            all_ok = False
            info["failure_reasons"].append("pred_not_in_gt_or_client:Find Next")
        if not close_empty_ok:
            all_ok = False
            info["failure_reasons"].append("pred_not_in_gt_or_client:Close")
        if not all_ok:
            if not fn_empty_ok:
                fn_info["failure_reason"] = "find_next_pred_not_in_gt"
            if not close_empty_ok:
                close_info["failure_reason"] = "close_pred_not_in_gt"
            cl = M773.W.close_own_dialog(dh, h)
            info["dialog_closed"] = cl["closed"]
            steps.append(f"replace_{phase}:no_blind_click_safe_close")
            nn = new_nonown_windows(trial_before_wins, set(M.tree_pids(pid)), seen_nonown)
            if nn:
                info["nonown_new_windows"] = nn
            return info

        # Pure SendInput Unicode keyboard input (NO clipboard, NO UIA, NO Ctrl+C readback gate)
        for label, token in (("Find what:", find_txt), ("Replace with:", rep_txt)):
            inp = input_field_sendinput(label, token, preds[label], steps)
            info["inputs"][label] = inp
            if not inp.get("ok"):
                info["failure_reasons"].append("input_failed:" + label)
                info["failure_reasons"].append(inp.get("failure_reason") or "input_not_ok")
        both_ok = all(
            (info["inputs"].get(lab) or {}).get("ok") and
            (info["inputs"].get(lab) or {}).get("typed_len") == len(tok) and
            (info["inputs"].get(lab) or {}).get("input_method") == STRATEGY
            for lab, tok in (("Find what:", find_txt), ("Replace with:", rep_txt))
        )
        if not both_ok:
            cl = M773.W.close_own_dialog(dh, h)
            info["dialog_closed"] = cl["closed"]
            steps.append(f"replace_{phase}:input_fail_no_replaceall_click_safe_close")
            return info
        steps.append(f"replace_{phase}:inputs_typed_ok")
        # Click stored Find Next coordinate (pre-predicted on empty dialog), verify dialog remains alive
        if fn_info["in_gt"] and fn_info["in_client"]:
            fpx, fpy = fn_info["pred"]["pred_xy"]
            pyautogui.click(int(round(fpx)), int(round(fpy)))
            fn_info["clicked"] = True
            fn_info["click_xy"] = [round(fpx, 1), round(fpy, 1)]
            steps.append(f"replace_{phase}:click_stored_find_next")
            time.sleep(0.5)
            dh_vis_fn = bool(win32gui.IsWindowVisible(dh))
            extra_fn_all = CAP.own_extra_windows(pid, h)
            # CAP.own_extra_windows lists all visible own windows besides main h, INCLUDING the Replace dialog dh itself.
            extra_fn = [oh for oh in extra_fn_all if oh != dh]
            alive_fn = bool(dh_vis_fn and len(extra_fn) == 0)
            fn_info["dialog_visible_after_find_next"] = dh_vis_fn
            fn_info["own_extra_windows_after_find_next"] = len(extra_fn)
            fn_info["own_extra_windows_including_dialog_after_find_next"] = len(extra_fn_all)
            fn_info["dialog_alive_after_find_next"] = alive_fn
            if alive_fn:
                steps.append(f"replace_{phase}:find_next_dialog_alive")
                info["find_next_ok"] = True
            else:
                fn_info["failure_reason"] = "find_next_dialog_not_alive_after_click"
                info["failure_reasons"].append("find_next_dialog_not_alive_after_click")
                info["find_next"] = fn_info
                cl_fn = M773.W.close_own_dialog(dh, h)
                info["dialog_closed"] = bool(cl_fn.get("closed"))
                steps.append(f"replace_{phase}:find_next_failed_safe_close")
                return info
        else:
            fn_info["failure_reason"] = "find_next_pred_not_in_gt"
            info["failure_reasons"].append("find_next_pred_not_in_gt")
            info["find_next"] = fn_info
            cl_fn = M773.W.close_own_dialog(dh, h)
            info["dialog_closed"] = bool(cl_fn.get("closed"))
            steps.append(f"replace_{phase}:find_next_pred_invalid_safe_close")
            return info
        info["find_next"] = fn_info
        find_next_ok = bool(fn_info["in_gt"] and fn_info["in_client"] and
                            fn_info["clicked"] and fn_info["dialog_alive_after_find_next"])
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
        # Click stored Close coordinate (pre-predicted on empty dialog), verify dialog closed
        if close_info["in_gt"] and close_info["in_client"]:
            cpx, cpy = close_info["pred"]["pred_xy"]
            pyautogui.click(int(round(cpx)), int(round(cpy)))
            close_info["close_clicked"] = True
            close_info["click_xy"] = [round(cpx, 1), round(cpy, 1)]
            steps.append(f"replace_{phase}:click_stored_close")
            time.sleep(0.8)
            extra_after_close = CAP.own_extra_windows(pid, h)
            vis_after = bool(win32gui.IsWindowVisible(dh))
            closed_by_close = bool((not vis_after) and len(extra_after_close) == 0)
            close_info["dialog_visible_after_close"] = vis_after
            close_info["own_extra_windows_after_close"] = len(extra_after_close)
            close_info["dialog_closed_by_close"] = closed_by_close
            if closed_by_close:
                info["dialog_closed"] = True
                steps.append(f"replace_{phase}:dialog_closed_by_predicted_close")
            else:
                close_info["failure_reason"] = "close_click_did_not_close"
                info["failure_reasons"].append("close_click_did_not_close")
                cl2 = M773.W.close_own_dialog(dh, h)
                info["dialog_closed"] = bool(cl2.get("closed"))
                steps.append(f"replace_{phase}:close_click_failed_safe_close")
        else:
            close_info["failure_reason"] = "close_pred_not_in_gt"
            info["failure_reasons"].append("close_pred_not_in_gt")
            cl2 = M773.W.close_own_dialog(dh, h)
            info["dialog_closed"] = bool(cl2.get("closed"))
            steps.append(f"replace_{phase}:close_pred_invalid_safe_close")
        info["close"] = close_info
        close_ok = bool(close_info["in_gt"] and close_info["in_client"] and
                        close_info["close_clicked"] and close_info["dialog_closed_by_close"])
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
            disk_ok = bool(txt == EXPECTED_FORWARD and disk["new_count"] == 2 and disk["old_count"] == 0)
        else:
            disk["equals_original"] = bool(raw_b == original_text.encode("utf-8"))
            disk["orig_sha256"] = sha256_text(original_text)
            disk_ok = bool(raw_b == original_text.encode("utf-8") and disk["old_count"] == 2 and disk["new_count"] == 0)
        info["disk"] = disk
        info["disk_ok"] = disk_ok
        info["close_ok"] = close_ok
        info["find_next_ok"] = find_next_ok
        info["ok"] = bool(disk_ok and close_ok and find_next_ok)
        steps.append(f"replace_{phase}:disk_verify")
        if not disk_ok:
            info["failure_reasons"].append(f"{phase}_disk_verify_failed")
        if not close_ok:
            info["failure_reasons"].append(f"{phase}_close_failed")
        if not find_next_ok:
            info["failure_reasons"].append(f"{phase}_find_next_failed")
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
    assert M819_PREREG.exists(), "M819_PREREG missing"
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
                              "note": "M820 abort: unexpected desktop size"}})
        return
    existing = M767.existing_npp_processes()
    if existing:
        write_abort("existing_notepadpp_process", "existing user Notepad++ process present; never touch user process", t_all,
                    {"existing": existing, "meta": {"desktop_probe_size": probe_size,
                                                    "state_version_before": state_v,
                                                    "budget_before": budget,
                                                    "no_training": True, "no_collection": True,
                                                    "no_live": True, "desktop_untouched": True,
                                                    "note": "M820 abort: existing user NPP process"}})
        return

    ckpt_bytes, ckpt_sha = verify_ckpt_807()
    model, vocab, vmap, ck = load_model_807()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(dev).eval()
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] {CKPT_811.name} bytes={ckpt_bytes} sha256={ckpt_sha[:12]} params={n_params} vocab={len(vocab)} dev={dev}", flush=True)

    txt_path = SCRATCH / "m820_live_doc.txt"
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
            "trial": ti + 1, "success": False, "menu_strict_all": False,
            "menu_steps": [], "forward_ok": False, "reverse_ok": False,
            "reverse_attempted": False, "reverse_skipped": False,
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
            # Part 1: 6-step menu sequence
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
                print(f"[trial {ti+1}/{TRIALS} menu {si+1}/6 {target}] pred={step_row.get('pred_xy')} "
                      f"in_gt={step_row.get('pred_in_gt')} menu={step_row.get('menu_opened')} "
                      f"restored={step_row.get('restored')} strict={step_row.get('strict')} "
                      f"pd_r={step_row.get('pd_restore')} err={step_row.get('error')}", flush=True)
                if (not (step_row.get("pred_in_gt") and step_row.get("pred_in_client"))) or step_row.get("error"):
                    break
            row["menu_strict_all"] = bool(menu_strict_all and len(row["menu_steps"]) == len(MENU_SEQUENCE))
            # Part 2: Replace All reversible disk closed loop (forward + reverse; SendInput Unicode)
            fwd = run_replace_phase(model, vmap, dev, proc, h, ti, "forward", TOKEN_OLD, TOKEN_NEW,
                                    ORIGINAL_TEXT, steps, txt_path, trial_before_wins, seen_nonown)
            row["forward"] = fwd
            row["forward_ok"] = bool(fwd.get("ok"))
            if fwd.get("nonown_new_windows"):
                row["nonown_new_windows"].extend(fwd["nonown_new_windows"])
            try:
                pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m820_t{ti+1}_after_forward.png")
            except Exception:
                pass
            if row["forward_ok"]:
                row["reverse_attempted"] = True
                rev = run_replace_phase(model, vmap, dev, proc, h, ti, "reverse", TOKEN_NEW, TOKEN_OLD,
                                        ORIGINAL_TEXT, steps, txt_path, trial_before_wins, seen_nonown)
                row["reverse"] = rev
                row["reverse_ok"] = bool(rev.get("ok"))
                if rev.get("nonown_new_windows"):
                    row["nonown_new_windows"].extend(rev["nonown_new_windows"])
                try:
                    pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m820_t{ti+1}_after_reverse.png")
                except Exception:
                    pass
                row["failure_reasons"].extend([f"replace_reverse:{x}" for x in rev.get("failure_reasons", [])])
            else:
                row["reverse_attempted"] = False
                row["reverse_skipped"] = True
                row["reverse_ok"] = False
                row["reverse"] = {"skipped": True, "reason": "forward_not_ok"}
            row["failure_reasons"].extend([f"replace_forward:{x}" for x in fwd.get("failure_reasons", [])])
            for ph_name, ph in (("forward", fwd), ("reverse", row.get("reverse") or {})):
                if isinstance(ph, dict) and ph.get("errors"):
                    row["errors"].extend([f"replace_{ph_name}:{e}" for e in ph["errors"]])
                    errors.extend({"trial": ti + 1, "stage": "replace_" + ph_name, "error": e} for e in ph["errors"])
            # Failure safety: restore own scratch original bytes from memory before kill
            orig_b = ORIGINAL_TEXT.encode("utf-8")
            cur_b = txt_path.read_bytes() if txt_path.exists() else b""
            row["disk_before_cleanup_sha256"] = sha256_bytes(cur_b)
            row["disk_before_cleanup_equals_original"] = bool(cur_b == orig_b)
            row["restored_from_memory_after_failure"] = False
            if (not (row["menu_strict_all"] and row["forward_ok"] and row.get("reverse_attempted") and row["reverse_ok"])) and cur_b != orig_b:
                try:
                    txt_path.write_bytes(orig_b)
                    row["restored_from_memory_after_failure"] = True
                    row["restored_sha256"] = sha256_text(ORIGINAL_TEXT)
                    steps.append("restore_original_bytes_from_memory_before_kill")
                except Exception as e:
                    row["restore_error"] = repr(e)
                    errors.append({"trial": ti + 1, "error": "restore_failed:" + repr(e)})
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
            row["trial_chain_success"] = bool(row["menu_strict_all"] and row["forward_ok"] and
                                              row.get("reverse_attempted") and row["reverse_ok"] and
                                              row["after_kill_ok"] and row["cleanup_ok_trial"])
            row["success"] = row["trial_chain_success"]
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
    temp_left = [str(p) for p in SCRATCH.glob("m820_live_doc.txt")]
    global_cleanup_ok = bool(len(alive) == 0 and len(npp_left) == 0 and len(temp_left) == 0 and len(global_nonown_new) == 0)
    trial_cleanup_ok = all(r.get("cleanup_ok_trial", False) for r in trials)
    cleanup_ok = bool(global_cleanup_ok and trial_cleanup_ok)
    # aggregates
    all_menu_steps = [s for r in trials for s in r.get("menu_steps", [])]
    total_menu_steps = len(all_menu_steps)
    menu_strict = sum(1 for s in all_menu_steps if s.get("strict"))
    menu_restored = sum(1 for s in all_menu_steps if s.get("restored"))
    menu_pic = sum(1 for s in all_menu_steps if s.get("pred_in_client"))
    menu_pig = sum(1 for s in all_menu_steps if s.get("pred_in_gt"))
    menu_opened = sum(1 for s in all_menu_steps if s.get("menu_opened"))
    menu_by_label = {}
    for lab in MENU_SEQUENCE:
        sub = [s for s in all_menu_steps if s.get("target") == lab]
        menu_by_label[lab] = {
            "n": len(sub),
            "in_gt": sum(1 for s in sub if s.get("pred_in_gt")),
            "in_client": sum(1 for s in sub if s.get("pred_in_client")),
            "menu_opened": sum(1 for s in sub if s.get("menu_opened")),
            "restored": sum(1 for s in sub if s.get("restored")),
            "strict": sum(1 for s in sub if s.get("strict")),
        }
    # Replace All + Close predictions/inputs (SendInput Unicode, no readback gate)
    replace_preds = []
    preclear_preds = []
    clear_actions_checked = []
    focus_restore_checked = []
    close_checked = []
    find_next_checked = []
    inputs_checked = []
    all_inputs_sendinput = True
    all_inputs_no_clipboard = True
    reverse_exec_count = sum(1 for r in trials if r.get("reverse_attempted"))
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
            if pname == "reverse" and isinstance(ph, dict):
                pre = ph.get("preclear_predictions") or {}
                for lab in CONTROL_ORDER:
                    p = pre.get(lab)
                    if p:
                        preclear_preds.append({"trial": r.get("trial"), "phase": pname, "label": lab,
                                               "pred_xy": p.get("pred_xy"), "in_gt": p.get("in_gt"),
                                               "in_client": p.get("in_client"), "logit": p.get("logit"),
                                               "gt_rank_masked": p.get("gt_rank_masked"),
                                               "gt_margin_to_masked_top1": p.get("gt_margin_to_masked_top1"),
                                               "infer_seconds": p.get("infer_seconds")})
                for act in (ph.get("clear_actions") or []):
                    clear_actions_checked.append({
                        "trial": r.get("trial"), "phase": pname, "label": act.get("label"),
                        "pred_xy": act.get("pred_xy"), "in_gt": act.get("in_gt"),
                        "in_client": act.get("in_client"), "click_xy": act.get("click_xy"),
                        "method": act.get("method"), "clipboard_used": act.get("clipboard_used"),
                        "uia_used": act.get("uia_used"), "ok": act.get("ok"),
                    })
                fr = ph.get("focus_restore")
                if fr:
                    focus_restore_checked.append({
                        "trial": r.get("trial"), "phase": pname, "label": fr.get("label"),
                        "pred_xy": fr.get("pred_xy"), "in_gt": fr.get("in_gt"),
                        "in_client": fr.get("in_client"), "click_xy": fr.get("click_xy"),
                        "method": fr.get("method"), "clipboard_used": fr.get("clipboard_used"),
                        "uia_used": fr.get("uia_used"), "text_input": fr.get("text_input"),
                        "field_readback": fr.get("field_readback"), "ok": fr.get("ok"),
                    })
            fn = ph.get("find_next") if isinstance(ph, dict) else None
            if fn:
                find_next_checked.append({
                    "trial": r.get("trial"), "phase": pname,
                    "pred_xy": fn.get("pred_xy"), "in_gt": fn.get("in_gt"),
                    "in_client": fn.get("in_client"), "logit": fn.get("logit"),
                    "gt_rank_masked": fn.get("gt_rank_masked"),
                    "gt_margin_to_masked_top1": fn.get("gt_margin_to_masked_top1"),
                    "infer_seconds": fn.get("infer_seconds"),
                    "clicked": fn.get("clicked"),
                    "dialog_alive_after_find_next": fn.get("dialog_alive_after_find_next"),
                    "dialog_visible_after_find_next": fn.get("dialog_visible_after_find_next"),
                    "own_extra_windows_after_find_next": fn.get("own_extra_windows_after_find_next"),
                    "failure_reason": fn.get("failure_reason"),
                    "ok": bool(fn.get("in_gt") and fn.get("in_client") and fn.get("clicked") and
                               fn.get("dialog_alive_after_find_next")),
                })
            cl = ph.get("close") if isinstance(ph, dict) else None
            if cl:
                close_checked.append({
                    "trial": r.get("trial"), "phase": pname,
                    "pred_xy": cl.get("pred_xy"), "in_gt": cl.get("in_gt"),
                    "in_client": cl.get("in_client"), "logit": cl.get("logit"),
                    "gt_rank_masked": cl.get("gt_rank_masked"),
                    "gt_margin_to_masked_top1": cl.get("gt_margin_to_masked_top1"),
                    "infer_seconds": cl.get("infer_seconds"),
                    "close_clicked": cl.get("close_clicked"),
                    "dialog_closed_by_close": cl.get("dialog_closed_by_close"),
                    "dialog_visible_after_close": cl.get("dialog_visible_after_close"),
                    "own_extra_windows_after_close": cl.get("own_extra_windows_after_close"),
                    "failure_reason": cl.get("failure_reason"),
                    "ok": bool(cl.get("in_gt") and cl.get("in_client") and cl.get("close_clicked") and
                               cl.get("dialog_closed_by_close")),
                })
            if isinstance(ph, dict) and ph.get("inputs"):
                for lab in ("Find what:", "Replace with:"):
                    inp = (ph.get("inputs") or {}).get(lab) or {}
                    ok = bool(inp.get("ok") and inp.get("input_method") == STRATEGY and inp.get("typed_len") == inp.get("token_len"))
                    if not inp.get("ok") or inp.get("input_method") != STRATEGY:
                        all_inputs_sendinput = False
                    if inp.get("clipboard_used") or inp.get("clipboard_paste_used"):
                        all_inputs_no_clipboard = False
                    inputs_checked.append({"trial": r.get("trial"), "phase": pname, "label": lab,
                                           "input_method": inp.get("input_method"),
                                           "typed_len": inp.get("typed_len"),
                                           "sendinput_chars_sent": inp.get("sendinput_chars_sent"),
                                           "sendinput_units": inp.get("sendinput_units"),
                                           "clipboard_used": inp.get("clipboard_used"),
                                           "clipboard_paste_used": inp.get("clipboard_paste_used"),
                                           "uia_used": inp.get("uia_used"), "ok": ok})
    ra_preds = [p for p in replace_preds if p["label"] == "Replace All"]
    ra_n = len(ra_preds)
    ra_in_gt = sum(1 for p in ra_preds if p.get("in_gt"))
    replace_by_label = {}
    forward_by_label = {}
    reverse_by_label = {}
    for lab in CONTROL_ORDER:
        sub = [p for p in replace_preds if p["label"] == lab]
        replace_by_label[lab] = {
            "n": len(sub), "in_gt": sum(1 for p in sub if p.get("in_gt")),
            "in_client": sum(1 for p in sub if p.get("in_client")),
            "preds": sub,
        }
        fsub = [p for p in sub if p["phase"] == "forward"]
        rsub = [p for p in sub if p["phase"] == "reverse"]
        forward_by_label[lab] = {"n": len(fsub), "in_gt": sum(1 for p in fsub if p.get("in_gt")),
                                 "in_client": sum(1 for p in fsub if p.get("in_client"))}
        reverse_by_label[lab] = {"n": len(rsub), "in_gt": sum(1 for p in rsub if p.get("in_gt")),
                                 "in_client": sum(1 for p in rsub if p.get("in_client"))}
    close_forward = [c for c in close_checked if c["phase"] == "forward"]
    close_reverse = [c for c in close_checked if c["phase"] == "reverse"]
    close_ok_n = sum(1 for c in close_checked if c["ok"])
    fn_forward = [c for c in find_next_checked if c["phase"] == "forward"]
    fn_reverse = [c for c in find_next_checked if c["phase"] == "reverse"]
    fn_ok_n = sum(1 for c in find_next_checked if c["ok"])
    combined_trials = sum(1 for r in trials if r.get("success"))
    forward_ok = sum(1 for r in trials if r.get("forward_ok"))
    reverse_ok = sum(1 for r in trials if r.get("reverse_ok"))
    after_kill_ok = sum(1 for r in trials if r.get("after_kill_ok"))
    menu_strict_trials = sum(1 for r in trials if r.get("menu_strict_all"))
    all_menu_preds_ok = bool(len(all_menu_steps) > 0 and all(
        s.get("pred_in_gt") and s.get("pred_in_client") for s in all_menu_steps))
    all_replace_preds_ok = bool(len(replace_preds) > 0 and all(
        p.get("in_gt") and p.get("in_client") for p in replace_preds))
    all_close_preds_ok = bool(len(close_checked) > 0 and all(
        c.get("in_gt") and c.get("in_client") for c in close_checked))
    all_fn_preds_ok = bool(len(find_next_checked) > 0 and all(
        c.get("in_gt") and c.get("in_client") for c in find_next_checked))
    all_preclear_preds_ok = bool(len(preclear_preds) > 0 and all(
        p.get("in_gt") and p.get("in_client") for p in preclear_preds))
    reverse_preclear_all_ok = bool(len(preclear_preds) == reverse_exec_count * 3 and reverse_exec_count >= 2 and
                                   all(p.get("in_gt") and p.get("in_client") for p in preclear_preds))
    clear_actions_all_ok = bool(len(clear_actions_checked) == reverse_exec_count * 2 and reverse_exec_count >= 2 and
                                all(a.get("ok") and a.get("method") == "keyboard:pyautogui_ctrl_a_backspace" and
                                    a.get("clipboard_used") is False and a.get("uia_used") is False
                                    for a in clear_actions_checked))
    clear_actions_method_all_ok = bool(len(clear_actions_checked) == reverse_exec_count * 2 and reverse_exec_count >= 2 and
                                       all(a.get("method") == "keyboard:pyautogui_ctrl_a_backspace" for a in clear_actions_checked))
    focus_restore_all_ok = bool(len(focus_restore_checked) == reverse_exec_count and reverse_exec_count >= 2 and
                                all(f.get("ok") and f.get("in_gt") and f.get("in_client") and
                                    f.get("method") == "mouse:pyautogui_click_focus_only" and
                                    f.get("text_input") is False and f.get("field_readback") is False and
                                    f.get("clipboard_used") is False and f.get("uia_used") is False
                                    for f in focus_restore_checked))
    focus_restore_method_all_ok = bool(len(focus_restore_checked) == reverse_exec_count and reverse_exec_count >= 2 and
                                       all(f.get("method") == "mouse:pyautogui_click_focus_only" for f in focus_restore_checked))
    forward_close_all_3_ok = bool(len(close_forward) == 3 and all(c["ok"] for c in close_forward))
    reverse_close_ok = bool(len(close_reverse) == reverse_exec_count and reverse_exec_count >= 2 and
                            all(c["ok"] for c in close_reverse))
    forward_find_next_all_3_ok = bool(len(fn_forward) == 3 and all(c["ok"] for c in fn_forward))
    reverse_find_next_ok = bool(len(fn_reverse) == reverse_exec_count and reverse_exec_count >= 2 and
                                all(c["ok"] for c in fn_reverse))
    forward_replace_controls_each_3_ok = bool(all(
        forward_by_label[lab]["n"] == 3 and forward_by_label[lab]["in_gt"] == 3 and forward_by_label[lab]["in_client"] == 3
        for lab in CONTROL_ORDER))
    reverse_replace_ok = bool(reverse_exec_count >= 2 and all(
        reverse_by_label[lab]["n"] == reverse_exec_count and reverse_by_label[lab]["in_gt"] == reverse_exec_count and
        reverse_by_label[lab]["in_client"] == reverse_exec_count for lab in CONTROL_ORDER))
    criteria = {
        "gate_m819_prereg_exists": True,
        "trials_completed_3": bool(len(trials) == TRIALS),
        "no_training_no_collection": True,
        "combined_chain_trials_ge_2": bool(combined_trials >= 2),
        "forward_disk_ok_ge_2": bool(forward_ok >= 2),
        "reverse_disk_ok_ge_2": bool(reverse_ok >= 2),
        "after_kill_ok_ge_2": bool(after_kill_ok >= 2),
        "menu_step_strict_eq_18": bool(menu_strict == 18 and total_menu_steps == 18),
        "menu_restored_eq_18": bool(menu_restored == 18),
        "menu_pred_in_client_eq_18": bool(menu_pic == 18),
        "menu_opened_eq_18": bool(menu_opened == 18),
        "menu_labels_each_3_in_gt": bool(all(
            menu_by_label[lab]["n"] == 3 and menu_by_label[lab]["in_gt"] == 3 and menu_by_label[lab]["in_client"] == 3
            for lab in MENU_SEQUENCE)),
        "all_executed_predictions_in_gt": bool(all_menu_preds_ok and all_replace_preds_ok and all_close_preds_ok and all_fn_preds_ok and all_preclear_preds_ok),
        "forward_replace_controls_each_3_in_gt": forward_replace_controls_each_3_ok,
        "reverse_replace_all_controls_in_gt": reverse_replace_ok,
        "forward_find_next_all_3_ok": forward_find_next_all_3_ok,
        "reverse_find_next_executed_ge_2_all_ok": reverse_find_next_ok,
        "forward_close_all_3_ok": forward_close_all_3_ok,
        "reverse_close_executed_ge_2_all_ok": reverse_close_ok,
        "reverse_preclear_controls_all_ok": reverse_preclear_all_ok,
        "reverse_clear_actions_all_ok": clear_actions_all_ok,
        "clear_actions_method_all_keyboard_ctrl_a_backspace": clear_actions_method_all_ok,
        "reverse_focus_restore_find_field_all_ok": focus_restore_all_ok,
        "focus_restore_method_all_mouse_click_focus_only": focus_restore_method_all_ok,
        "replace_all_predictions_eq_6": bool(ra_n == 6),
        "replace_all_in_gt_eq_6": bool(ra_in_gt == 6),
        "input_method_all_sendinput_unicode": bool(all_inputs_sendinput and len(inputs_checked) > 0),
        "clipboard_touched_false": True,
        "clipboard_paste_count_zero": True,
        "clipboard_copy_count_zero": True,
        "clipboard_api_calls_zero": True,
        "clipboard_content_never_logged": True,
        "inputs_clipboard_untouched": bool(all_inputs_no_clipboard),
        "no_uia_input_calls": True,
        "uia_input_calls_zero": True,
        "cleanup_ok": cleanup_ok,
        "guard_violations_zero": bool(guard_violations == 0),
        "nonown_new_windows_zero": bool(nonown_total == 0),
        "errors_empty": bool(len(errors) == 0),
    }
    verdict = "820-ok" if all(criteria.values()) else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": (
                "M820 restricted live (M819_PREREG) using M811 partial checkpoint policy_gui_ground_m811_npp_v4.pt "
                "(759,973 bytes sha256 319f24fe...; V_task=12, 188,588 params, split=fresh; no training; NOT retroactively "
                "811-ok/807-ok): 6-step reversible menu File->Edit->Search->View->Settings->Tools + forward empty-dialog "
                "5-control pre-prediction (Find what:/Replace with:/Replace All/Find Next [1419,602,137,23]/Close "
                "[1419,729,137,23]; all in_gt/in_client else safe close fail) + SendInput Unicode pure keyboard Replace "
                "All + Find Next click verify dialog alive excluding dh + Close click verify dialog_closed_by_close + "
                "reverse reopened pre-filled dialog: predict Find what:/Replace with:/Replace All 3 controls (all "
                "in_gt/in_client else safe close fail), click predicted Find/Replace field centers and Ctrl+A+Backspace "
                "clear retained text (pure keyboard, no clipboard, no UIA, no OCR/field readback; method recorded "
                "keyboard:pyautogui_ctrl_a_backspace), click stored preclear Find field predicted center focus-only "
                "(mouse:pyautogui_click_focus_only; no text input/no readback/no clipboard/no UIA) to restore Find-field "
                "focus pixel state matching forward empty dialog, stable screenshot, predict 5 controls on cleared+"
                "focus-restored dialog (all in_gt/in_client else safe close fail; "
                "prediction_timing=cleared_focus_find_dialog_before_typing), fill reverse "
                "fields SendInput Unicode M770_NEW/M770_OLD, stored Find Next click dialog alive, stored Replace All "
                "msgbox safe, stored Close dialog_closed_by_close, Ctrl+S disk semantic verify (NO clipboard use at all; "
                "NO UIA; NO readback gate; 0 training/0 collection; 1 live session); own NPP -multiInst -nosession + own "
                "scratch ASCII doc m820_live_doc.txt (2x M770_OLD, CRLF, len47, sha 7f39230c...; recreated per "
                "trial/deleted; failure restore original bytes); per trial same own NPP/doc: Part1 6-step menu sequence "
                "screenshot-only sliding mask [2,0,2558,1390], baseline stability, menu opened verify, Esc, restore "
                "loop<=3 pd_restore<0.05; Part2 forward/reverse Replace All + Find Next + predicted Close button as above; "
                "input keyboard:sendinput_unicode via ctypes user32.SendInput KEYEVENTF_UNICODE per char keydown 0x0004 "
                "+ keyup 0x0006 wVk=0 wScan=ord(ch) sleep 0.05s; no blind click; forward exact expected_forward NEW=2/OLD=0; "
                "reverse exact original bytes/sha256; if forward fails skip reverse; own kill_tree after-kill exact "
                "original; temp delete; cleanup/guard0/nonown0/errors[]; clipboard_touched=false paste=0 copy=0 api_calls=0)."
            ),
            "seconds": round(time.time() - t_all, 1),
            "state_version_before": state_v,
            "budget_before": budget,
            "no_training": True, "no_collection": True,
            "desktop_probe_size": probe_size,
            "checkpoint": str(CKPT_811.relative_to(ROOT)).replace("\\", "/"),
            "checkpoint_bytes": ckpt_bytes, "checkpoint_sha256": ckpt_sha,
            "checkpoint_expected_sha256": CKPT_811_SHA256,
            "model_version": ck.get("version"),
            "arch": ck.get("arch"), "params": n_params, "vocab_size": len(vocab),
            "split": ck.get("split"),
            "trials": TRIALS, "menu_sequence": MENU_SEQUENCE, "menu_steps_total": TRIALS * len(MENU_SEQUENCE),
            "replace_phases_total": TRIALS * 2,
            "tokens": {"old": TOKEN_OLD, "new": TOKEN_NEW},
            "original_sha256": sha256_text(ORIGINAL_TEXT),
            "original_len": len(ORIGINAL_TEXT.encode("utf-8")),
            "menu_gt": MENU_GT, "control_gt": CONTROL_GT, "close_gt": CLOSE_GT, "find_next_gt": FIND_NEXT_GT,
            "mask_rect": M767.NPP_MASK_RECT,
            "close_checked": close_checked,
            "find_next_checked": find_next_checked,
            "preclear_predictions_checked": preclear_preds,
            "clear_actions_checked": clear_actions_checked,
            "focus_restore_checked": focus_restore_checked,
            "clipboard_touched": False,
            "clipboard_paste_count": 0,
            "clipboard_copy_count": 0,
            "clipboard_api_calls": 0,
            "clipboard_content_never_logged": True,
            "uia_input_calls": 0,
            "uia_control_addressing_calls": 0,
            "injection_mechanism": "keyboard:sendinput_unicode (ctypes user32.SendInput KEYEVENTF_UNICODE per char; no clipboard/no UIA)",
            "criteria": criteria,
            "inputs_checked": inputs_checked,
            "summary": {
                "combined_chain_trials": combined_trials,
                "menu_strict_trials": menu_strict_trials,
                "forward_disk_ok": forward_ok, "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
                "menu_total_steps": total_menu_steps, "menu_step_strict": menu_strict,
                "menu_restored": menu_restored, "menu_pred_in_client": menu_pic, "menu_pred_in_gt": menu_pig,
                "menu_opened": menu_opened, "menu_by_label": menu_by_label,
                "replace_all_in_gt": [ra_in_gt, ra_n],
                "replace_all_by_label": {k: [v["in_gt"], v["n"]] for k, v in replace_by_label.items()},
                "close_ok": [close_ok_n, len(close_checked)],
                "close_forward_ok": [sum(1 for c in close_forward if c["ok"]), len(close_forward)],
                "close_reverse_ok": [sum(1 for c in close_reverse if c["ok"]), len(close_reverse)],
                "find_next_ok": [fn_ok_n, len(find_next_checked)],
                "find_next_forward_ok": [sum(1 for c in fn_forward if c["ok"]), len(fn_forward)],
                "find_next_reverse_ok": [sum(1 for c in fn_reverse if c["ok"]), len(fn_reverse)],
                "reverse_exec_count": reverse_exec_count,
                "reverse_preclear_in_gt": [sum(1 for p in preclear_preds if p.get("in_gt")), len(preclear_preds)],
                "reverse_preclear_in_client": [sum(1 for p in preclear_preds if p.get("in_client")), len(preclear_preds)],
                "reverse_preclear_all_ok": reverse_preclear_all_ok,
                "clear_actions_ok": [sum(1 for a in clear_actions_checked if a.get("ok")), len(clear_actions_checked)],
                "clear_actions_method_all_keyboard_ctrl_a_backspace": clear_actions_method_all_ok,
                "focus_restore_ok": [sum(1 for f in focus_restore_checked if f.get("ok")), len(focus_restore_checked)],
                "focus_restore_method_all_mouse_click_focus_only": focus_restore_method_all_ok,
                "input_method_all_sendinput_unicode": all_inputs_sendinput,
                "inputs_clipboard_untouched": all_inputs_no_clipboard,
                "guard_violations": guard_violations, "nonown_new_windows_total": nonown_total,
                "errors": errors, "cleanup_ok": cleanup_ok,
                "launched_pids": launched_pids, "alive_launched_pids_after": alive,
                "npp_processes_after": npp_left, "temp_txt_left": temp_left,
                "global_nonown_new_windows": global_nonown_new,
            },
        },
        "trials": trials,
        "replace_predictions_by_label": replace_by_label,
        "menu_by_label": menu_by_label,
        "close_checked": close_checked,
        "find_next_checked": find_next_checked,
        "preclear_predictions_checked": preclear_preds,
        "clear_actions_checked": clear_actions_checked,
        "focus_restore_checked": focus_restore_checked,
        "errors": errors,
        "summary": {
            "combined_chain_trials": combined_trials,
            "menu_strict_trials": menu_strict_trials,
            "menu_step_strict": menu_strict, "menu_total_steps": total_menu_steps,
            "menu_restored": menu_restored, "menu_pred_in_client": menu_pic,
            "menu_opened": menu_opened,
            "replace_all_in_gt": ra_in_gt, "replace_all_n": ra_n,
            "close_ok": close_ok_n, "close_n": len(close_checked),
            "close_forward_ok": sum(1 for c in close_forward if c["ok"]),
            "close_reverse_ok": sum(1 for c in close_reverse if c["ok"]),
            "find_next_ok": fn_ok_n, "find_next_n": len(find_next_checked),
            "find_next_forward_ok": sum(1 for c in fn_forward if c["ok"]),
            "find_next_reverse_ok": sum(1 for c in fn_reverse if c["ok"]),
            "reverse_exec_count": reverse_exec_count,
            "reverse_preclear_in_gt": sum(1 for p in preclear_preds if p.get("in_gt")),
            "reverse_preclear_n": len(preclear_preds),
            "reverse_preclear_all_ok": reverse_preclear_all_ok,
            "clear_actions_ok": sum(1 for a in clear_actions_checked if a.get("ok")),
            "clear_actions_n": len(clear_actions_checked),
            "focus_restore_ok": sum(1 for f in focus_restore_checked if f.get("ok")),
            "focus_restore_n": len(focus_restore_checked),
            "forward_disk_ok": forward_ok, "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
            "input_method_all_sendinput_unicode": all_inputs_sendinput,
            "inputs_clipboard_untouched": all_inputs_no_clipboard,
            "clipboard_touched": False, "clipboard_paste_count": 0, "clipboard_copy_count": 0,
            "clipboard_api_calls": 0, "clipboard_content_never_logged": True,
            "uia_input_calls": 0,
            "cleanup_ok": cleanup_ok, "guard_violations": guard_violations,
            "nonown_new_windows_total": nonown_total, "errors": errors,
        },
        "verdict": verdict,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} combined_trials={combined_trials}/{TRIALS} "
          f"menu_strict={menu_strict}/{total_menu_steps} menu_restored={menu_restored}/{total_menu_steps} "
          f"menu_pic={menu_pic}/{total_menu_steps} menu_opened={menu_opened}/{total_menu_steps} "
          f"ReplaceAll_in_gt={ra_in_gt}/{ra_n} FindNext_ok={fn_ok_n}/{len(find_next_checked)} "
          f"(fwd {sum(1 for c in fn_forward if c['ok'])}/{len(fn_forward)}, rev {sum(1 for c in fn_reverse if c['ok'])}/{len(fn_reverse)}) "
          f"Close_ok={close_ok_n}/{len(close_checked)} "
          f"(fwd {sum(1 for c in close_forward if c['ok'])}/{len(close_forward)}, rev {sum(1 for c in close_reverse if c['ok'])}/{len(close_reverse)}) "
          f"preclear_in_gt={sum(1 for p in preclear_preds if p.get('in_gt'))}/{len(preclear_preds)} "
          f"clear_ok={sum(1 for a in clear_actions_checked if a.get('ok'))}/{len(clear_actions_checked)} "
          f"focus_restore_ok={sum(1 for f in focus_restore_checked if f.get('ok'))}/{len(focus_restore_checked)} "
          f"fwd={forward_ok}/{TRIALS} rev={reverse_ok}/{TRIALS} after_kill={after_kill_ok}/{TRIALS} "
          f"sendinput_all={all_inputs_sendinput} clipboard_touched=False guard={guard_violations} "
          f"nonown={nonown_total} cleanup_ok={cleanup_ok} errors={len(errors)} "
          f"elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
