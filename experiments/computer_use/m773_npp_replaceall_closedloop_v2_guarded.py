"""M773: Notepad++ Replace All reversible multi-step disk-semantic-feedback closed loop v2.

Prereg: results/paper/M772_PREREG.md
- Same frozen M765 recipe v2 checkpoint policy_gui_ground_m765_npp_v2.pt
  (V_task=12, GuiGroundV5(12)=188,588 params, split=fresh; 0 training/fine-tune).
- Own Notepad++ (-multiInst -nosession) + own scratch ASCII file per trial
  (2x M770_OLD, CRLF); abort if existing user Notepad++ process; desktop 2560x1440.
- Screenshot-only sliding raw_max mask [2,0,2558,1390] grounds Find what: /
  Replace with: / Replace All; Replace All click uses policy predicted point.
- NEW INPUT STRATEGY (mandatory readback gate before Replace All click):
  A) pywinauto UIA Edit set value (set_edit_text / ValuePattern.SetValue) +
     readback == token (preferred; no clipboard side effect).
  B) fallback clipboard save/restore paste ONLY if clipboard is text or empty:
     read kind/len in memory (never log/print clipboard content), set own token,
     click field predicted point in_gt, Ctrl+A, Ctrl+V, immediately restore
     original clipboard (clear if empty), record restored/left_own_token, then
     UIA readback must == token; if original clipboard non-text -> disable B.
  C) if A/B cannot readback-confirm token -> DO NOT click Replace All; record
     input_readback_failed; Esc/own WM_CLOSE close; phase fails.
- Forward disk verify expected_forward (NEW=2/OLD=0); reverse exact original
  bytes/sha256 (OLD=2/NEW=0/len equal); own kill_tree after-kill exact original;
  own temp delete/cleanup/guard0/nonown0/errors[]; 3 trials; 1 live session.
- 0 training/0 collection; M771 partial/M758/M768/capstone v3.1 unchanged.

Usage:
  python -u experiments/computer_use/m773_npp_replaceall_closedloop_v2_guarded.py --dry-run
  python -u experiments/computer_use/m773_npp_replaceall_closedloop_v2_guarded.py
Output: results/computer_use/m773_npp_replaceall_closedloop_v2_guarded.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m773_scratch/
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

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m764_npp_capture_round2 as CAP  # noqa: E402
import m767_npp_live_suite_guarded as M767  # noqa: E402
import m771_npp_replaceall_closedloop_guarded as W  # noqa: E402

OUT = ROOT / "results/computer_use/m773_npp_replaceall_closedloop_v2_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m773_scratch"
M772_PREREG = ROOT / "results/paper/M772_PREREG.md"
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


# ---------------- UIA edit helpers (input/readback only) ----------------
def find_edit_control(dlg, label):
    """Locate Edit control inside dialog for label by ComboBox rect overlap / name."""
    combo = CONTROL_GT[label]
    cx = combo[0] + combo[2] / 2.0
    cy = combo[1] + combo[3] / 2.0
    elems = []
    try:
        elems = list(dlg.descendants(control_type="Edit"))
    except Exception:
        elems = []
    if not elems:
        try:
            elems = [e for e in dlg.descendants() if (e.element_info.control_type or "") == "Edit"]
        except Exception:
            elems = []
    best = None
    for e in elems:
        try:
            r = e.rectangle()
            rect = [int(r.left), int(r.top), int(r.width()), int(r.height())]
            if rect[2] < 4 or rect[3] < 4:
                continue
            name = ""
            try:
                name = e.window_text() or ""
            except Exception:
                pass
            inside = (rect[0] >= combo[0] - 3 and rect[1] >= combo[1] - 3 and
                      rect[0] + rect[2] <= combo[0] + combo[2] + 3 and
                      rect[1] + rect[3] <= combo[1] + combo[3] + 3)
            dist = abs((rect[0] + rect[2] / 2.0) - cx) + abs((rect[1] + rect[3] / 2.0) - cy)
            name_match = bool(name and (label.strip(":") in name or name.strip(":") in label))
            score = (0 if inside else 1, 0 if name_match else 1, dist)
            if best is None or score < best[0]:
                best = (score, e, rect, name)
        except Exception:
            continue
    if best is None:
        return None, None, None
    return best[1], best[2], best[3]


def uia_get_value(ed):
    """Read back Edit value; never returns name label if ValuePattern available."""
    for fn in ("get_value",):
        try:
            v = getattr(ed, fn)()
            if v is not None:
                return str(v)
        except Exception:
            pass
    try:
        v = ed.iface_value.CurrentValue
        if v is not None:
            return str(v)
    except Exception:
        pass
    try:
        v = ed.window_text()
        if v is not None:
            return str(v)
    except Exception:
        pass
    return None


def uia_set_value(ed, token):
    methods = []
    if hasattr(ed, "set_edit_text"):
        methods.append(("set_edit_text", lambda: ed.set_edit_text(token)))
    if hasattr(ed, "set_text"):
        methods.append(("set_text", lambda: ed.set_text(token)))
    try:
        if ed.iface_value is not None:
            methods.append(("iface_value.SetValue", lambda: ed.iface_value.SetValue(token)))
    except Exception:
        pass
    for name, fn in methods:
        try:
            fn()
            time.sleep(0.25)
            rb = uia_get_value(ed)
            if rb == token:
                return name, rb
        except Exception:
            continue
    rb = uia_get_value(ed)
    return None, rb


# ---------------- clipboard helpers (never log content) ----------------
def clipboard_save():
    info = {"kind": "unknown", "text": None, "len": 0, "formats": 0, "error": None}
    try:
        win32clipboard.OpenClipboard()
        try:
            n = int(win32clipboard.CountClipboardFormats())
            info["formats"] = n
            if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
                data = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
                info["kind"] = "text"
                info["text"] = data
                info["len"] = len(data)
            elif n == 0:
                info["kind"] = "empty"
            else:
                info["kind"] = "nontext"
        finally:
            win32clipboard.CloseClipboard()
    except Exception as e:
        info["kind"] = "error"
        info["error"] = repr(e)
    return info


def clipboard_set_text(text):
    win32clipboard.OpenClipboard()
    try:
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_UNICODETEXT, text)
    finally:
        win32clipboard.CloseClipboard()


def clipboard_clear():
    win32clipboard.OpenClipboard()
    try:
        win32clipboard.EmptyClipboard()
    finally:
        win32clipboard.CloseClipboard()


def clipboard_current_is_token(tokens=(TOKEN_OLD, TOKEN_NEW)):
    try:
        win32clipboard.OpenClipboard()
        try:
            if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
                cur = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
                return bool(cur in tokens), len(cur)
            return False, 0
        finally:
            win32clipboard.CloseClipboard()
    except Exception:
        return False, 0


def clipboard_restore(saved):
    """Restore original clipboard from memory; never log content."""
    info = {"restored": False, "left_own_token": False, "kind": saved.get("kind"), "len": saved.get("len", 0)}
    try:
        if saved.get("kind") == "text":
            clipboard_set_text(saved["text"])
            win32clipboard.OpenClipboard()
            try:
                cur = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
                info["restored"] = bool(cur == saved["text"])
            finally:
                win32clipboard.CloseClipboard()
        elif saved.get("kind") == "empty":
            clipboard_clear()
            win32clipboard.OpenClipboard()
            try:
                n = int(win32clipboard.CountClipboardFormats())
                info["restored"] = bool(n == 0)
            finally:
                win32clipboard.CloseClipboard()
        else:
            info["restored"] = False
    except Exception as e:
        info["error"] = repr(e)
    is_tok, _ = clipboard_current_is_token()
    info["left_own_token"] = bool(is_tok)
    return info


def input_field_v2(dlg, label, token, pred, field_steps):
    """Set one dialog field via A UIA set+readback or B clipboard save/restore paste+readback.
    Returns info dict. Never performs Replace All click or unverified keyboard typing."""
    info = {
        "label": label, "token": token, "readback_ok": False, "readback_value": None,
        "input_method": None, "uia_edit_found": False, "uia_edit_rect": None,
        "uia_edit_name": None, "clipboard_used": False, "clipboard_saved": None,
        "clipboard_restore": None, "failure_reason": None, "errors": [],
    }
    ed, rect, name = find_edit_control(dlg, label)
    info["uia_edit_rect"] = rect
    info["uia_edit_name"] = name
    info["uia_edit_found"] = bool(ed is not None)
    if ed is None:
        info["failure_reason"] = "uia_edit_not_found"
        return info
    # Strategy A: UIA set + readback
    try:
        used, rb = uia_set_value(ed, token)
        if used and rb == token:
            info["input_method"] = "uia:" + used
            info["readback_value"] = rb
            info["readback_ok"] = True
            field_steps.append(f"input_{label}:uia_{used}_readback_ok")
            return info
        info["readback_value"] = rb
    except Exception as e:
        info["errors"].append("uia_set_exception:" + repr(e))
    # Strategy B: clipboard save/restore paste + UIA readback
    saved = clipboard_save()
    info["clipboard_saved"] = {"kind": saved.get("kind"), "len": saved.get("len", 0),
                               "formats": saved.get("formats", 0)}
    if saved.get("kind") not in ("text", "empty"):
        info["failure_reason"] = "clipboard_nontext_skip_and_uia_readback_failed"
        return info
    info["clipboard_used"] = True
    restored_once = False
    try:
        clipboard_set_text(token)
        px, py = pred.get("pred_xy", [None, None])
        if px is None or py is None or not (pred.get("in_gt") and pred.get("in_client")):
            info["failure_reason"] = "field_pred_not_in_gt"
            return info
        pyautogui.click(int(round(px)), int(round(py)))
        time.sleep(0.25)
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.1)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.4)
        field_steps.append(f"input_{label}:clipboard_paste")
    finally:
        rest = clipboard_restore(saved)
        restored_once = True
        info["clipboard_restore"] = rest
    time.sleep(0.25)
    rb2 = uia_get_value(ed)
    info["readback_value"] = rb2
    if rb2 == token:
        info["input_method"] = "clipboard_paste+restore+uia_readback"
        info["readback_ok"] = True
        field_steps.append(f"input_{label}:clipboard_restore_{rest.get('restored')}_readback_ok")
        return info
    info["failure_reason"] = "clipboard_paste_uia_readback_failed"
    return info


def run_phase_v2(model, vmap, dev, proc, h, trial_i, phase, find_txt, rep_txt, original_text, steps):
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
        dp = SCRATCH / f"m773_t{trial_i+1}_{phase}_dialog.png"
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
        # UIA wrap dialog for input/readback
        try:
            dlg = M.wrap(dh)
        except Exception as e:
            info["failure_reasons"].append("uia_wrap_failed:" + repr(e))
            cl = W.close_own_dialog(dh, h)
            info["dialog_closed"] = cl["closed"]
            return info
        # inputs via A/B with readback gate (order: Find what then Replace with)
        for label, token in (("Find what:", find_txt), ("Replace with:", rep_txt)):
            inp = input_field_v2(dlg, label, token, preds[label], steps)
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
        p = SCRATCH / f"m773_t{trial_i+1}.txt"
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
    assert M772_PREREG.exists(), "M772_PREREG missing"
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "m772_prereg_exists": True,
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
            "A: UIA Edit set_edit_text/set_text/iface_value.SetValue + readback == token",
            "B: clipboard save/restore paste only if text/empty; never log content; restore; UIA readback == token; nontext disabled",
            "C: if A/B cannot readback-confirm -> no Replace All click; safe close; fail phase",
        ],
        "note": "M773 dry-run only: checkpoint/vocab/params/controls/GT/plan validated; no desktop/live/output",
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
    assert M772_PREREG.exists(), "M772_PREREG missing"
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
                              "note": "M773 abort: unexpected desktop size"}})
        return
    existing = M767.existing_npp_processes()
    if existing:
        write_abort("existing_notepadpp_process", "existing user Notepad++ process present; never touch user process", t_all,
                    {"existing": existing, "meta": {"desktop_probe_size": probe_size,
                                                    "state_version_before": state_v,
                                                    "budget_before": budget,
                                                    "no_training": True, "no_collection": True,
                                                    "no_live": True, "desktop_untouched": True,
                                                    "note": "M773 abort: existing user NPP process"}})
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
    clipboard_used_any = False
    clipboard_left_own_any = False
    clipboard_all_restored = True
    for ti in range(TRIALS):
        t_tr = time.time()
        path = SCRATCH / f"m773_t{ti+1}.txt"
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
            base_shot, base_tries = W.stable_shot(max_tries=5, interval=0.6, move_xy=(1280, 720))
            row["base_stability_tries"] = base_tries
            bp = SCRATCH / f"m773_t{ti+1}_base.png"
            base_shot.save(bp)
            row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
            steps.append("base_stable")
            fwd = run_phase_v2(model, vmap, dev, proc, h, ti, "forward", TOKEN_OLD, TOKEN_NEW, ORIGINAL_TEXT, steps)
            row["forward"] = fwd
            row["forward_ok"] = bool(fwd.get("ok"))
            try:
                pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m773_t{ti+1}_after_forward.png")
            except Exception:
                pass
            rev = run_phase_v2(model, vmap, dev, proc, h, ti, "reverse", TOKEN_NEW, TOKEN_OLD, ORIGINAL_TEXT, steps)
            row["reverse"] = rev
            row["reverse_ok"] = bool(rev.get("ok"))
            try:
                pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m773_t{ti+1}_after_reverse.png")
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
                        cr = inp.get("clipboard_restore") or {}
                        if not cr.get("restored"):
                            clipboard_all_restored = False
                        if cr.get("left_own_token"):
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
    temp_left = [str(p) for p in SCRATCH.glob("m773_t*.txt")]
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
    for r in trials:
        for pname in ("forward", "reverse"):
            ph = r.get(pname) or {}
            if ph.get("replace_all_clicked"):
                for lab, tok in (("Find what:", ph.get("find_txt")), ("Replace with:", ph.get("rep_txt"))):
                    inp = (ph.get("inputs") or {}).get(lab) or {}
                    ok = bool(inp.get("readback_ok") and inp.get("readback_value") == tok)
                    readback_checked.append({"trial": r.get("trial"), "phase": pname, "label": lab,
                                             "input_method": inp.get("input_method"),
                                             "readback_ok": ok,
                                             "readback_value": inp.get("readback_value")})
                    if not ok:
                        all_readback_ok = False
    criteria = {
        "gate_m772_prereg_exists": True,
        "trials_completed_3": bool(len(trials) == TRIALS),
        "no_training_no_collection": True,
        "disk_closed_loop_success_ge_2": bool(closed_loop >= 2),
        "replace_all_predictions_eq_6": bool(replace_all_n == 6),
        "replace_all_in_gt_ge_5": bool(replace_all_in_gt >= 5),
        "input_readback_all_ok": bool(all_readback_ok),
        "clipboard_ok": bool(clip_ok),
        "cleanup_ok": cleanup_ok,
        "guard_violations_zero": bool(guard_violations == 0),
        "nonown_new_windows_zero": bool(nonown_total == 0),
        "errors_empty": bool(len(errors) == 0),
    }
    verdict = "773-ok" if all(criteria.values()) else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": (
                "M773 Notepad++ Replace All reversible multi-step disk-semantic-feedback closed-loop v2 "
                "(0 training/0 collection; 1 live session): same frozen M765 recipe v2 checkpoint "
                "policy_gui_ground_m765_npp_v2.pt (V_task=12, 188,588 params, split=fresh; no training); "
                "own NPP -multiInst -nosession + own scratch ASCII file (2x M770_OLD, CRLF); desktop "
                "probe 2560x1440; screenshot-only sliding raw_max mask [2,0,2558,1390] grounds Find "
                "what:/Replace with:/Replace All (Replace All click policy predicted point); NEW INPUT "
                "with mandatory readback gate: A UIA Edit set_edit_text/set_text/iface_value.SetValue+"
                "readback==token; B fallback clipboard save/restore paste only text/empty, never log "
                "content, restore clipboard, UIA readback==token, nontext disabled; C if A/B no "
                "readback confirm -> no Replace All click, safe close, phase fails; disk verify forward "
                "exact expected_forward NEW=2/OLD=0; reverse exact original bytes/sha256; own kill_tree "
                "after-kill exact original; temp delete/cleanup/guard0/nonown0/errors[]."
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
            "criteria": criteria,
            "clipboard": {
                "used_any": clipboard_used_any,
                "all_restored": clipboard_all_restored if clipboard_used_any else True,
                "left_own_token_any": clipboard_left_own_any,
                "content_never_logged": True,
            },
            "readback_checked": readback_checked,
            "summary": {
                "closed_loop_success": closed_loop, "forward_disk_ok": forward_ok,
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
            "closed_loop_success": closed_loop, "forward_disk_ok": forward_ok,
            "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
            "replace_all_in_gt": replace_all_in_gt, "replace_all_n": replace_all_n,
            "input_readback_all_ok": all_readback_ok,
            "clipboard_used_any": clipboard_used_any, "clipboard_all_restored": clipboard_all_restored if clipboard_used_any else True,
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
          f"readback_all_ok={all_readback_ok} clipboard_ok={clip_ok} clipboard_used={clipboard_used_any} "
          f"guard={guard_violations} nonown={nonown_total} cleanup_ok={cleanup_ok} errors={len(errors)} "
          f"elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
