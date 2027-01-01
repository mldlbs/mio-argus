"""M849: Notepad++ restricted live chain using M811 partial checkpoint: PREFLIGHT
STABILIZATION + canonical M832 INTERLEAVED menu halves + 2x reversible ReplaceAll disk
closed loops (4 phases/trial: forward_c1/reverse_c1 between menu halves, forward_c2/
reverse_c2 after second half) + variable-length token pair M826_OLD_TOKEN(14)/M826_NEW(8)
+ predicted Close button (M809-style timing after Replace All/msgbox on still-open dialog)
verifying dialog_closed, SendInput Unicode pure keyboard input (NO clipboard use at all,
NO UIA, NO readback gate, NO OCR).

Prereg: results/paper/M848_PREREG.md
- Component fix after M847 847-partial (T1 first-step File pred[2,286] NOT in_gt initial
  screen misprediction; same [2,286] coordinate pattern as M834 T1 View; 2 background
  system/Edge non-own windows triggered guard2/cleanup false).
- Preflight stabilization: after maximize/foreground wait 1.5s -> CAP.focus_editor(h)
  (own editor center click, caret-only, no text input) -> wait 0.5s -> double stable
  screenshot gate (stable_shot twice, require pixdiff <= BASE_STABLE_PIXDIFF 0.01, up to 3
  pairs) -> record preflight_fields/screenshot -> PartA. No menu/replace click before
  preflight; no text input/no clipboard/no UIA in preflight.
- Route scope: task remains specified 6-step menu incl Tools + ReplaceAll + predicted Close
  (Find Next excluded); NO Find Next predictions/clicks; NO clearing/focus restore; Close
  predicted on still-open Replace dialog screenshot AFTER Replace All
  (prediction_timing=after_replace_all_still_open_dialog); View only in menu/main states
  non-replace_dialog.
- Canonical interleaved + 2x reversible loops + M826 variable tokens: per trial Preflight ->
  PartA menu first half File->Edit->Search -> PartB loop-c1 forward_c1+Close -> reverse_c1
  +Close -> PartC menu second half View->Settings->Tools -> PartD loop-c2 forward_c2+Close
  -> reverse_c2+Close.
- Checkpoint: M811 partial checkpoint policy_gui_ground_m811_npp_v4.pt
  (V_task=12, GuiGroundV5(12)=188,588 params, split=fresh; 759,973 bytes sha256
  319f24fe...; NOT retroactively 811-ok/807-ok; old M765 v2 canonical untouched).
- Own Notepad++ (-multiInst -nosession) + own scratch ASCII doc m849_live_doc.txt
  (M826_OLD_TOKEN alpha / M826_OLD_TOKEN beta / keep M826 tail, CRLF, 2x M826_OLD_TOKEN,
  len59, sha256 d20e88bb...; expected_forward 2x M826_NEW len47 sha 75d20ef1...;
  recreated per trial/deleted; failure restore original bytes; abort if existing user NPP;
  desktop probe 2560x1440; own kill_tree/temp cleanup/guard0/nonown0/errors[]).
- NO clipboard use at all: no clipboard API calls, no Ctrl+C/Ctrl+V, no reads/
  writes/logging (clipboard_touched=false, paste_count=0, copy_count=0,
  api_calls=0, content_never_logged=true). NO UIA Edit input/control addressing.
- Per trial (3 trials), same own NPP/doc sequential:
  Preflight: wait 1.5s -> own editor focus caret-only -> wait 0.5s -> double stable
    screenshot gate -> record preflight.
  Part A: menu File -> Edit -> Search (screenshot-only sliding raw_max mask
    [2,0,2558,1390] predict target menu; baseline double-screenshot stability -> click
    if in GT/client -> 1.2s menu_opened -> Esc -> restore loop<=3 pd_restore<0.05 -> next).
  Part B: loop-c1 forward_c1 + reverse_c1 (M826_OLD_TOKEN(14)->M826_NEW(8) then
    M826_NEW(8)->M826_OLD_TOKEN(14)): each phase Ctrl+H #32770 -> stable screenshot ->
    predict Find what:/Replace with:/Replace All 3 controls (all in_gt/in_client else safe
    close fail) -> click predicted Find field center -> Ctrl+A -> SendInput Unicode find
    token -> Replace field replace token -> click predicted Replace All -> msgbox safe ->
    screenshot still-open dialog predict Close GT [1419,729,137,23]
    (prediction_timing=after_replace_all_still_open_dialog) -> pred in GT/client then click
    -> 0.8s verify dialog_closed by predicted Close -> main foreground -> Ctrl+S -> disk exact
    verify (forward expected_forward NEW=2/OLD=0 len47 sha 75d20ef1...; reverse original
    OLD=2/NEW=0 len59 sha d20e88bb...); any phase fail stops trial, restores own scratch
    original bytes from memory, safe cleanup.
  Part C (if loop-c1 ok): menu View -> Settings -> Tools (same menu protocol).
  Part D (if loop-c1 and Part C ok): loop-c2 forward_c2 + reverse_c2 with same phase protocol
    and disk exact checks (fields typed_len forward 14/8, reverse 8/14); final disk original
    exact; own kill_tree -> after-kill disk exact original -> delete own temp.
- 0 training/0 collection; 1 live session; old results/checkpoints/M805/M807/M809/M811/
  M813/M815/M818/M820/M822/M824/M826/M828/M830/M832/M834/M836/M837_AUDIT/M839/M841/M843/
  M845/M847/v3.7/v3.8/v3.9 capstone unchanged.

Usage:
  python -u experiments/computer_use/m849_npp_preflight_interleaved_double_vartoken_replaceall_close_guarded.py --dry-run
  python -u experiments/computer_use/m849_npp_preflight_interleaved_double_vartoken_replaceall_close_guarded.py
Output: results/computer_use/m849_npp_preflight_interleaved_double_vartoken_replaceall_close_guarded.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m849_scratch/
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

OUT = ROOT / "results/computer_use/m849_npp_preflight_interleaved_double_vartoken_replaceall_close_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m849_scratch"
M848_PREREG = ROOT / "results/paper/M848_PREREG.md"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
CKPT_811 = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m811_npp_v4.pt"
CKPT_811_SHA256 = "319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616"
CKPT_811_BYTES = 759973
W0, H0 = 2560, 1440
TRIALS = 3
MENU_SEQUENCE = ["File", "Edit", "Search", "View", "Settings", "Tools"]
MENU_FIRST_HALF = ["File", "Edit", "Search"]
MENU_SECOND_HALF = ["View", "Settings", "Tools"]
INTERLEAVED_ORDER = "File->Edit->Search -> loop_c1(forward_c1+Close, reverse_c1+Close) -> View->Settings->Tools -> loop_c2(forward_c2+Close, reverse_c2+Close)"
STAGE_ORDER_EXPECTED = ["menu_first_half", "loop_c1", "menu_second_half", "loop_c2"]
MENU_GT = {
    "File": [0, 23, 33, 19],
    "Edit": [33, 23, 36, 19],
    "Search": [69, 23, 53, 19],
    "View": [122, 23, 41, 19],
    "Settings": [302, 23, 60, 19],
    "Tools": [362, 23, 46, 19],
}
CLOSE_GT = [1419, 729, 137, 23]
PHASE_SEQUENCE = [
    {"cycle": 1, "direction": "forward", "phase": "forward_c1"},
    {"cycle": 1, "direction": "reverse", "phase": "reverse_c1"},
    {"cycle": 2, "direction": "forward", "phase": "forward_c2"},
    {"cycle": 2, "direction": "reverse", "phase": "reverse_c2"},
]
PHASES_PER_TRIAL = len(PHASE_SEQUENCE)
PHASE_GROUPS = {"c1": PHASE_SEQUENCE[:2], "c2": PHASE_SEQUENCE[2:]}
TOKEN_OLD = "M826_OLD_TOKEN"
TOKEN_NEW = "M826_NEW"
ORIGINAL_TEXT = "M826_OLD_TOKEN alpha\r\nM826_OLD_TOKEN beta\r\nkeep M826 tail\r\n"
EXPECTED_FORWARD = "M826_NEW alpha\r\nM826_NEW beta\r\nkeep M826 tail\r\n"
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


def verify_ckpt_811():
    assert CKPT_811.exists(), f"checkpoint missing: {CKPT_811}"
    raw = CKPT_811.read_bytes()
    assert len(raw) == CKPT_811_BYTES, len(raw)
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == CKPT_811_SHA256, sha
    return len(raw), sha


def load_model_811():
    verify_ckpt_811()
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
    ckpt_bytes, ckpt_sha = verify_ckpt_811()
    model, vocab, vmap, ck = load_model_811()
    n_params = sum(p.numel() for p in model.parameters())
    assert M848_PREREG.exists(), "M848_PREREG missing"
    for t in MENU_SEQUENCE:
        assert t in vmap, t
    for t in CONTROL_ORDER:
        assert t in vmap, t
    assert "Close" in vmap, "Close missing"
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "m848_prereg_exists": True,
        "checkpoint": str(CKPT_811.relative_to(ROOT)).replace("\\", "/"),
        "checkpoint_bytes": ckpt_bytes, "checkpoint_sha256": ckpt_sha,
        "checkpoint_expected_sha256": CKPT_811_SHA256,
        "arch": ck.get("arch"), "params": n_params, "expected_params": 188588,
        "vocab_size": len(vocab), "split": ck.get("split"),
        "model_version": ck.get("version"),
        "trials": TRIALS, "menu_sequence": MENU_SEQUENCE,
        "menu_steps_total": TRIALS * len(MENU_SEQUENCE),
        "menu_first_half": MENU_FIRST_HALF,
        "menu_second_half": MENU_SECOND_HALF,
        "interleaved_order": INTERLEAVED_ORDER,
        "stage_order_expected": STAGE_ORDER_EXPECTED,
        "preflight": {
            "launch_wait_s": 1.5,
            "focus_editor_own_editor_center_click_caret_only": True,
            "post_focus_wait_s": 0.5,
            "double_stable_shot_required": True,
            "max_pairs": 3,
            "require_pixdiff_le": BASE_STABLE_PIXDIFF,
            "no_text_input": True,
            "no_clipboard": True,
            "no_uia": True,
            "no_menu_or_replace_click_before_preflight": True,
            "records_expected": TRIALS,
        },
        "preflight_stabilization_plan": "wait1.5s+focus_editor(h)+wait0.5s+double stable_shot gate(<=3 pairs, pixdiff<=0.01) per trial before PartA",
        "phases_per_trial": PHASES_PER_TRIAL,
        "phase_sequence": PHASE_SEQUENCE,
        "replace_phases_total": TRIALS * PHASES_PER_TRIAL,
        "tokens": {"old": TOKEN_OLD, "new": TOKEN_NEW},
        "token_lengths": {"old": len(TOKEN_OLD), "new": len(TOKEN_NEW)},
        "original_sha256": sha256_text(ORIGINAL_TEXT),
        "original_len": len(ORIGINAL_TEXT.encode("utf-8")),
        "original_old_count": ORIGINAL_TEXT.count(TOKEN_OLD),
        "expected_forward_sha256": sha256_text(EXPECTED_FORWARD),
        "expected_forward_len": len(EXPECTED_FORWARD.encode("utf-8")),
        "expected_forward_new_count": EXPECTED_FORWARD.count(TOKEN_NEW),
        "menu_gt": MENU_GT, "control_gt": CONTROL_GT, "close_gt": CLOSE_GT,
        "mask_rect": M767.NPP_MASK_RECT,
        "clipboard_touched": False, "clipboard_api_calls": 0,
        "route_change": "drop Find Next (no Find Next predictions/clicks; no clearing/focus restore)",
        "no_find_next_predictions_or_clicks": True,
        "no_clearing_or_focus_restore": True,
        "close_prediction_timing": "after_replace_all_still_open_dialog",
        "input_injection": {
            "method": STRATEGY,
            "mechanism": "ctypes user32.SendInput KEYEVENTF_UNICODE per char keydown 0x0004 + keyup 0x0006; wVk=0; wScan=ord(ch); sleep 0.05s; bypasses keyboard layout/Shift/IME; no clipboard/no UIA",
        },
        "note": "M849 dry-run only: 811 checkpoint filename/sha256/params/vocab/preflight stabilization + interleaved halves File/Edit/Search->loop-c1->View/Settings/Tools->loop-c2 with 4-phase 2x reversible ReplaceAll cycles + variable token M826_OLD_TOKEN(14)/M826_NEW(8) + original len59 sha d20e88bb.../expected_forward len47 sha 75d20ef1.../menu GT incl Tools/controls GT/Close GT/route change drop-Find-Next/no-clearing-focus-restore/Close-after-ReplaceAll timing/preflight plan/SendInput-Unicode plan validated; no desktop/clipboard/live/output",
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
        bp = SCRATCH / f"m849_t{trial_i+1}_s{step_i+1}_{target}_base.png"
        base_shot.save(bp)
        row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
        pyautogui.click(int(round(px)), int(round(py)))
        row["clicked"] = True
        steps.append(f"menu_t{trial_i+1}s{step_i+1}:click_target_menu")
        time.sleep(1.2)
        after_shot = pyautogui.screenshot().convert("RGB")
        row["pd_after"] = M773.M767.M720.pixdiff_f32(after_shot, base_shot)
        ap = SCRATCH / f"m849_t{trial_i+1}_s{step_i+1}_{target}_after.png"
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
        rp = SCRATCH / f"m849_t{trial_i+1}_s{step_i+1}_{target}_restore.png"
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
        "dialog_closed": False, "save_ok": False, "disk": None, "close": None,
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
        dp = SCRATCH / f"m849_t{trial_i+1}_{phase}_dialog.png"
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
        # Predicted Close button: screenshot still-open Replace dialog, predict Close, click, verify dialog closed
        close_info = {
            "gt": CLOSE_GT, "pred": None, "pred_xy": None, "in_gt": False, "in_client": False,
            "logit": None, "gt_rank_masked": None, "gt_margin_to_masked_top1": None,
            "infer_seconds": None, "close_clicked": False, "dialog_closed_by_close": False,
            "dialog_visible_after_close": None, "own_extra_windows_after_close": None,
            "failure_reason": None,
        }
        shot_close, close_stab = M773.W.stable_shot(max_tries=5, interval=0.6, move_xy=(2000, 1200))
        close_info["stability_tries"] = close_stab
        cp_path = SCRATCH / f"m849_t{trial_i+1}_{phase}_dialog_before_close.png"
        shot_close.save(cp_path)
        close_info["screenshot_before_close"] = str(cp_path.relative_to(ROOT)).replace("\\", "/")
        cpred = predict_label_rect(model, vmap, dev, shot_close, "Close", CLOSE_GT)
        close_info["pred"] = cpred
        close_info["pred_xy"] = cpred.get("pred_xy")
        close_info["in_gt"] = bool(cpred.get("in_gt"))
        close_info["in_client"] = bool(cpred.get("in_client"))
        close_info["logit"] = cpred.get("logit")
        close_info["gt_rank_masked"] = cpred.get("gt_rank_masked")
        close_info["gt_margin_to_masked_top1"] = cpred.get("gt_margin_to_masked_top1")
        close_info["infer_seconds"] = cpred.get("infer_seconds")
        steps.append(f"replace_{phase}:predict_close_button")
        if close_info["in_gt"] and close_info["in_client"]:
            cpx, cpy = cpred["pred_xy"]
            pyautogui.click(int(round(cpx)), int(round(cpy)))
            close_info["close_clicked"] = True
            close_info["click_xy"] = [round(cpx, 1), round(cpy, 1)]
            steps.append(f"replace_{phase}:click_predicted_close")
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
        if phase.startswith("forward"):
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
        info["ok"] = bool(disk_ok and close_ok)
        steps.append(f"replace_{phase}:disk_verify")
        if not disk_ok:
            info["failure_reasons"].append(f"{phase}_disk_verify_failed")
        if not close_ok:
            info["failure_reasons"].append(f"{phase}_close_failed")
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
    assert M848_PREREG.exists(), "M848_PREREG missing"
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
                              "note": "M849 abort: unexpected desktop size"}})
        return
    existing = M767.existing_npp_processes()
    if existing:
        write_abort("existing_notepadpp_process", "existing user Notepad++ process present; never touch user process", t_all,
                    {"existing": existing, "meta": {"desktop_probe_size": probe_size,
                                                    "state_version_before": state_v,
                                                    "budget_before": budget,
                                                    "no_training": True, "no_collection": True,
                                                    "no_live": True, "desktop_untouched": True,
                                                    "note": "M849 abort: existing user NPP process"}})
        return

    ckpt_bytes, ckpt_sha = verify_ckpt_811()
    model, vocab, vmap, ck = load_model_811()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(dev).eval()
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] {CKPT_811.name} bytes={ckpt_bytes} sha256={ckpt_sha[:12]} params={n_params} vocab={len(vocab)} dev={dev}", flush=True)

    txt_path = SCRATCH / "m849_live_doc.txt"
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
            "menu_steps": [], "phases": [], "phase_results": [],
            "phase_ok_count": 0, "forward_phases_ok": 0, "reverse_phases_ok": 0,
            "all_phases_ok": False, "after_kill_ok": False, "menu_commands": [],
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
            # Preflight stabilization: wait 1.5s -> own editor focus (caret-only) -> wait 0.5s -> double stable screenshot gate
            preflight_t0 = time.time()
            time.sleep(1.5)
            steps.append("preflight_wait_1_5s")
            pf_focus_ok = CAP.focus_editor(h)
            steps.append("preflight_focus_editor")
            time.sleep(0.5)
            pf_stab_tries = []
            pf_pd = None
            pf_double_ok = False
            pf_shot = None
            for pf_pair in range(3):
                s1, t1 = M773.W.stable_shot(max_tries=5, interval=0.6, move_xy=(2000, 1200))
                s2, t2 = M773.W.stable_shot(max_tries=5, interval=0.6, move_xy=(2000, 1200))
                pf_stab_tries.extend([t1, t2])
                pf_shot = s2
                pf_pd = float(M767.M720.pixdiff_f32(s1, s2))
                if pf_pd <= BASE_STABLE_PIXDIFF:
                    pf_double_ok = True
                    break
            pf_shot_path = SCRATCH / f"m849_t{ti+1}_preflight.png"
            try:
                pf_shot.save(pf_shot_path)
            except Exception:
                pf_shot_path = None
            row["preflight"] = {
                "wait_s": 1.5,
                "focus_editor_ok": bool(pf_focus_ok),
                "post_focus_wait_s": 0.5,
                "double_stable_shot_ok": bool(pf_double_ok),
                "stability_tries": pf_stab_tries,
                "pairs_tried": len(pf_stab_tries) // 2,
                "pixdiff_between_stable_shots": pf_pd,
                "seconds": round(time.time() - preflight_t0, 2),
                "screenshot": str(pf_shot_path.relative_to(ROOT)).replace("\\", "/") if pf_shot_path else None,
                "no_text_input": True,
                "clipboard_touched": False,
                "uia_used": False,
            }
            steps.append("preflight_double_stable_shot")
            print(f"[trial {ti+1}/{TRIALS} preflight] focus={pf_focus_ok} double_stable={pf_double_ok} "
                  f"pairs={row['preflight']['pairs_tried']} tries={pf_stab_tries} pd={pf_pd} "
                  f"sec={row['preflight']['seconds']}", flush=True)
            if not (pf_focus_ok and pf_double_ok):
                row["failure_reasons"].append("preflight_gate_failed")
                raise RuntimeError("preflight_gate_failed")
            # Interleaved canonical order: menu first half -> loop-c1 -> menu second half -> loop-c2
            phase_results = []
            row["phases"] = []
            stage_order = []

            def run_menu_half(targets, offset):
                ok_half = True
                for j, target in enumerate(targets):
                    si = offset + j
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
                        ok_half = False
                    print(f"[trial {ti+1}/{TRIALS} menu {si+1}/6 {target}] pred={step_row.get('pred_xy')} "
                          f"in_gt={step_row.get('pred_in_gt')} menu={step_row.get('menu_opened')} "
                          f"restored={step_row.get('restored')} strict={step_row.get('strict')} "
                          f"pd_r={step_row.get('pd_restore')} err={step_row.get('error')}", flush=True)
                    if (not (step_row.get("pred_in_gt") and step_row.get("pred_in_client"))) or step_row.get("error"):
                        ok_half = False
                        break
                return ok_half

            def run_phase_group(specs):
                ok_group = True
                for spec in specs:
                    pname = spec["phase"]
                    direction = spec["direction"]
                    if direction == "forward":
                        find_tok, rep_tok = TOKEN_OLD, TOKEN_NEW
                    else:
                        find_tok, rep_tok = TOKEN_NEW, TOKEN_OLD
                    ph = run_replace_phase(model, vmap, dev, proc, h, ti, pname, find_tok, rep_tok,
                                           ORIGINAL_TEXT, steps, txt_path, trial_before_wins, seen_nonown)
                    phase_results.append(ph)
                    row["phase_results"].append(ph)
                    row["phases"].append({"cycle": spec["cycle"], "direction": direction,
                                          "phase": pname, "ok": bool(ph.get("ok")),
                                          "result": ph})
                    row["failure_reasons"].extend([f"replace_{pname}:{x}" for x in ph.get("failure_reasons", [])])
                    if ph.get("nonown_new_windows"):
                        row["nonown_new_windows"].extend(ph["nonown_new_windows"])
                    if ph.get("errors"):
                        row["errors"].extend([f"replace_{pname}:{e}" for e in ph["errors"]])
                        errors.extend({"trial": ti + 1, "stage": "replace_" + pname, "error": e} for e in ph["errors"])
                    try:
                        pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m849_t{ti+1}_after_{pname}.png")
                    except Exception:
                        pass
                    print(f"[trial {ti+1}/{TRIALS} phase {pname}] ok={ph.get('ok')} "
                          f"disk_ok={ph.get('disk_ok')} close_ok={ph.get('close_ok')} "
                          f"fail={ph.get('failure_reasons')[:4]}", flush=True)
                    if not ph.get("ok"):
                        row["stopped_at_phase"] = pname
                        ok_group = False
                        break
                return ok_group

            stage_order.append("menu_first_half")
            menu_first_half_ok = run_menu_half(MENU_FIRST_HALF, 0)
            row["menu_first_half_ok"] = bool(menu_first_half_ok)
            menu_second_half_ok = False
            row["menu_second_half_ok"] = False
            if not menu_first_half_ok:
                row["phases_skipped_reason"] = "menu_first_half_not_strict"
            else:
                stage_order.append("loop_c1")
                c1_ok = run_phase_group(PHASE_GROUPS["c1"])
                if not c1_ok:
                    row["phases_skipped_reason"] = "loop_c1_not_ok"
                else:
                    stage_order.append("menu_second_half")
                    menu_second_half_ok = run_menu_half(MENU_SECOND_HALF, len(MENU_FIRST_HALF))
                    row["menu_second_half_ok"] = bool(menu_second_half_ok)
                    if not menu_second_half_ok:
                        row["phases_skipped_reason"] = "menu_second_half_not_strict"
                    else:
                        stage_order.append("loop_c2")
                        c2_ok = run_phase_group(PHASE_GROUPS["c2"])
                        if not c2_ok:
                            row["phases_skipped_reason"] = "loop_c2_not_ok"
            row["stage_order"] = stage_order
            row["menu_strict_all"] = bool(menu_first_half_ok and menu_second_half_ok and
                                          len(row["menu_steps"]) == len(MENU_SEQUENCE))
            row["phase_ok_count"] = sum(1 for ph in phase_results if ph.get("ok"))
            row["forward_phases_ok"] = sum(1 for it in row["phases"] if it["direction"] == "forward" and it["ok"])
            row["reverse_phases_ok"] = sum(1 for it in row["phases"] if it["direction"] == "reverse" and it["ok"])
            row["all_phases_ok"] = bool(len(phase_results) == PHASES_PER_TRIAL and all(ph.get("ok") for ph in phase_results))
            # Failure safety: restore own scratch original bytes from memory before kill
            orig_b = ORIGINAL_TEXT.encode("utf-8")
            cur_b = txt_path.read_bytes() if txt_path.exists() else b""
            row["disk_before_cleanup_sha256"] = sha256_bytes(cur_b)
            row["disk_before_cleanup_equals_original"] = bool(cur_b == orig_b)
            row["restored_from_memory_after_failure"] = False
            if (not (row["menu_strict_all"] and row["all_phases_ok"])) and cur_b != orig_b:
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
            row["trial_chain_success"] = bool(row["menu_strict_all"] and row["all_phases_ok"] and
                                              row["after_kill_ok"] and row["cleanup_ok_trial"])
            row["success"] = row["trial_chain_success"]
            row["steps_count"] = len(steps)
            row["step_actions"] = steps
            row["seconds"] = round(time.time() - t_tr, 2)
            print(f"[trial {ti+1}/{TRIALS}] menu_strict_all={row['menu_strict_all']} "
                  f"phases_ok={row['phase_ok_count']}/{PHASES_PER_TRIAL} fwd_phases_ok={row['forward_phases_ok']}/2 "
                  f"rev_phases_ok={row['reverse_phases_ok']}/2 after_kill={row['after_kill_ok']} "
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
    temp_left = [str(p) for p in SCRATCH.glob("m849_live_doc.txt")]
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
    # 4 phases/trial: collect controls, Close, inputs, disk/phase rows
    replace_preds = []
    close_checked = []
    inputs_checked = []
    phase_rows = []
    all_inputs_sendinput = True
    all_inputs_no_clipboard = True
    for r in trials:
        for item in (r.get("phases") or []):
            ph = item.get("result") or {}
            pname = item.get("phase")
            direction = item.get("direction")
            phase_rows.append({
                "trial": r.get("trial"), "cycle": item.get("cycle"), "direction": direction,
                "phase": pname, "ok": bool(ph.get("ok")), "disk_ok": bool(ph.get("disk_ok")),
                "close_ok": bool(ph.get("close_ok")),
                "failure_reasons": ph.get("failure_reasons") or [],
                "errors": ph.get("errors") or [],
            })
            preds = ph.get("predictions") or {}
            for lab in CONTROL_ORDER:
                p = preds.get(lab)
                if p:
                    replace_preds.append({
                        "trial": r.get("trial"), "cycle": item.get("cycle"),
                        "direction": direction, "phase": pname, "label": lab,
                        "pred_xy": p.get("pred_xy"), "in_gt": p.get("in_gt"),
                        "in_client": p.get("in_client"), "logit": p.get("logit"),
                        "gt_rank_masked": p.get("gt_rank_masked"),
                        "gt_margin_to_masked_top1": p.get("gt_margin_to_masked_top1"),
                        "infer_seconds": p.get("infer_seconds"),
                    })
            cl = ph.get("close")
            if cl:
                close_checked.append({
                    "trial": r.get("trial"), "cycle": item.get("cycle"),
                    "direction": direction, "phase": pname,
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
            if ph.get("inputs"):
                for lab in ("Find what:", "Replace with:"):
                    inp = (ph.get("inputs") or {}).get(lab) or {}
                    ok = bool(inp.get("ok") and inp.get("input_method") == STRATEGY and
                              inp.get("typed_len") == inp.get("token_len"))
                    if not inp.get("ok") or inp.get("input_method") != STRATEGY:
                        all_inputs_sendinput = False
                    if inp.get("clipboard_used") or inp.get("clipboard_paste_used"):
                        all_inputs_no_clipboard = False
                    inputs_checked.append({
                        "trial": r.get("trial"), "cycle": item.get("cycle"),
                        "direction": direction, "phase": pname, "label": lab,
                        "input_method": inp.get("input_method"),
                        "typed_len": inp.get("typed_len"),
                        "sendinput_chars_sent": inp.get("sendinput_chars_sent"),
                        "sendinput_units": inp.get("sendinput_units"),
                        "clipboard_used": inp.get("clipboard_used"),
                        "clipboard_paste_used": inp.get("clipboard_paste_used"),
                        "uia_used": inp.get("uia_used"), "ok": ok,
                    })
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
        fsub = [p for p in sub if p["direction"] == "forward"]
        rsub = [p for p in sub if p["direction"] == "reverse"]
        forward_by_label[lab] = {
            "n": len(fsub), "in_gt": sum(1 for p in fsub if p.get("in_gt")),
            "in_client": sum(1 for p in fsub if p.get("in_client")),
        }
        reverse_by_label[lab] = {
            "n": len(rsub), "in_gt": sum(1 for p in rsub if p.get("in_gt")),
            "in_client": sum(1 for p in rsub if p.get("in_client")),
        }
    close_forward = [c for c in close_checked if c["direction"] == "forward"]
    close_reverse = [c for c in close_checked if c["direction"] == "reverse"]
    close_ok_n = sum(1 for c in close_checked if c["ok"])
    forward_phase_rows = [p for p in phase_rows if p["direction"] == "forward"]
    reverse_phase_rows = [p for p in phase_rows if p["direction"] == "reverse"]
    forward_disk_exact_n = sum(1 for p in forward_phase_rows if p["disk_ok"])
    reverse_disk_exact_n = sum(1 for p in reverse_phase_rows if p["disk_ok"])
    phase_ok_n = sum(1 for p in phase_rows if p["ok"])
    combined_trials = sum(1 for r in trials if r.get("success"))
    after_kill_ok = sum(1 for r in trials if r.get("after_kill_ok"))
    menu_strict_trials = sum(1 for r in trials if r.get("menu_strict_all"))
    all_menu_preds_ok = bool(len(all_menu_steps) > 0 and all(
        s.get("pred_in_gt") and s.get("pred_in_client") for s in all_menu_steps))
    all_replace_preds_ok = bool(len(replace_preds) > 0 and all(
        p.get("in_gt") and p.get("in_client") for p in replace_preds))
    all_close_preds_ok = bool(len(close_checked) > 0 and all(
        c.get("in_gt") and c.get("in_client") for c in close_checked))
    dialog_controls_in_gt_n = sum(1 for p in replace_preds if p.get("in_gt") and p.get("in_client"))
    forward_controls_each_6_ok = bool(all(
        forward_by_label[lab]["n"] == 6 and forward_by_label[lab]["in_gt"] == 6 and
        forward_by_label[lab]["in_client"] == 6 for lab in CONTROL_ORDER))
    reverse_controls_each_6_ok = bool(all(
        reverse_by_label[lab]["n"] == 6 and reverse_by_label[lab]["in_gt"] == 6 and
        reverse_by_label[lab]["in_client"] == 6 for lab in CONTROL_ORDER))
    forward_close_all_6_ok = bool(len(close_forward) == 6 and all(c["ok"] for c in close_forward))
    reverse_close_all_6_ok = bool(len(close_reverse) == 6 and all(c["ok"] for c in close_reverse))
    order_verified_3 = bool(
        len(trials) == TRIALS and all(
            r.get("stage_order") == STAGE_ORDER_EXPECTED and
            [p.get("phase") for p in r.get("phases", [])] == ["forward_c1", "reverse_c1", "forward_c2", "reverse_c2"]
            for r in trials))
    criteria = {
        "gate_m848_prereg_exists": True,
        "trials_completed_3": bool(len(trials) == TRIALS),
        "no_training_no_collection": True,
        "preflight_records_3": bool(
            len(trials) == TRIALS and all(
                (r.get("preflight") or {}).get("focus_editor_ok") and
                (r.get("preflight") or {}).get("double_stable_shot_ok") and
                (r.get("preflight") or {}).get("pixdiff_between_stable_shots") is not None and
                (r.get("preflight") or {}).get("seconds") is not None and
                ((r.get("preflight") or {}).get("pairs_tried") or 0) >= 1
                for r in trials)),
        "variable_token_lengths_14_8": bool(len(TOKEN_OLD) == 14 and len(TOKEN_NEW) == 8),
        "original_len_59_expected_forward_len_47": bool(
            len(ORIGINAL_TEXT.encode("utf-8")) == 59 and len(EXPECTED_FORWARD.encode("utf-8")) == 47),
        "interleaved_menu_halves_File_Edit_Search_then_View_Settings_Tools": bool(
            MENU_FIRST_HALF == ["File", "Edit", "Search"] and MENU_SECOND_HALF == ["View", "Settings", "Tools"]),
        "interleaved_double_loop_order_verified_3": order_verified_3,
        "no_find_next_predictions_or_clicks": True,
        "no_clearing_or_focus_restore": True,
        "close_prediction_timing_after_replace_all_still_open_dialog": True,
        "combined_chain_trials_ge_2": bool(combined_trials >= 2),
        "phase_ok_count_eq_12": bool(phase_ok_n == TRIALS * PHASES_PER_TRIAL),
        "forward_disk_ok_eq_6": bool(forward_disk_exact_n == 6),
        "reverse_disk_ok_eq_6": bool(reverse_disk_exact_n == 6),
        "after_kill_ok_ge_2": bool(after_kill_ok >= 2),
        "menu_step_strict_eq_18": bool(menu_strict == 18 and total_menu_steps == 18),
        "menu_restored_eq_18": bool(menu_restored == 18),
        "menu_pred_in_client_eq_18": bool(menu_pic == 18),
        "menu_opened_eq_18": bool(menu_opened == 18),
        "menu_labels_each_3_in_gt": bool(all(
            menu_by_label[lab]["n"] == 3 and menu_by_label[lab]["in_gt"] == 3 and
            menu_by_label[lab]["in_client"] == 3 for lab in MENU_SEQUENCE)),
        "all_executed_predictions_in_gt": bool(all_menu_preds_ok and all_replace_preds_ok and all_close_preds_ok),
        "dialog_phase_controls_all_in_gt_eq_36": bool(
            len(replace_preds) == TRIALS * PHASES_PER_TRIAL * len(CONTROL_ORDER) and
            dialog_controls_in_gt_n == TRIALS * PHASES_PER_TRIAL * len(CONTROL_ORDER)),
        "forward_replace_controls_each_6_in_gt": forward_controls_each_6_ok,
        "reverse_replace_controls_each_6_in_gt": reverse_controls_each_6_ok,
        "forward_close_all_6_ok": forward_close_all_6_ok,
        "reverse_close_all_6_ok": reverse_close_all_6_ok,
        "close_ok_12": bool(len(close_checked) == 12 and close_ok_n == 12),
        "replace_all_predictions_eq_12": bool(ra_n == 12),
        "replace_all_in_gt_eq_12": bool(ra_in_gt == 12),
        "input_method_all_sendinput_unicode": bool(all_inputs_sendinput and len(inputs_checked) > 0),
        "inputs_checked_eq_24": bool(len(inputs_checked) == TRIALS * PHASES_PER_TRIAL * 2),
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
    verdict = "849-ok" if all(criteria.values()) else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": (
                "M849 restricted live (M848_PREREG) using M811 partial checkpoint policy_gui_ground_m811_npp_v4.pt "
                "(759,973 bytes sha256 319f24fe...; V_task=12, 188,588 params, split=fresh; no training; NOT retroactively "
                "811-ok/807-ok): PREFLIGHT STABILIZATION (wait 1.5s -> own editor focus caret-only -> wait 0.5s -> double stable "
                "screenshot gate) + INTERLEAVED canonical menu halves File->Edit->Search -> loop-c1 forward_c1/reverse_c1 -> "
                "View->Settings->Tools -> loop-c2 forward_c2/reverse_c2 (2x reversible ReplaceAll, 4 phases/trial) + M826 variable-length "
                "token pair M826_OLD_TOKEN(14)/M826_NEW(8) + predicted Close "
                "button after Replace All/msgbox on still-open dialog (GT [1419,729,137,23]; verify dialog_closed_by_close) "
                "+ Ctrl+S disk semantic verify each phase (NO clipboard use at all; NO UIA; NO readback gate; NO Find Next "
                "predictions/clicks; NO clearing/focus restore; 0 training/0 collection; 1 live session); own NPP "
                "-multiInst -nosession + own scratch ASCII doc m849_live_doc.txt (2x M826_OLD_TOKEN, CRLF, len59, sha d20e88bb...; "
                "expected_forward 2x M826_NEW len47 sha 75d20ef1...; recreated per trial/deleted; failure restore original bytes); per trial interleaved menu sequence "
                "screenshot-only sliding mask [2,0,2558,1390], baseline stability, menu opened verify, Esc, restore loop<=3 "
                "pd_restore<0.05; Part2 4 phases each predict Find what:/Replace with:/Replace All 3 controls all in_gt/client "
                "else safe close, input keyboard:sendinput_unicode via ctypes user32.SendInput KEYEVENTF_UNICODE per char "
                "keydown 0x0004 + keyup 0x0006 wVk=0 wScan=ord(ch) sleep 0.05s, click Replace All -> msgbox safe -> still-open "
                "screenshot predict Close GT [1419,729,137,23] (prediction_timing=after_replace_all_still_open_dialog; in_gt/"
                "client click else safe close) -> verify dialog_closed_by_close -> main foreground Ctrl+S -> disk exact forward "
                "expected_forward NEW=2/OLD=0 or reverse original OLD=2/NEW=0; any phase fail stops trial restore original bytes "
                "from memory; own kill_tree after-kill exact original; temp delete; cleanup/guard0/nonown0/errors[]; "
                "clipboard_touched=false paste=0 copy=0 api_calls=0)."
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
            "trials": TRIALS, "phases_per_trial": PHASES_PER_TRIAL,
            "phase_sequence": PHASE_SEQUENCE,
            "menu_sequence": MENU_SEQUENCE, "menu_steps_total": TRIALS * len(MENU_SEQUENCE),
            "menu_first_half": MENU_FIRST_HALF, "menu_second_half": MENU_SECOND_HALF,
            "interleaved_order": INTERLEAVED_ORDER, "stage_order_expected": STAGE_ORDER_EXPECTED,
            "preflight_plan": {
                "wait_s": 1.5,
                "focus_editor_own_editor_center_click_caret_only": True,
                "post_focus_wait_s": 0.5,
                "double_stable_shot_required": True,
                "max_pairs": 3,
                "require_pixdiff_le": BASE_STABLE_PIXDIFF,
                "no_text_input": True,
                "no_clipboard": True,
                "no_uia": True,
            },
            "preflight_by_trial": [
                {"trial": r.get("trial"), **(r.get("preflight") or {})} for r in trials
            ],
            "replace_phases_total": TRIALS * PHASES_PER_TRIAL,
            "tokens": {"old": TOKEN_OLD, "new": TOKEN_NEW},
            "token_lengths": {"old": len(TOKEN_OLD), "new": len(TOKEN_NEW)},
            "original_sha256": sha256_text(ORIGINAL_TEXT),
            "original_len": len(ORIGINAL_TEXT.encode("utf-8")),
            "original_old_count": ORIGINAL_TEXT.count(TOKEN_OLD),
            "expected_forward_sha256": sha256_text(EXPECTED_FORWARD),
            "expected_forward_len": len(EXPECTED_FORWARD.encode("utf-8")),
            "expected_forward_new_count": EXPECTED_FORWARD.count(TOKEN_NEW),
            "menu_gt": MENU_GT, "control_gt": CONTROL_GT, "close_gt": CLOSE_GT,
            "mask_rect": M767.NPP_MASK_RECT,
            "close_checked": close_checked,
            "phase_rows": phase_rows,
            "clipboard_touched": False,
            "clipboard_paste_count": 0,
            "clipboard_copy_count": 0,
            "clipboard_api_calls": 0,
            "clipboard_content_never_logged": True,
            "uia_input_calls": 0,
            "uia_control_addressing_calls": 0,
            "no_find_next_predictions_or_clicks": True,
            "no_clearing_or_focus_restore": True,
            "close_prediction_timing": "after_replace_all_still_open_dialog",
            "injection_mechanism": "keyboard:sendinput_unicode (ctypes user32.SendInput KEYEVENTF_UNICODE per char; no clipboard/no UIA)",
            "criteria": criteria,
            "inputs_checked": inputs_checked,
            "summary": {
                "combined_chain_trials": combined_trials,
                "interleaved_double_loop_order_verified": order_verified_3,
                "preflight_ok_n": sum(1 for r in trials if (r.get("preflight") or {}).get("focus_editor_ok")
                                      and (r.get("preflight") or {}).get("double_stable_shot_ok")),
                "menu_strict_trials": menu_strict_trials,
                "phase_ok_total": phase_ok_n,
                "forward_disk_exact_phases": forward_disk_exact_n,
                "reverse_disk_exact_phases": reverse_disk_exact_n,
                "after_kill_ok": after_kill_ok,
                "menu_total_steps": total_menu_steps, "menu_step_strict": menu_strict,
                "menu_restored": menu_restored, "menu_pred_in_client": menu_pic, "menu_pred_in_gt": menu_pig,
                "menu_opened": menu_opened, "menu_by_label": menu_by_label,
                "replace_all_in_gt": [ra_in_gt, ra_n],
                "replace_all_by_label": {k: [v["in_gt"], v["n"]] for k, v in replace_by_label.items()},
                "dialog_controls_in_gt": [dialog_controls_in_gt_n, len(replace_preds)],
                "close_ok": [close_ok_n, len(close_checked)],
                "close_forward_ok": [sum(1 for c in close_forward if c["ok"]), len(close_forward)],
                "close_reverse_ok": [sum(1 for c in close_reverse if c["ok"]), len(close_reverse)],
                "input_method_all_sendinput_unicode": all_inputs_sendinput,
                "inputs_clipboard_untouched": all_inputs_no_clipboard,
                "inputs_checked": [sum(1 for i in inputs_checked if i.get("ok")), len(inputs_checked)],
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
        "phase_rows": phase_rows,
        "errors": errors,
        "summary": {
            "combined_chain_trials": combined_trials,
            "preflight_ok_n": sum(1 for r in trials if (r.get("preflight") or {}).get("focus_editor_ok")
                                  and (r.get("preflight") or {}).get("double_stable_shot_ok")),
            "phase_ok_total": phase_ok_n,
            "forward_disk_exact_phases": forward_disk_exact_n,
            "reverse_disk_exact_phases": reverse_disk_exact_n,
            "menu_strict_trials": menu_strict_trials,
            "menu_step_strict": menu_strict, "menu_total_steps": total_menu_steps,
            "menu_restored": menu_restored, "menu_pred_in_client": menu_pic,
            "menu_opened": menu_opened,
            "replace_all_in_gt": ra_in_gt, "replace_all_n": ra_n,
            "close_ok": close_ok_n, "close_n": len(close_checked),
            "close_forward_ok": sum(1 for c in close_forward if c["ok"]),
            "close_reverse_ok": sum(1 for c in close_reverse if c["ok"]),
            "after_kill_ok": after_kill_ok,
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
    print(f"[verdict] {verdict} combined_trials={combined_trials}/{TRIALS} phases_ok={phase_ok_n}/{TRIALS*PHASES_PER_TRIAL} "
          f"menu_strict={menu_strict}/{total_menu_steps} menu_restored={menu_restored}/{total_menu_steps} "
          f"menu_pic={menu_pic}/{total_menu_steps} menu_opened={menu_opened}/{total_menu_steps} "
          f"ReplaceAll_in_gt={ra_in_gt}/{ra_n} dialog_controls_in_gt={dialog_controls_in_gt_n}/{len(replace_preds)} "
          f"fwd_disk_exact={forward_disk_exact_n}/6 rev_disk_exact={reverse_disk_exact_n}/6 "
          f"Close_ok={close_ok_n}/{len(close_checked)} "
          f"(fwd {sum(1 for c in close_forward if c['ok'])}/{len(close_forward)}, rev {sum(1 for c in close_reverse if c['ok'])}/{len(close_reverse)}) "
          f"after_kill={after_kill_ok}/{TRIALS} sendinput_all={all_inputs_sendinput} clipboard_touched=False guard={guard_violations} "
          f"nonown={nonown_total} cleanup_ok={cleanup_ok} errors={len(errors)} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
