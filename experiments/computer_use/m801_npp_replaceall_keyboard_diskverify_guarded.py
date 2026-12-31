"""M801: Notepad++ Replace All pure keyboard input (NO clipboard use at all) + screenshot-only localization + disk semantic verifier sole post-input verifier + reversible disk closed loop.

Prereg: results/paper/M800_PREREG.md
- Frozen M765 recipe v2 checkpoint policy_gui_ground_m765_npp_v2.pt
  (V_task=12, GuiGroundV5(12)=188,588 params, split=fresh; 0 training/fine-tune).
- Own Notepad++ (-multiInst -nosession) + own scratch ASCII file per trial
  (2x M770_OLD, CRLF); abort if existing user Notepad++ process; desktop 2560x1440.
- NO clipboard use at all: no clipboard API calls, no Ctrl+C, no Ctrl+V,
  no clipboard reads/writes/logging (clipboard_touched=false, paste_count=0,
  copy_count=0, content_never_logged=true).
- NO UIA Edit set_edit_text/ValuePattern/UIA control addressing calls.
- NO Ctrl+C readback gate (M799 showed NPP Replace dialog Ctrl+C is a no-op and
  the gate tested clipboard not field). Disk semantic verifier is the SOLE
  post-input verifier.
- Screenshot-only sliding raw_max mask [2,0,2558,1390] grounds Find what: /
  Replace with: / Replace All; clicks use policy predicted points; if pred not
  in GT/client no blind click -> safe close fail.
- Keyboard adaptive strategy:
  A = keyboard:explicit_shift (per-char explicit Shift mapping: A-Z shift+lower,
      '_' shift+'-', else press; sleep 0.05s)
  B = keyboard:write (pyautogui.write(token, interval=0.05))
  trial 1 uses A; later trial reuses strategy of first successful forward trial,
  else trial 2 uses B, trial 3 uses A.
- Per trial forward: Ctrl+H #32770 -> stability gate -> predict 3 controls ->
  click predicted Find field center -> 0.3s -> Ctrl+A -> 0.12s -> type M770_OLD
  -> 0.3s -> Replace field same M770_NEW -> click predicted Replace All -> 1.0s
  -> msgbox safe Enter/WM_CLOSE -> close dialog -> main foreground -> Ctrl+S ->
  0.7s -> disk verify forward exact expected_forward (NEW=2/OLD=0 sha 9e78d289...).
  If forward fails skip reverse (reverse_skipped=true); if forward ok reverse
  Ctrl+H Find=M770_NEW/Replace=M770_OLD -> Replace All -> Ctrl+S -> disk verify
  exact original bytes/sha256 7f39230c... byte-equal. On failure restore own
  scratch original bytes from memory before kill; own kill_tree -> after-kill
  exact original; own temp delete/cleanup/guard0/nonown0/errors[]; 3 trials;
  1 live session; 0 training/0 collection.
- M800/M800_PREREG/M799/M796/M793/M791/M758/M768/capstone v3.7 unchanged.

Usage:
  python -u experiments/computer_use/m801_npp_replaceall_keyboard_diskverify_guarded.py --dry-run
  python -u experiments/computer_use/m801_npp_replaceall_keyboard_diskverify_guarded.py
Output: results/computer_use/m801_npp_replaceall_keyboard_diskverify_guarded.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m801_scratch/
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
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m672_noncanvas_multiapp as M  # noqa: E402
import m764_npp_capture_round2 as CAP  # noqa: E402
import m767_npp_live_suite_guarded as M767  # noqa: E402
import m771_npp_replaceall_closedloop_guarded as W  # noqa: E402

OUT = ROOT / "results/computer_use/m801_npp_replaceall_keyboard_diskverify_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m801_scratch"
M800_PREREG = ROOT / "results/paper/M800_PREREG.md"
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
STRATEGY_A = "keyboard:explicit_shift"
STRATEGY_B = "keyboard:write"
ALLOWED_STRATEGIES = (STRATEGY_A, STRATEGY_B)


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


def keyboard_type_explicit(text, step_s=0.05):
    """Strategy A: per-char explicit Shift mapping (uppercase A-Z, underscore)."""
    for ch in text:
        if "A" <= ch <= "Z":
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


def type_token(token, strategy):
    if strategy == STRATEGY_A:
        keyboard_type_explicit(token, step_s=0.05)
    elif strategy == STRATEGY_B:
        pyautogui.write(token, interval=0.05)
    else:
        raise ValueError("unknown_strategy:" + str(strategy))


def input_field_type(label, token, pred, strategy, field_steps):
    """Pure keyboard input: click predicted field center -> Ctrl+A -> type. NO clipboard/UIA/readback."""
    info = {
        "label": label, "token": token, "token_len": len(token),
        "input_method": strategy, "typed_len": None,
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
        type_token(token, strategy)
        time.sleep(0.3)
        info["typed_len"] = len(token)
        field_steps.append("input_%s:%s_no_clipboard" % (label, strategy))
        info["ok"] = True
    except Exception as e:
        info["errors"].append("input_exception:" + repr(e))
        info["failure_reason"] = "input_exception"
    return info


def run_phase(model, vmap, dev, proc, h, trial_i, phase, find_txt, rep_txt, original_text, steps, strategy):
    info = {
        "phase": phase, "ok": False, "find_txt": find_txt, "rep_txt": rep_txt,
        "keyboard_strategy": strategy, "keyboard_method": strategy,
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
        dp = SCRATCH / f"m801_t{trial_i+1}_{phase}_dialog.png"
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
        # Pure keyboard inputs (no clipboard, no Ctrl+C readback gate, no UIA)
        for label, token in (("Find what:", find_txt), ("Replace with:", rep_txt)):
            inp = input_field_type(label, token, preds[label], strategy, steps)
            info["inputs"][label] = inp
            if not inp.get("ok"):
                info["failure_reasons"].append("input_failed:" + label)
                info["failure_reasons"].append(inp.get("failure_reason") or "input_not_ok")
        inputs_ok = all(
            (info["inputs"].get(lab) or {}).get("ok") and
            (info["inputs"].get(lab) or {}).get("typed_len") == len(tok) and
            (info["inputs"].get(lab) or {}).get("input_method") in ALLOWED_STRATEGIES
            for lab, tok in (("Find what:", find_txt), ("Replace with:", rep_txt))
        )
        if not inputs_ok:
            cl = W.close_own_dialog(dh, h)
            info["dialog_closed"] = cl["closed"]
            steps.append(f"{phase}:input_fail_no_replaceall_click_safe_close")
            return info
        steps.append(f"{phase}:inputs_typed_ok")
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
        p = SCRATCH / "m801_live_doc.txt"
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
    assert M800_PREREG.exists(), "M800_PREREG missing"
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "clipboard_touched": False, "clipboard_api_calls": 0,
        "m800_prereg_exists": True,
        "checkpoint": str(M767.CKPT.relative_to(ROOT)).replace("\\", "/"),
        "checkpoint_bytes": M767.CKPT.stat().st_size,
        "arch": ck.get("arch"), "params": n_params, "expected_params": 188588,
        "vocab_size": len(vocab), "vocab": vocab, "split": ck.get("split"),
        "trials": TRIALS, "tokens": {"old": TOKEN_OLD, "new": TOKEN_NEW},
        "original_text": ORIGINAL_TEXT, "expected_forward": EXPECTED_FORWARD,
        "original_sha256": sha256_text(ORIGINAL_TEXT),
        "control_gt": CONTROL_GT, "edit_rects": EDIT_RECTS,
        "mask_rect": M767.NPP_MASK_RECT,
        "keyboard_strategies": {
            "A": "keyboard:explicit_shift (per-char explicit Shift A-Z/underscore, else press; sleep 0.05s)",
            "B": "keyboard:write (pyautogui.write token interval=0.05)",
            "adaptive_policy": "trial1 A; later reuse first successful forward trial strategy else trial2 B/trial3 A",
        },
        "safety_plan": [
            "NO clipboard API calls at all; clipboard_touched=false; clipboard_paste_count=0; clipboard_copy_count=0; clipboard_content_never_logged=true",
            "NO Ctrl+C readback gate; disk semantic verifier sole post-input verifier",
            "NO UIA Edit set_edit_text/ValuePattern/UIA control addressing calls; if pred not GT/client no blind click safe close",
            "own scratch original bytes restored from memory before kill on failure; own kill_tree; temp delete; cleanup/guard0/nonown0/errors[]",
        ],
        "note": "M801 dry-run only: checkpoint/vocab/params/controls/GT/keyboard-strategy/disk-verify/no-clipboard plan validated; no desktop/clipboard/live/output",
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
    assert M800_PREREG.exists(), "M800_PREREG missing"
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
                              "note": "M801 abort: unexpected desktop size"}})
        return
    existing = M767.existing_npp_processes()
    if existing:
        write_abort("existing_notepadpp_process", "existing user Notepad++ process present; never touch user process", t_all,
                    {"existing": existing, "meta": {"desktop_probe_size": probe_size,
                                                    "state_version_before": state_v,
                                                    "budget_before": budget,
                                                    "no_training": True, "no_collection": True,
                                                    "no_live": True, "desktop_untouched": True,
                                                    "note": "M801 abort: existing user NPP process"}})
        return

    # NO clipboard probe and NO clipboard calls: this script never touches clipboard.
    model, vocab, vmap, ck = M767.load_model()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(dev).eval()
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] {M767.CKPT.name} params={n_params} vocab={len(vocab)} dev={dev} clipboard_touched=False", flush=True)

    before_all_wins = CAP.visible_windows()
    trials = []
    errors = []
    launched_pids = []
    guard_violations = 0
    nonown_total = 0
    strategy_success = None
    for ti in range(TRIALS):
        if strategy_success is not None:
            strategy = strategy_success
        elif ti == 0:
            strategy = STRATEGY_A
        elif ti == 1:
            strategy = STRATEGY_B
        else:
            strategy = STRATEGY_A
        t_tr = time.time()
        path = SCRATCH / "m801_live_doc.txt"
        proc = None
        row = {
            "trial": ti + 1, "success": False, "forward_ok": False, "reverse_ok": False,
            "reverse_attempted": False, "reverse_skipped": False, "after_kill_ok": False,
            "keyboard_strategy": strategy, "keyboard_method": strategy,
            "error": None, "errors": [], "failure_reasons": [], "steps": [], "prediction_list": [],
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
            bp = SCRATCH / f"m801_t{ti+1}_base.png"
            base_shot.save(bp)
            row["screenshot_base"] = str(bp.relative_to(ROOT)).replace("\\", "/")
            steps.append("base_stable")
            fwd = run_phase(model, vmap, dev, proc, h, ti, "forward", TOKEN_OLD, TOKEN_NEW, ORIGINAL_TEXT, steps, strategy)
            row["forward"] = fwd
            row["forward_ok"] = bool(fwd.get("ok"))
            try:
                pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m801_t{ti+1}_after_forward.png")
            except Exception:
                pass
            if row["forward_ok"]:
                row["reverse_attempted"] = True
                rev = run_phase(model, vmap, dev, proc, h, ti, "reverse", TOKEN_NEW, TOKEN_OLD, ORIGINAL_TEXT, steps, strategy)
                row["reverse"] = rev
                row["reverse_ok"] = bool(rev.get("ok"))
                try:
                    pyautogui.screenshot().convert("RGB").save(SCRATCH / f"m801_t{ti+1}_after_reverse.png")
                except Exception:
                    pass
            else:
                row["reverse_attempted"] = False
                row["reverse_skipped"] = True
                row["reverse_ok"] = False
                row["reverse"] = {"skipped": True, "reason": "forward_not_ok"}
            row["success"] = bool(row["forward_ok"] and row["reverse_attempted"] and row["reverse_ok"])
            if row["success"] and strategy_success is None:
                strategy_success = strategy
            for phase_name, ph in (("forward", fwd), ("reverse", row.get("reverse") or {})):
                for lab in CONTROL_ORDER:
                    p = (ph.get("predictions") or {}).get(lab) if isinstance(ph, dict) else None
                    if p:
                        row["prediction_list"].append({
                            "phase": phase_name, "label": lab, "pred_xy": p.get("pred_xy"),
                            "in_gt": p.get("in_gt"), "in_client": p.get("in_client"),
                            "logit": p.get("logit"), "gt_rank_masked": p.get("gt_rank_masked"),
                            "gt_margin_to_masked_top1": p.get("gt_margin_to_masked_top1"),
                            "infer_seconds": p.get("infer_seconds"),
                        })
            fr = list(fwd.get("failure_reasons", []))
            errs = list(fwd.get("errors", []))
            if isinstance(row.get("reverse"), dict) and row["reverse_attempted"]:
                fr += list(row["reverse"].get("failure_reasons", []))
                errs += list(row["reverse"].get("errors", []))
            row["failure_reasons"] = fr
            row["errors"] = errs
            if row["errors"]:
                errors.extend({"trial": ti + 1, "error": e} for e in row["errors"])
            # Failure safety: restore own scratch original bytes from memory before kill
            orig_b = ORIGINAL_TEXT.encode("utf-8")
            cur_b = path.read_bytes() if path.exists() else b""
            row["disk_before_cleanup_sha256"] = sha256_bytes(cur_b)
            row["disk_before_cleanup_equals_original"] = bool(cur_b == orig_b)
            row["restored_from_memory_after_failure"] = False
            if (not row["success"]) and cur_b != orig_b:
                try:
                    path.write_bytes(orig_b)
                    row["restored_from_memory_after_failure"] = True
                    row["restored_sha256"] = sha256_text(ORIGINAL_TEXT)
                    steps.append("restore_original_bytes_from_memory_before_kill")
                except Exception as e:
                    row["restore_error"] = repr(e)
                    errors.append({"trial": ti + 1, "error": "restore_failed:" + repr(e)})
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
                    "equals_original": bool(after_txt == orig_b),
                    "old_count": after_txt.decode("utf-8", errors="replace").count(TOKEN_OLD),
                    "new_count": after_txt.decode("utf-8", errors="replace").count(TOKEN_NEW),
                }
                row["after_kill_ok"] = bool(after_txt == orig_b)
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
            row["trial_full_success"] = bool(row["success"] and row["after_kill_ok"] and
                                             row["reverse_attempted"] and row["cleanup_ok_trial"])
            row["steps_count"] = len(steps)
            row["seconds"] = round(time.time() - t_tr, 2)
            print(f"[trial {ti+1}/{TRIALS}] strategy={strategy} fwd={row['forward_ok']} rev_attempted={row['reverse_attempted']} "
                  f"rev={row['reverse_ok']} after_kill={row['after_kill_ok']} full={row['trial_full_success']} "
                  f"steps={row['steps_count']} sec={row['seconds']} fwd_fail={fwd.get('failure_reasons')} "
                  f"rev_fail={(row.get('reverse') or {}).get('failure_reasons') if row['reverse_attempted'] else None}",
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
    temp_left = [str(p) for p in SCRATCH.glob("m801_live_doc.txt")]
    global_cleanup_ok = bool(len(alive) == 0 and len(npp_left) == 0 and len(temp_left) == 0 and len(global_nonown_new) == 0)
    trial_cleanup_ok = all(r.get("cleanup_ok_trial", False) for r in trials)
    cleanup_ok = bool(global_cleanup_ok and trial_cleanup_ok)

    closed_loop = sum(1 for r in trials if r.get("success") and r.get("after_kill_ok"))
    forward_ok = sum(1 for r in trials if r.get("forward_ok"))
    reverse_ok = sum(1 for r in trials if r.get("reverse_ok"))
    after_kill_ok = sum(1 for r in trials if r.get("after_kill_ok"))
    trials_full_success = sum(1 for r in trials if r.get("trial_full_success"))
    preds_all = [p for r in trials for p in r.get("prediction_list", [])]

    def summarize_preds(sub):
        return {
            "n": len(sub),
            "in_gt": sum(1 for p in sub if p.get("in_gt")),
            "in_client": sum(1 for p in sub if p.get("in_client")),
            "all_in_gt_client": bool(len(sub) > 0 and all(p.get("in_gt") and p.get("in_client") for p in sub)),
            "preds": sub,
        }

    pred_by_label = {}
    forward_by_label = {}
    reverse_by_label = {}
    for lab in CONTROL_ORDER:
        pred_by_label[lab] = summarize_preds([p for p in preds_all if p["label"] == lab])
        forward_by_label[lab] = summarize_preds([p for p in preds_all if p["label"] == lab and p["phase"] == "forward"])
        reverse_by_label[lab] = summarize_preds([p for p in preds_all if p["label"] == lab and p["phase"] == "reverse"])
    forward_preds = [p for p in preds_all if p["phase"] == "forward"]
    reverse_preds = [p for p in preds_all if p["phase"] == "reverse"]
    forward_total_all_ok = bool(len(forward_preds) > 0 and all(p.get("in_gt") and p.get("in_client") for p in forward_preds))
    reverse_total_all_ok = bool(len(reverse_preds) > 0 and all(p.get("in_gt") and p.get("in_client") for p in reverse_preds))

    # Input / no-clipboard accounting across executed phases
    inputs_checked = []
    all_input_methods_keyboard = True
    all_inputs_clipboard_untouched = True
    for r in trials:
        for pname in ("forward", "reverse"):
            ph = r.get(pname) or {}
            if isinstance(ph, dict) and ph.get("inputs"):
                for lab, tok in (("Find what:", ph.get("find_txt")), ("Replace with:", ph.get("rep_txt"))):
                    inp = (ph.get("inputs") or {}).get(lab) or {}
                    method = inp.get("input_method")
                    if method not in ALLOWED_STRATEGIES:
                        all_input_methods_keyboard = False
                    if inp.get("clipboard_used") or inp.get("clipboard_paste_used"):
                        all_inputs_clipboard_untouched = False
                    inputs_checked.append({
                        "trial": r.get("trial"), "phase": pname, "label": lab,
                        "input_method": method, "typed_len": inp.get("typed_len"),
                        "expected_len": len(tok), "token": tok,
                        "clipboard_used": inp.get("clipboard_used"),
                        "clipboard_paste_used": inp.get("clipboard_paste_used"),
                        "uia_used": inp.get("uia_used"),
                    })

    criteria = {
        "gate_m800_prereg_exists": True,
        "trials_completed_3": bool(len(trials) == TRIALS),
        "no_training_no_collection": True,
        "trials_full_success_ge_2": bool(trials_full_success >= 2),
        "forward_disk_ok_ge_2": bool(forward_ok >= 2),
        "reverse_disk_ok_ge_2": bool(reverse_ok >= 2),
        "after_kill_ok_ge_2": bool(after_kill_ok >= 2),
        "all_executed_predictions_in_gt": bool(len(preds_all) > 0 and all(
            p.get("in_gt") and p.get("in_client") for p in preds_all)),
        "forward_controls_each_3_in_gt": bool(all(
            forward_by_label[lab]["n"] == 3 and forward_by_label[lab]["in_gt"] == 3 and forward_by_label[lab]["in_client"] == 3
            for lab in CONTROL_ORDER)),
        "reverse_executed_ge_6_all_in_gt": bool(
            forward_total_all_ok and len(reverse_preds) >= 6 and reverse_total_all_ok),
        "input_method_all_keyboard": bool(all_input_methods_keyboard and len(inputs_checked) > 0),
        "clipboard_touched_false": True,
        "clipboard_paste_count_zero": True,
        "clipboard_copy_count_zero": True,
        "clipboard_content_never_logged": True,
        "no_uia_input_calls": True,
        "uia_input_calls_zero": True,
        "inputs_clipboard_untouched": bool(all_inputs_clipboard_untouched),
        "cleanup_ok": cleanup_ok,
        "guard_violations_zero": bool(guard_violations == 0),
        "nonown_new_windows_zero": bool(nonown_total == 0),
        "errors_empty": bool(len(errors) == 0),
    }
    verdict = "801-ok" if all(criteria.values()) else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": (
                "M801 Notepad++ Replace All pure keyboard input (NO clipboard use at all; clipboard_touched=false, "
                "clipboard_paste_count=0, clipboard_copy_count=0) + screenshot-only localization + disk semantic "
                "verifier as sole post-input verifier + reversible disk closed loop (0 training/0 collection; 1 live "
                "session; NO UIA Edit set_edit_text/ValuePattern/UIA control addressing calls; NO Ctrl+C readback gate): "
                "frozen M765 recipe v2 checkpoint policy_gui_ground_m765_npp_v2.pt (V_task=12, 188,588 params, "
                "split=fresh; no training); own NPP -multiInst -nosession + own scratch ASCII m801_live_doc.txt (2x "
                "M770_OLD, CRLF, len47, sha 7f39230c...; recreated per trial/deleted; original bytes restored from "
                "memory before kill on failure); keyboard adaptive strategy A keyboard:explicit_shift (per-char "
                "explicit Shift A-Z/_ sleep0.05) / B keyboard:write (pyautogui.write interval0.05); trial1 A; later "
                "reuse first successful forward trial strategy else trial2 B/trial3 A; screenshot-only sliding raw_max "
                "mask [2,0,2558,1390] grounds Find what:/Replace with:/Replace All; click predicted field center -> "
                "0.3s -> Ctrl+A -> 0.12s -> keyboard type token -> 0.3s; click predicted Replace All; msgbox safe "
                "Enter/WM_CLOSE; disk verify forward exact expected_forward NEW=2/OLD=0; if forward fails skip reverse; "
                "reverse exact original bytes/sha256; own kill_tree after-kill exact original; temp delete/cleanup/"
                "guard0/nonown0/errors[]; uia_input_calls=0; clipboard_touched=false."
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
            "clipboard_touched": False,
            "clipboard_paste_count": 0,
            "clipboard_copy_count": 0,
            "clipboard_content_never_logged": True,
            "clipboard_api_calls": 0,
            "uia_input_calls": 0, "uia_control_addressing_calls": 0,
            "criteria": criteria,
            "inputs_checked": inputs_checked,
            "keyboard_strategy_policy": "trial1 A explicit_shift; later reuse first successful forward trial strategy else trial2 B write/trial3 A explicit_shift",
            "summary": {
                "closed_loop_success": closed_loop, "trials_full_success": trials_full_success,
                "forward_disk_ok": forward_ok, "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
                "replace_all_in_gt": [pred_by_label["Replace All"]["in_gt"], pred_by_label["Replace All"]["n"]],
                "find_what_in_gt": [pred_by_label["Find what:"]["in_gt"], pred_by_label["Find what:"]["n"]],
                "replace_with_in_gt": [pred_by_label["Replace with:"]["in_gt"], pred_by_label["Replace with:"]["n"]],
                "forward_predictions_in_gt": [sum(1 for p in forward_preds if p.get("in_gt")), len(forward_preds)],
                "reverse_predictions_in_gt": [sum(1 for p in reverse_preds if p.get("in_gt")), len(reverse_preds)],
                "guard_violations": guard_violations, "nonown_new_windows_total": nonown_total,
                "errors": errors, "cleanup_ok": cleanup_ok,
                "launched_pids": launched_pids, "alive_launched_pids_after": alive,
                "npp_processes_after": npp_left, "temp_txt_left": temp_left,
                "global_nonown_new_windows": global_nonown_new,
            },
        },
        "trials": trials,
        "predictions_by_label": pred_by_label,
        "forward_predictions_by_label": forward_by_label,
        "reverse_predictions_by_label": reverse_by_label,
        "errors": errors,
        "summary": {
            "closed_loop_success": closed_loop, "trials_full_success": trials_full_success,
            "forward_disk_ok": forward_ok, "reverse_disk_ok": reverse_ok, "after_kill_ok": after_kill_ok,
            "replace_all_in_gt": pred_by_label["Replace All"]["in_gt"], "replace_all_n": pred_by_label["Replace All"]["n"],
            "forward_predictions_in_gt": [sum(1 for p in forward_preds if p.get("in_gt")), len(forward_preds)],
            "reverse_predictions_in_gt": [sum(1 for p in reverse_preds if p.get("in_gt")), len(reverse_preds)],
            "input_method_all_keyboard": all_input_methods_keyboard,
            "inputs_clipboard_untouched": all_inputs_clipboard_untouched,
            "clipboard_touched": False, "clipboard_paste_count": 0, "clipboard_copy_count": 0,
            "clipboard_content_never_logged": True,
            "uia_input_calls": 0,
            "cleanup_ok": cleanup_ok, "guard_violations": guard_violations,
            "nonown_new_windows_total": nonown_total, "errors": errors,
        },
        "verdict": verdict,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} closed_loop={closed_loop}/{TRIALS} full={trials_full_success}/{TRIALS} "
          f"forward_ok={forward_ok}/{TRIALS} reverse_ok={reverse_ok}/{TRIALS} after_kill_ok={after_kill_ok}/{TRIALS} "
          f"ReplaceAll_in_gt={pred_by_label['Replace All']['in_gt']}/{pred_by_label['Replace All']['n']} "
          f"forward_preds={sum(1 for p in forward_preds if p.get('in_gt'))}/{len(forward_preds)} "
          f"reverse_preds={sum(1 for p in reverse_preds if p.get('in_gt'))}/{len(reverse_preds)} "
          f"keyboard_methods={all_input_methods_keyboard} clipboard_touched=False guard={guard_violations} "
          f"nonown={nonown_total} cleanup_ok={cleanup_ok} errors={len(errors)} "
          f"elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
