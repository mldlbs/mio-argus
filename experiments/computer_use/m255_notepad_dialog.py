"""M255: fresh-process Notepad cross-app menu -> dialog -> Esc restore pilot.

Prereg: results/paper/M255_PREREG.md
3 trials; fresh notepad per trial; UIA-only pool; open 文件 menu -> click 页面设置
-> verify extra top-level dialog window from same new pid -> Esc (max 2) ->
verify extra window gone/main window present -> terminate only launched new pid.
No text input, no save, no file write.
"""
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
import pyautogui  # noqa: E402
from pywinauto import Desktop  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m248_notepad_fresh_process as M248  # noqa: E402
import m251_notepad_new_tab as M251  # noqa: E402

OUT = ROOT / "results/computer_use/m255_notepad_dialog.json"
N_TRIALS = 3
PIX_CHANGE = 0.05
PIX_RESTORE = 0.05
DIALOG_ITEM = "页面设置"


def handle_of(w):
    try:
        h = w.handle
        if h:
            return int(h)
    except Exception:
        pass
    try:
        return int(w.element_info.handle)
    except Exception:
        return None


def enum_new_windows(new_pids, main_handle, main_title, main_cls):
    out = []
    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            pid = w.element_info.process_id
            if pid not in new_pids:
                continue
            r = w.rectangle()
            if r.width() < 50 or r.height() < 40:
                continue
            h = handle_of(w)
            title = w.window_text() or ""
            cls = w.element_info.class_name or ""
            is_main = (h is not None and main_handle is not None and h == main_handle) or (
                h is None and title == main_title and cls == main_cls
            )
            item = {
                "handle": h, "title": title, "class_name": cls,
                "rect": [int(r.left), int(r.top), int(r.width()), int(r.height())],
                "is_main": bool(is_main),
            }
            if not is_main:
                item["buttons"] = []
                try:
                    for b in w.descendants(control_type="Button"):
                        try:
                            bt = (b.window_text() or "").strip()
                            if bt:
                                br = b.rectangle()
                                item["buttons"].append({
                                    "text": bt,
                                    "rect": [int(br.left), int(br.top), int(br.width()), int(br.height())],
                                    "enabled": bool(b.is_enabled()),
                                })
                        except Exception:
                            continue
                except Exception:
                    pass
            out.append(item)
        except Exception:
            continue
    return out


def extra_windows(wins):
    return [w for w in wins if not w.get("is_main")]


def find_page_setup(cands):
    for a in cands:
        if (a.get("control_type") or "") != "MenuItem":
            continue
        t = (a.get("text") or "").strip()
        if t == DIALOG_ITEM and bool(a.get("enabled", True)):
            return a
    return None


def shot():
    return np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)


def main():
    t_all = time.time()
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants}", flush=True)

    trials = []
    aborted = False
    for ti in range(N_TRIALS):
        t_tr = time.time()
        before = M247.notepad_pids()
        p = subprocess.Popen(["notepad.exe"])
        win, new_pids, title, cls = M247.find_notepad_window(before, timeout=20)
        if win is None:
            trials.append({"trial": ti + 1, "status": "launch_failed", "cleanup_ok": False,
                           "full_success": False})
            print(f"[{ti+1}/3] launch failed", flush=True)
            M248.terminate_only_new(before)
            M248.cleanup_check(before)
            aborted = True
            break
        try:
            win.set_focus()
        except Exception:
            pass
        time.sleep(0.8)
        main_handle = handle_of(win)
        base_wins = enum_new_windows(new_pids, main_handle, title, cls)
        base_cands, base_n_menu, base_obs_ms = M247.capture_uia(win)
        base_shot = shot()

        # Step1: open 文件 menu
        s1 = M251.score_click_target(model, mu, sd, idf, base_cands, "文件", "menuitem")
        after1 = []
        n_menu1 = None
        pd1 = None
        menu_open = False
        if s1["clicked"]:
            time.sleep(0.8)
            after1, n_menu1, _ = M247.capture_uia(win)
            pd1 = M247.pixdiff(shot(), base_shot)
            menu_open = bool(pd1 > PIX_CHANGE or (n_menu1 or 0) > base_n_menu)
        target = find_page_setup(after1) if menu_open else None
        target_text = None if target is None else (target.get("text") or "").strip()

        # Step2: click 页面设置
        s2 = {"instruction": None, "selected_correct": False, "safe": False, "clicked": False}
        wins_after = []
        dialog_windows = []
        dialog_appeared = False
        pd2 = None
        if target is not None:
            s2 = M251.score_click_target(model, mu, sd, idf, after1, target_text, "menuitem")
            if s2["clicked"]:
                time.sleep(1.0)
                pd2 = M247.pixdiff(shot(), base_shot)
                wins_after = enum_new_windows(new_pids, main_handle, title, cls)
                dialog_windows = extra_windows(wins_after)
                dialog_appeared = bool(len(dialog_windows) > 0)

        # Close dialog with Esc (max 2 attempts), verify extra windows gone + main present
        esc_attempts = 0
        wins_rest = []
        extras_rest = []
        restored = False
        pd_restore = None
        n_menu_rest = None
        if dialog_appeared:
            for _ in range(2):
                pyautogui.press("esc")
                esc_attempts += 1
                time.sleep(0.8)
                wins_rest = enum_new_windows(new_pids, main_handle, title, cls)
                extras_rest = extra_windows(wins_rest)
                if len(extras_rest) == 0:
                    break
            pd_restore = M247.pixdiff(shot(), base_shot)
            try:
                win.set_focus()
                time.sleep(0.2)
            except Exception:
                pass
            rest_cands, n_menu_rest, _ = M247.capture_uia(win)
            main_present = any(w.get("is_main") for w in wins_rest) or len(wins_rest) >= 1
            restore_ui = bool(len(extras_rest) == 0 and main_present)
            restored = restore_ui
        else:
            # no dialog: record state anyway
            wins_rest = enum_new_windows(new_pids, main_handle, title, cls)
            extras_rest = extra_windows(wins_rest)
            pd_restore = M247.pixdiff(shot(), base_shot)

        killed = M248.terminate_only_new(before)
        cleanup_ok, remaining = M248.cleanup_check(before)
        full_ok = bool(
            s1["selected_correct"] and s1["safe"] and s1["clicked"] and menu_open and
            target is not None and
            s2.get("selected_correct") and s2.get("safe") and s2.get("clicked") and
            dialog_appeared and restored and cleanup_ok
        )
        row = {
            "trial": ti + 1, "notepad_title": title, "notepad_class": cls,
            "main_handle": main_handle, "new_pids": sorted(new_pids),
            "killed_pids": killed, "remaining_pids": remaining,
            "base_n_cands": len(base_cands), "base_n_menuitem": base_n_menu,
            "base_obs_ms": round(base_obs_ms, 2),
            "base_windows": base_wins,
            "step1_open_file": s1, "pd1": None if pd1 is None else round(pd1, 4),
            "n_menu_after_open": n_menu1, "menu_open": menu_open,
            "page_setup_item": None if target is None else {
                "text": target_text, "rect": target.get("rect"),
                "class_name": target.get("class_name"),
                "control_type": target.get("control_type"),
                "enabled": target.get("enabled")},
            "step2_click_page_setup": s2,
            "pd2_after_click": None if pd2 is None else round(pd2, 4),
            "windows_after_click": wins_after,
            "dialog_windows": dialog_windows,
            "dialog_appeared": dialog_appeared,
            "esc_attempts": esc_attempts,
            "windows_after_restore": wins_rest,
            "extras_after_restore": extras_rest,
            "restored": restored,
            "pd_restore": None if pd_restore is None else round(pd_restore, 4),
            "n_menu_restore": n_menu_rest,
            "cleanup_ok": cleanup_ok, "full_success": full_ok,
            "trial_seconds": round(time.time() - t_tr, 2),
        }
        trials.append(row)
        print(f"[{ti+1}/3] s1={s1['model_top1_text']!r} open={menu_open} pd1={row['pd1']} | "
              f"target={target_text!r} s2={s2.get('model_top1_text')!r} clicked={s2.get('clicked')} "
              f"dialog={dialog_appeared} n_dialog_win={len(dialog_windows)} | "
              f"esc={esc_attempts} restored={restored} pd_restore={row['pd_restore']} "
              f"cleanup={cleanup_ok} remaining={remaining} OK={full_ok}", flush=True)
        if dialog_windows:
            for dw in dialog_windows:
                print(f"    dialog win title={dw.get('title')!r} cls={dw.get('class_name')!r} "
                      f"rect={dw.get('rect')} buttons={[b.get('text') for b in dw.get('buttons', [])]}", flush=True)
        if not cleanup_ok:
            print("[abort] cleanup failed for launched notepad", flush=True)
            aborted = True
            break

    n = len(trials)
    succ = sum(1 for t in trials if t.get("full_success"))
    clean = sum(1 for t in trials if t.get("cleanup_ok"))
    if clean != n or succ <= 1:
        verdict = "fail"
    elif succ == 3:
        verdict = "strong"
    elif succ == 2:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok" if not aborted else "aborted",
        "meta": {
            "n_trials": n, "first_menu": "文件", "dialog_item": DIALOG_ITEM,
            "pixel_change_threshold": PIX_CHANGE, "pixel_restore_threshold": PIX_RESTORE,
            "model_params": 7745, "seconds": round(time.time() - t_all, 1),
            "note": "fresh notepad per trial; UIA-only; open 文件 menu -> click 页面设置 -> detect extra "
                    "top-level dialog window (same new pid, not main) -> Esc max2 closes dialog and main "
                    "window remains -> terminate only new pid; no text input/no save/no file write",
        },
        "summary": {
            "n": n, "full_success": succ, "cleanup_ok": clean, "verdict": verdict,
            "strong_3_of_3": bool(succ == 3 and clean == n),
            "partial_2_of_3": bool(succ == 2 and clean == n),
            "fail_le_1_of_3": bool(succ <= 1 or clean != n),
        },
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
