"""M799: Notepad++ Replace All pure keyboard input (NO clipboard paste) + clipboard read-only memory readback gate + screenshot-only localization (NO UIA Edit input/control addressing).

Prereg: results/paper/M798_PREREG.md
- Same frozen M765 recipe v2 checkpoint policy_gui_ground_m765_npp_v2.pt
  (V_task=12, GuiGroundV5(12)=188,588 params, split=fresh; 0 training/fine-tune).
- Own Notepad++ (-multiInst -nosession) + own scratch ASCII file per trial
  (2x M770_OLD, CRLF); abort if existing user Notepad++ process; desktop 2560x1440.
- Screenshot-only sliding raw_max mask [2,0,2558,1390] grounds Find what: /
  Replace with: / Replace All; Replace All click uses policy predicted point.
- NO UIA Edit set_edit_text/ValuePattern/UIA control addressing calls.
  Clipboard safety: before touching clipboard snapshot ALL original formats in memory
  (never log/write/print content; metadata only); if snapshot/restore unsafe -> abort
  without modifying clipboard. Clipboard is NEVER used to paste input
  (clipboard_paste_count=0); used ONLY for Ctrl+A Ctrl+C read-only in-memory compare
  of typed field content (no content logged); restore original all formats after each
  field attempt/phase/trial and verify restored/left_own_token=false.
- Input strategy (pure keyboard, no clipboard paste): click screenshot-predicted field
  center -> 0.3s -> Ctrl+A -> keyboard type token up to 2 attempts
  (attempt1 pyautogui.write(token, interval=0.05); attempt2 explicit Shift mapping for
  uppercase and underscore with press + sleep 0.05) -> 0.3s -> Ctrl+A Ctrl+C ->
  in-memory compare == token (record readback_ok/length only; input_method=
  keyboard:write or keyboard:explicit_shift; clipboard_paste_used=false) -> restore
  clipboard and verify. If readback not ok -> DO NOT click Replace All; safe close;
  phase fails.
- Forward disk verify expected_forward (NEW=2/OLD=0 sha 9e78d289...); reverse exact
  original bytes/sha256 (OLD=2/NEW=0 len equal); own kill_tree after-kill exact original;
  own temp delete/cleanup/guard0/nonown0/errors[]; 3 trials; 1 live session.
- 0 training/0 collection; M798/M799/M793/M791/M758/M768/capstone v3.7 unchanged.

Usage:
  python -u experiments/computer_use/m799_npp_replaceall_keyboard_readback_guarded.py --dry-run
  python -u experiments/computer_use/m799_npp_replaceall_keyboard_readback_guarded.py
Output: results/computer_use/m799_npp_replaceall_keyboard_readback_guarded.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m799_scratch/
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

import psutil  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402
import win32clipboard  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m672_noncanvas_multiapp as M  # noqa: E402
import m764_npp_capture_round2 as CAP  # noqa: E402
import m767_npp_live_suite_guarded as M767  # noqa: E402
import m771_npp_replaceall_closedloop_guarded as W  # noqa: E402

OUT = ROOT / "results/computer_use/m799_npp_replaceall_keyboard_readback_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m799_scratch"
M798_PREREG = ROOT / "results/paper/M798_PREREG.md"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
W0, H0 = 2560, 1440
TRIALS = 3
TOKEN_OLD = W.TOKEN_OLD
TOKEN_NEW = W.TOKEN_NEW
ORIGINAL_TEXT = W.ORIGINAL_TEXT
EXPECTED_FORWARD = W.EXPECTED_FORWARD
CONTROL_GT = W.CONTROL_GT
CONTROL_ORDER = W.CONTROL_ORDER
EDIT_RECTS = {
    "Find what:": [1089, 605, 203, 15],
    "Replace with:": [1089, 634, 232, 15],
}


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


# ---------------- clipboard helpers (full-format snapshot/restore; never log content) ----------------
def clipboard_snapshot_all():
    info = {"ok": False, "n_formats": 0, "error": None, "formats": [], "data": {}}
    try:
        win32clipboard.OpenClipboard()
        try:
            fmts = []
            fid = 0
            while True:
                fid = win32clipboard.EnumClipboardFormats(fid)
                if not fid:
                    break
                fmts.append(int(fid))
            data = {}
            for f in fmts:
                try:
                    d = win32clipboard.GetClipboardData(f)
                except Exception as e:
                    info["error"] = "get_format_%d:%s" % (f, type(e).__name__)
                    return info
                if isinstance(d, str):
                    data[f] = ("str", d)
                elif isinstance(d, (bytes, bytearray)):
                    data[f] = ("bytes", bytes(d))
                else:
                    info["error"] = "unsupported_format_type_%d:%s" % (f, type(d).__name__)
                    return info
            info["ok"] = True
            info["n_formats"] = len(fmts)
            info["formats"] = fmts
            info["data"] = data
            return info
        finally:
            win32clipboard.CloseClipboard()
    except Exception as e:
        info["error"] = repr(e)
        return info


def clipboard_set_text(text):
    win32clipboard.OpenClipboard()
    try:
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_UNICODETEXT, text)
    finally:
        win32clipboard.CloseClipboard()


def clipboard_get_text_nolog():
    try:
        win32clipboard.OpenClipboard()
        try:
            if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
                return True, win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
            return False, None
        finally:
            win32clipboard.CloseClipboard()
    except Exception:
        return False, None


def clipboard_current_is_token(tokens=(TOKEN_OLD, TOKEN_NEW)):
    ok, cur = clipboard_get_text_nolog()
    if not ok or cur is None:
        return False, 0
    return bool(cur in tokens), len(cur)


def clipboard_restore_all(saved):
    info = {"restored": False, "left_own_token": False,
            "n_formats_saved": saved.get("n_formats", 0) if saved else 0, "error": None}
    if not saved or not saved.get("ok"):
        info["error"] = "no_valid_snapshot"
        return info
    try:
        win32clipboard.OpenClipboard()
        try:
            win32clipboard.EmptyClipboard()
            for f in saved["formats"]:
                kind, data = saved["data"][f]
                try:
                    win32clipboard.SetClipboardData(f, data)
                except Exception:
                    if f == 16 and kind == "bytes" and len(data) == 4:
                        win32clipboard.SetClipboardData(f, int.from_bytes(data, "little"))
                    else:
                        raise
        finally:
            win32clipboard.CloseClipboard()
        cur = clipboard_snapshot_all()
        if cur.get("ok") and cur.get("formats") == saved.get("formats"):
            same = all(cur["data"][f] == saved["data"][f] for f in saved["formats"])
            info["restored"] = bool(same)
        elif cur.get("ok") and set(cur.get("formats", [])) == set(saved.get("formats", [])):
            same = all(cur["data"][f] == saved["data"][f] for f in saved["formats"])
            info["restored"] = bool(same)
        else:
            info["restored"] = False
    except Exception as e:
        info["error"] = repr(e)
    is_tok, _ = clipboard_current_is_token()
    info["left_own_token"] = bool(is_tok)
    return info


def keyboard_type_explicit(text, step_s=0.05):
    """Explicit Shift mapping keyboard typing (uppercase + underscore)."""
    for ch in text:
        if ch.isupper():
            pyautogui.keyDown("shift")
            pyautogui.press(ch.lower())
            pyautogui.keyUp("shift")
        elif ch == "_":
            pyautogui.keyDown("shift")
            pyautogui.press("-")
            pyautogui.keyUp("shift")
        else:
            pyautogui.press(ch)
        time.sleep(step_s)


def input_field_keyboard(label, token, pred, field_steps, saved_clipboard):
    """Pure keyboard input (NO clipboard paste); clipboard used only for read-only readback compare."""
    info = {"label": label, "token": token, "readback_ok": False, "readback_len": None,
            "expected_len": len(token), "input_method": None, "input_methods_tried": [],
            "clipboard_used": False, "clipboard_paste_used": False,
            "clipboard_restores": [], "clipboard_restore": None,
            "failure_reason": None, "errors": []}
    px, py = (None, None)
    if pred:
        pp = pred.get("pred_xy") or [None, None]
        px, py = pp[0], pp[1]
    if px is None or py is None or not (pred.get("in_gt") and pred.get("in_client")):
        info["failure_reason"] = "field_pred_not_in_gt"
        return info
    info["attempts"] = 0
    try:
        for attempt in range(2):
            info["attempts"] = attempt + 1
            pyautogui.click(int(round(px)), int(round(py)))
            time.sleep(0.3)
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.12)
            if attempt == 0:
                info["input_method"] = "keyboard:write"
                pyautogui.write(token, interval=0.05)
            else:
                info["input_method"] = "keyboard:explicit_shift"
                keyboard_type_explicit(token, step_s=0.05)
            info["input_methods_tried"].append(info["input_method"])
            field_steps.append("input_%s:%s_try%d" % (label, info["input_method"], attempt + 1))
            time.sleep(0.3)
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.12)
            pyautogui.hotkey("ctrl", "c")
            info["clipboard_used"] = True
            time.sleep(0.35)
            ok_get, cur = clipboard_get_text_nolog()
            info["readback_len"] = len(cur) if isinstance(cur, str) else None
            info["readback_ok"] = bool(ok_get and isinstance(cur, str) and cur == token)
            field_steps.append("input_%s:memory_readback_try%d_%s" % (label, attempt + 1, info["readback_ok"]))
            cur = None
            # Readback-only clipboard use: restore original all formats immediately after each attempt.
            try:
                rest = clipboard_restore_all(saved_clipboard)
                info["clipboard_restores"].append(rest)
                field_steps.append("input_%s:clipboard_restore_try%d_%s" % (
                    label, attempt + 1, rest.get("restored")))
            except Exception as e:
                info["errors"].append("restore_exception:" + repr(e))
            info["clipboard_restore"] = info["clipboard_restores"][-1] if info["clipboard_restores"] else None
            if info["readback_ok"]:
                break
            time.sleep(0.2)
    except Exception as e:
        info["errors"].append("input_exception:" + repr(e))
    if not info["readback_ok"]:
        info["failure_reason"] = info["failure_reason"] or "keyboard_readback_failed"
    return info


def run_phase_v2(model, vmap, dev, proc, h, trial_i, phase, find_txt, rep_txt, original_text, steps, saved_clipboard):
    info = {
        "phase": phase, "ok": False, "find_txt": find_txt, "rep_txt": rep_txt,
        "predictions": {}, "controls_ok": {}, "clicks": {}, "inputs": {},
        "replace_all_clicked": False, "message_box": None, "dialog": None,
        "dialog_closed": False, "save_ok": False, "disk": None,
        "errors": [], "failure_reasons": [],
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
        dlg_h = W.find_replace_dialog(pid, h, timeout=5.0)
        if dlg_h is None:
            info["failure_reasons"].append("replace_dialog_not_found")
            return info
        dh, dt, dc = dlg_h
        info["dialog"] = {"hwnd": dh, "title": dt, "class": dc}
        steps.append(f"{phase}:dialog_found")
        time.sleep(0.8)
        shot, stab_tries = W.stable_shot(max_tries=5, interval=0.6, move_xy=(2000, 1200))
        info["dialog_stability_tries"] = stab_tries
        dp = SCRATCH / f"m799_t{trial_i+1}_{phase}_dialog.png"
        shot.save(dp)
        info["screenshot_dialog"] = str(dp.relative_to(ROOT)).replace("\\", "/")
        preds = W.predict_controls(model, vmap, dev, shot)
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
            cl = W.close_own_dialog(dh, h)
            info["dialog_closed"] = cl["closed"]
            steps.append(f"{phase}:no_blind_click_safe_close")
            return info
        # pure keyboard inputs (no clipboard paste) + clipboard read-only memory readback (no UIA)
        for label, token in (("Find what:", find_txt), ("Replace with:", rep_txt)):
            inp = input_field_keyboard(label, token, preds[label], steps, saved_clipboard)
            info["inputs"][label] = inp
            if not inp.get("readback_ok") or inp.get("readback_len") != len(token):
                info["failure_reasons"].append("input_readback_failed:" + label)
                info["failure_reasons"].append(inp.get("failure_reason") or "readback_mismatch")
        both_ok = all(
            info["inputs"].get(lab, {}).get("readback_ok") and
            info["inputs"].get(lab, {}).get("readback_len") == len(tok)
            for lab, tok in (("Find what:", find_txt), ("Replace with:", rep_txt))
        )
        if not both_ok:
            # Strategy C: no blind click Replace All
            cl = W.close_own_dialog(dh, h)
            info["dialog_closed"] = cl["closed"]
            steps.append(f"{phase}:input_readback_fail_no_replaceall_click_safe_close")
            return info
        steps.append(f"{phase}:inputs_readback_ok")
        # click Replace All via policy predicted point
        pxa, pya = preds["Replace All"]["pred_xy"]
        pyautogui.click(int(round(pxa)), int(round(pya)))
        info["replace_all_clicked"] = True
        info["clicks"]["replace_all"] = [round(pxa, 1), round(pya, 1)]
        steps.append(f"{phase}:click_replace_all")
        time.sleep(1.0)
        before_wins = CAP.visible_windows()
        msg = W.handle_own_message_box(pid, h, dh, before_wins)
        info["message_box"] = msg
        steps.append(f"{phase}:handle_message_box")
        cl = W.close_own_dialog(dh, h)
        info["dialog_closed"] = cl["closed"]
        steps.append(f"{phase}:close_dialog")
        if win32gui.GetForegroundWindow() != h:
            CAP.ensure_fg_retry(h, tries=2, sleep_s=0.4)
        if dh and win32gui.IsWindowVisible(dh):
            info["errors"].append("dialog_still_visible_before_save")
            return info
        pyautogui.hotkey("ctrl", "s")
        steps.append(f"{phase}:ctrl_s")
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
        p = SCRATCH / "m799_live_doc.txt"
        raw_b = p.read_bytes()
        txt = raw_b.decode("utf-8", errors="replace")
        disk = {
            "path": str(p.relative_to(ROOT)).replace("\\", "/"),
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
    assert M798_PREREG.exists(), "M798_PREREG missing"
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "m798_prereg_exists": True,
        "checkpoint": str(M767.CKPT.relative_to(ROOT)).replace("\\", "/"),
        "checkpoint_bytes": M767.CKPT.stat().st_size,
        "arch": ck.get("arch"), "params": n_params, "expected_params": 188588,
        "vocab_size": len(vocab), "vocab": vocab, "split": ck.get("split"),
        "trials": TRIALS, "tokens": {"old": TOKEN_OLD, "new": TOKEN_NEW},
        "original_text": ORIGINAL_TEXT, "expected_forward": EXPECTED_FORWARD,
        "original_sha256": sha256_text(ORIGINAL_TEXT),
        "control_gt": CONTROL_GT, "edit_rects": EDIT_RECTS,
        "mask_rect": M767.NPP_MASK_RECT,
        "input_strategies": [
            "clipboard full-format snapshot/restore all formats in memory; never log content; clipboard_paste_count=0",
            "click screenshot-predicted field center -> 0.3s -> Ctrl+A -> pure keyboard type token up to 2 attempts (attempt1 pyautogui.write interval=0.05; attempt2 explicit shift map uppercase/underscore press + sleep 0.05) -> 0.3s -> Ctrl+A Ctrl+C -> in-memory compare==token (readback_ok/length only; input_method keyboard:write or keyboard:explicit_shift; clipboard_paste_used=false) -> immediately restore original clipboard all formats and verify",
            "NO UIA Edit set_edit_text/ValuePattern/UIA control addressing calls; NO clipboard paste input; if readback fails -> no Replace All click safe close fail",
        ],
        "note": "M799 dry-run only: checkpoint/vocab/params/controls/GT/keyboard-input+clipboard-readonly-readback plan validated; no desktop/clipboard/live/output",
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
    assert M798_PREREG.exists(), "M798_PREREG missing"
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
                              "note": "M799 abort: unexpected desktop size"}})
        return
    existing = M767.existing_npp_processes()
    if existing:
        write_abort("existing_notepadpp_process", "existing user Notepad++ process present; never touch user process", t_all,
                    {"existing": existing, "meta": {"desktop_probe_size": probe_size,
                                                    "state_version_before": state_v,
                                                    "budget_before": budget,
                                                    "no_training": True, "no_collection": True,
                                                    "no_live": True, "desktop_untouched": True,
                                                    "note": "M799 abort: existing user NPP process"}})
        return

    # Clipboard capability probe BEFORE launching any app or modifying clipboard:
    probe_snap = clipboard_snapshot_all()
    if not probe_snap.get("ok"):
        write_abort("clipboard_snapshot_unsupported", "clipboard full-format snapshot failed; abort without modifying clipboard", t_all,
                    {"clipboard_probe": {"ok": False, "error": probe_snap.get("error")},
                     "meta": {"desktop_probe_size": probe_size, "state_version_before": state_v,
                              "budget_before": budget, "no_training": True, "no_collection": True,
                              "no_live": True, "desktop_untouched": True,
                              "note": "M799 abort: clipboard snapshot unsupported; clipboard untouched"}})
        return
    probe_rest = clipboard_restore_all(probe_snap)
    if not probe_rest.get("restored") or probe_rest.get("left_own_token"):
        # emergency restore attempt; do not proceed
        clipboard_restore_all(probe_snap)
        write_abort("clipboard_restore_unsupported", "clipboard full-format restore verification failed; abort", t_all,
                    {"clipboard_probe": {"ok": True, "n_formats": probe_snap.get("n_formats"),
                                         "restored": probe_rest.get("restored"),
                                         "left_own_token": probe_rest.get("left_own_token"),
                                         "error": probe_rest.get("error")},
                     "meta": {"desktop_probe_size": probe_size, "state_version_before": state_v,
                              "budget_before": budget, "no_training": True, "no_collection": True,
                              "no_live": True, "desktop_untouched": True,
                              "note": "M799 abort: clipboard restore unsupported"}})
        return
    clipboard_probe_meta = {"ok": True, "n_formats": probe_snap.get("n_formats"),
                            "restored": probe_rest.get("restored"),
                            "left_own_token": probe_rest.get("left_own_token")}
    print(f"[clipboard_probe] formats={probe_snap.get('n_formats')} restored={probe_rest.get('restored')} "
          f"left_own={probe_rest.get('left_own_token')}", flush=True)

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
    clipboard_used_any = False
    clipboard_left_own_any = False
    clipboard_all_restored = True
    for ti in range(TRIALS):
        t_tr = time.time()
        path = SCRATCH / "m799_live_doc.txt"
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
            saved_clip = clipboard_snapshot_all()
            row["clipboard_snapshot"] = {"n_formats": saved_clip.get("n_formats"),
                                         "ok": saved_clip.get("ok"), "error": saved_clip.get("error")}
            if not saved_clip.get("ok"):
                row["error"] = "clipboard_snapshot_failed"
                errors.append({"trial": ti + 1, "error": row["error"], "detail": saved_clip.get("error")})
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
            base_shot, base_tries = W.stable_shot(max_tries=5, interval=0.6, move_xy=(1280, 720))
            row["base_stability_tries"] = base_tries
            bp = SCRATCH / f"m799_t{ti+1}_base.png"
            base_shot.save(bp)
            row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
            steps.append("base_stable")
            fwd = run_phase_v2(model, vmap, dev, proc, h, ti, "forward", TOKEN_OLD, TOKEN_NEW, ORIGINAL_TEXT, steps, saved_clip)
            row["forward"] = fwd
            row["forward_ok"] = bool(fwd.get("ok"))
            try:
                pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m799_t{ti+1}_after_forward.png")
            except Exception:
                pass
            rev = run_phase_v2(model, vmap, dev, proc, h, ti, "reverse", TOKEN_NEW, TOKEN_OLD, ORIGINAL_TEXT, steps, saved_clip)
            row["reverse"] = rev
            row["reverse_ok"] = bool(rev.get("ok"))
            try:
                pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m799_t{ti+1}_after_reverse.png")
            except Exception:
                pass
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
                for lab, inp in ph.get("inputs", {}).items():
                    if inp.get("clipboard_used"):
                        clipboard_used_any = True
                        for cr in (inp.get("clipboard_restores") or [inp.get("clipboard_restore") or {}]):
                            if not cr.get("restored"):
                                clipboard_all_restored = False
                            if cr.get("left_own_token"):
                                clipboard_left_own_any = True
            fwd_inputs_ok = all(
                (fwd.get("inputs", {}).get(lab) or {}).get("readback_ok") and
                (fwd.get("inputs", {}).get(lab) or {}).get("readback_len") == len(tok)
                for lab, tok in (("Find what:", TOKEN_OLD), ("Replace with:", TOKEN_NEW))
            )
            rev_inputs_ok = all(
                (rev.get("inputs", {}).get(lab) or {}).get("readback_ok") and
                (rev.get("inputs", {}).get(lab) or {}).get("readback_len") == len(tok)
                for lab, tok in (("Find what:", TOKEN_NEW), ("Replace with:", TOKEN_OLD))
            )
            row["inputs_all_readback_ok"] = bool(fwd_inputs_ok and rev_inputs_ok)
            final_rest = clipboard_restore_all(saved_clip)
            row["clipboard_final_restore"] = final_rest
            row["clipboard_restored_ok"] = bool(final_rest.get("restored") and not final_rest.get("left_own_token"))
            row["clipboard_left_own_token"] = bool(final_rest.get("left_own_token"))
            if not final_rest.get("restored"):
                clipboard_all_restored = False
            if final_rest.get("left_own_token"):
                clipboard_left_own_any = True
            row["failure_reasons"] = (fwd.get("failure_reasons", []) + rev.get("failure_reasons", []))
            row["errors"] = (fwd.get("errors", []) + rev.get("errors", []))
            if row["errors"]:
                errors.extend({"trial": ti + 1, "error": e} for e in row["errors"])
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
            row["trial_full_success"] = bool(row["success"] and row["after_kill_ok"] and
                                             row["inputs_all_readback_ok"] and row["clipboard_restored_ok"])
            steps.append("after_kill_disk_verify")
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
            try:
                path.unlink(missing_ok=True)
                row["temp_txt_removed"] = not path.exists()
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
            row["steps_count"] = len(steps)
            row["seconds"] = round(time.time() - t_tr, 2)
            print(f"[trial {ti+1}/{TRIALS}] fwd={row['forward_ok']} rev={row['reverse_ok']} "
                  f"after_kill={row['after_kill_ok']} success={row['success']} steps={row['steps_count']} "
                  f"sec={row['seconds']} fwd_fail={fwd.get('failure_reasons')} "
                  f"rev_fail={rev.get('failure_reasons')} fwd_inputs="
                  f"{ {k: (v.get('input_method'), v.get('readback_ok')) for k,v in fwd.get('inputs',{}).items()} } "
                  f"rev_inputs="
                  f"{ {k: (v.get('input_method'), v.get('readback_ok')) for k,v in rev.get('inputs',{}).items()} }",
                  flush=True)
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
    temp_left = [str(p) for p in SCRATCH.glob("m799_live_doc.txt")]
    global_cleanup_ok = bool(len(alive) == 0 and len(npp_left) == 0 and len(temp_left) == 0 and len(global_nonown_new) == 0)
    trial_cleanup_ok = all(r.get("cleanup_ok_trial", False) for r in trials)
    cleanup_ok = bool(global_cleanup_ok and trial_cleanup_ok)
    clip_ok = bool((not clipboard_left_own_any) and ((not clipboard_used_any) or clipboard_all_restored))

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
    # input readback gate check across phases attempting Replace All
    readback_checked = []
    all_readback_ok = True
    all_input_methods_keyboard = True
    all_clipboard_paste_zero = True
    for r in trials:
        for pname in ("forward", "reverse"):
            ph = r.get(pname) or {}
            if ph.get("inputs"):
                for lab, tok in (("Find what:", ph.get("find_txt")), ("Replace with:", ph.get("rep_txt"))):
                    inp = (ph.get("inputs") or {}).get(lab) or {}
                    ok = bool(inp.get("readback_ok") and inp.get("readback_len") == len(tok))
                    if inp.get("input_method") not in ("keyboard:write", "keyboard:explicit_shift"):
                        all_input_methods_keyboard = False
                    if inp.get("clipboard_paste_used") is not False:
                        all_clipboard_paste_zero = False
                    readback_checked.append({"trial": r.get("trial"), "phase": pname, "label": lab,
                                             "input_method": inp.get("input_method"),
                                             "attempts": inp.get("attempts"),
                                             "input_methods_tried": inp.get("input_methods_tried"),
                                             "clipboard_paste_used": inp.get("clipboard_paste_used"),
                                             "readback_ok": ok,
                                             "readback_len": inp.get("readback_len"),
                                             "expected_len": len(tok)})
                    if not ok:
                        all_readback_ok = False
    trials_full_success = sum(1 for r in trials if r.get("trial_full_success"))
    criteria = {
        "gate_m798_prereg_exists": True,
        "trials_completed_3": bool(len(trials) == TRIALS),
        "no_training_no_collection": True,
        "trials_full_success_ge_2": bool(trials_full_success >= 2),
        "forward_disk_ok_ge_2": bool(forward_ok >= 2),
        "reverse_disk_ok_ge_2": bool(reverse_ok >= 2),
        "after_kill_ok_ge_2": bool(after_kill_ok >= 2),
        "replace_all_predictions_eq_6": bool(replace_all_n == 6),
        "replace_all_in_gt_eq_6": bool(replace_all_in_gt == 6),
        "find_what_in_gt_eq_6": bool(pred_by_label["Find what:"]["n"] == 6 and pred_by_label["Find what:"]["in_gt"] == 6),
        "replace_with_in_gt_eq_6": bool(pred_by_label["Replace with:"]["n"] == 6 and pred_by_label["Replace with:"]["in_gt"] == 6),
        "input_readback_fields_12_all_ok": bool(len(readback_checked) == 12 and all_readback_ok),
        "input_method_all_keyboard": bool(all_input_methods_keyboard),
        "clipboard_paste_count_zero": bool(all_clipboard_paste_zero),
        "no_uia_input_calls": True,
        "uia_input_calls_zero": True,
        "clipboard_ok": bool(clip_ok),
        "clipboard_restored_all": bool(clipboard_all_restored and not clipboard_left_own_any),
        "clipboard_content_never_logged": True,
        "cleanup_ok": cleanup_ok,
        "guard_violations_zero": bool(guard_violations == 0),
        "nonown_new_windows_zero": bool(nonown_total == 0),
        "errors_empty": bool(len(errors) == 0),
    }
    verdict = "799-ok" if all(criteria.values()) else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": (
                "M799 Notepad++ Replace All pure keyboard input (NO clipboard paste) + clipboard read-only memory "
                "readback gate + screenshot-only localization (0 training/0 collection; 1 live session; NO UIA Edit "
                "set_edit_text/ValuePattern/UIA control addressing calls): frozen M765 recipe v2 checkpoint "
                "policy_gui_ground_m765_npp_v2.pt (V_task=12, 188,588 params, split=fresh; no training); own NPP "
                "-multiInst -nosession + own scratch ASCII m799_live_doc.txt (2x M770_OLD, CRLF, len47, sha "
                "7f39230c...; recreated per trial/deleted); clipboard full-format snapshot/restore in memory (never "
                "log/write content; metadata only; probe before use; restore verified after each field attempt/phase/"
                "trial; left_own_token=false; clipboard_paste_count=0); screenshot-only sliding raw_max mask "
                "[2,0,2558,1390] grounds Find what:/Replace with:/Replace All; input via click predicted field center "
                "-> 0.3s -> Ctrl+A -> pure keyboard type token up to 2 attempts (attempt1 pyautogui.write interval "
                "0.05; attempt2 explicit shift map uppercase/underscore press + sleep 0.05) -> 0.3s -> Ctrl+A Ctrl+C "
                "-> in-memory compare == token (record readback_ok/length only; input_method=keyboard:write or "
                "keyboard:explicit_shift; clipboard_paste_used=false) -> restore original clipboard immediately and "
                "verify; if readback not ok no Replace All click safe close; Replace All click policy predicted "
                "point; msgbox safe Enter/WM_CLOSE; disk verify forward exact expected_forward NEW=2/OLD=0; reverse "
                "exact original bytes/sha256; own kill_tree after-kill exact original; temp delete/cleanup/guard0/"
                "nonown0/errors[]; uia_input_calls=0; clipboard_paste_count=0."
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
            "control_gt": CONTROL_GT, "edit_rects": EDIT_RECTS,
            "mask_rect": M767.NPP_MASK_RECT,
            "clipboard_probe": clipboard_probe_meta,
            "uia_input_calls": 0, "uia_control_addressing_calls": 0,
            "clipboard_paste_count": 0,
            "criteria": criteria,
            "clipboard": {
                "used_any": clipboard_used_any,
                "all_restored": clipboard_all_restored,
                "left_own_token_any": clipboard_left_own_any,
                "content_never_logged": True,
                "formats_snapshot_meta_only": True,
                "paste_count": 0,
                "readback_only_use": True,
            },
            "readback_checked": readback_checked,
            "summary": {
                "closed_loop_success": closed_loop, "trials_full_success": trials_full_success,
                "forward_disk_ok": forward_ok,
                "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
                "replace_all_in_gt": [replace_all_in_gt, replace_all_n],
                "find_what_in_gt": [pred_by_label["Find what:"]["in_gt"], pred_by_label["Find what:"]["n"]],
                "replace_with_in_gt": [pred_by_label["Replace with:"]["in_gt"], pred_by_label["Replace with:"]["n"]],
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
            "closed_loop_success": closed_loop, "trials_full_success": trials_full_success,
            "forward_disk_ok": forward_ok,
            "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
            "replace_all_in_gt": replace_all_in_gt, "replace_all_n": replace_all_n,
            "input_readback_all_ok": all_readback_ok,
            "input_method_all_keyboard": all_input_methods_keyboard,
            "clipboard_paste_count": 0,
            "uia_input_calls": 0,
            "clipboard_used_any": clipboard_used_any, "clipboard_all_restored": clipboard_all_restored,
            "clipboard_left_own_token_any": clipboard_left_own_any,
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
          f"readback_all_ok={all_readback_ok} input_methods_keyboard={all_input_methods_keyboard} "
          f"clipboard_paste_count=0 clipboard_ok={clip_ok} clipboard_used={clipboard_used_any} "
          f"guard={guard_violations} nonown={nonown_total} cleanup_ok={cleanup_ok} errors={len(errors)} "
          f"elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
