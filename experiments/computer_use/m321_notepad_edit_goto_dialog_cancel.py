"""M321: Notepad fresh-process 编辑->转到 dialog restore generalization (Esc primary, 取消 fallback; 3 trials).

Prereg: results/paper/M321_PREREG.md
Uses M220 deterministic policy refit; UIA-only candidate pool; full main-window UIA diff
(M256) for dialog detection/restore; unconditional Esc max 2; if not restored, safe 取消
button click fallback; cleanup only launched new pid; no text input/no Go/no save/file write.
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

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m248_notepad_fresh_process as M248  # noqa: E402
import m251_notepad_new_tab as M251  # noqa: E402
import m256_notepad_dialog_probe as M256  # noqa: E402

OUT = ROOT / "results/computer_use/m321_notepad_edit_goto_dialog_cancel.json"
N_TRIALS = 3
PIX_CHANGE = 0.05
PIX_RESTORE = 0.05
FIRST_MENU = "编辑"
DIALOG_ITEM = "转到"


def uia_diff_keys(base, cur):
    def key(a):
        return (a.get("text", ""), tuple(a.get("rect") or []), a.get("class_name", ""), a.get("control_type", ""))
    bk = {key(a) for a in base}
    ck = {key(a) for a in cur}
    added = ck - bk
    removed = bk - ck
    added_samples = [a for a in cur if key(a) in added][:60]
    return {
        "n_added": len(added), "n_removed": len(removed),
        "added_texts": [a.get("text", "") for a in added_samples],
        "added_samples": [{"text": a.get("text", ""), "rect": a.get("rect"),
                           "class_name": a.get("class_name", ""),
                           "control_type": a.get("control_type", ""),
                           "enabled": a.get("enabled")} for a in added_samples[:40]],
    }


def find_target_item(cands):
    for a in cands:
        if (a.get("control_type") or "") != "MenuItem":
            continue
        t = (a.get("text") or "").strip()
        if t == DIALOG_ITEM and bool(a.get("enabled", True)):
            return a
    return None


def main():
    t_all = time.time()
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants}", flush=True)

    trials = []
    aborted = False
    for ti in range(N_TRIALS):
        t_tr = time.time()
        before = M247.notepad_pids()
        subprocess.Popen(["notepad.exe"])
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
        base_cands, base_n_menu, base_obs_ms = M247.capture_uia(win)
        base_uia = M256.uia_all(win)
        base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)

        # Step1 open 编辑 menu
        s1 = M251.score_click_target(model, mu, sd, idf, base_cands, FIRST_MENU, "menuitem")
        after1 = []
        n_menu1 = None
        pd1 = None
        menu_open = False
        if s1["clicked"]:
            time.sleep(0.8)
            after1, n_menu1, _ = M247.capture_uia(win)
            shot1 = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            pd1 = M247.pixdiff(shot1, base_shot)
            menu_open = bool(pd1 > PIX_CHANGE or (n_menu1 or 0) > base_n_menu)
        target = find_target_item(after1) if menu_open else None
        target_text = None if target is None else (target.get("text") or "").strip()

        # Step2 click 转到
        s2 = {"instruction": None, "selected_correct": False, "safe": False, "clicked": False}
        pd2 = None
        diff_click = {"n_added": 0, "n_removed": 0, "added_texts": [], "added_samples": []}
        dialog_appeared = False
        if target is not None:
            s2 = M251.score_click_target(model, mu, sd, idf, after1, target_text, "menuitem")
            if s2["clicked"]:
                time.sleep(1.2)
                shot2 = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                pd2 = M247.pixdiff(shot2, base_shot)
                uia_after_click = M256.uia_all(win)
                diff_click = uia_diff_keys(base_uia, uia_after_click)
                added_texts = set(diff_click["added_texts"])
                has_dialog = bool(("转到" in added_texts or "取消" in added_texts or "行号" in added_texts))
                dialog_appeared = bool(
                    (diff_click["n_added"] > 5 and has_dialog) or
                    ((pd2 or 0) > PIX_CHANGE and diff_click["n_added"] > 0)
                )

        # Step3 unconditional Esc max 2
        esc_attempts = 0
        pd_restore = None
        diff_rest = {"n_added": 0, "n_removed": 0, "added_texts": [], "added_samples": []}
        restored_esc = False
        for _ in range(2):
            pyautogui.press("esc")
            esc_attempts += 1
            time.sleep(0.8)
            shot_rest = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            pd_restore = M247.pixdiff(shot_rest, base_shot)
            uia_restore = M256.uia_all(win)
            diff_rest = uia_diff_keys(base_uia, uia_restore)
            restored_esc = bool(diff_rest["n_added"] == 0 and diff_rest["n_removed"] == 0 and
                                (pd_restore or 0) < PIX_RESTORE)
            if restored_esc:
                break

        # Step4 fallback safe 取消 button if Esc didn't restore
        cancel_fallback = False
        s3 = {"instruction": None, "selected_correct": False, "safe": False, "clicked": False}
        pd_cancel = None
        diff_cancel = {"n_added": 0, "n_removed": 0, "added_texts": [], "added_samples": []}
        restored_cancel = False
        if not restored_esc:
            cancel_fallback = True
            cands_fb, _, _ = M247.capture_uia(win)
            s3 = M251.score_click_target(model, mu, sd, idf, cands_fb, "取消", "button")
            if s3["clicked"]:
                time.sleep(0.8)
                shot_c = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                pd_cancel = M247.pixdiff(shot_c, base_shot)
                uia_c = M256.uia_all(win)
                diff_cancel = uia_diff_keys(base_uia, uia_c)
                restored_cancel = bool(diff_cancel["n_added"] == 0 and diff_cancel["n_removed"] == 0 and
                                       (pd_cancel or 0) < PIX_RESTORE)

        restored = bool(restored_esc or restored_cancel)
        killed = M248.terminate_only_new(before)
        cleanup_ok, remaining = M248.cleanup_check(before)
        full_ok = bool(
            s1["selected_correct"] and s1["safe"] and s1["clicked"] and menu_open and
            target is not None and s2.get("selected_correct") and s2.get("safe") and s2.get("clicked") and
            dialog_appeared and restored and cleanup_ok
        )
        row = {
            "trial": ti + 1, "notepad_title": title, "notepad_class": cls,
            "new_pids": sorted(new_pids), "killed_pids": killed, "remaining_pids": remaining,
            "base_n_cands": len(base_cands), "base_n_menuitem": base_n_menu,
            "base_n_uia_full": len(base_uia), "base_obs_ms": round(base_obs_ms, 2),
            "step1_open_menu": s1, "pd1": None if pd1 is None else round(pd1, 4),
            "n_menu_after_open": n_menu1, "menu_open": menu_open,
            "goto_item": None if target is None else {
                "text": target_text, "rect": target.get("rect"),
                "class_name": target.get("class_name"),
                "control_type": target.get("control_type"),
                "enabled": target.get("enabled")},
            "step2_click_goto": s2, "pd2": None if pd2 is None else round(pd2, 4),
            "uia_diff_after_click": diff_click, "dialog_appeared": dialog_appeared,
            "esc_attempts": esc_attempts, "uia_diff_esc": diff_rest,
            "pd_esc_restore": None if pd_restore is None else round(pd_restore, 4),
            "restored_esc": restored_esc,
            "cancel_fallback": cancel_fallback, "step3_cancel": s3,
            "uia_diff_cancel": diff_cancel,
            "pd_cancel_restore": None if pd_cancel is None else round(pd_cancel, 4),
            "restored_cancel": restored_cancel,
            "restored": restored, "cleanup_ok": cleanup_ok,
            "full_success": full_ok, "trial_seconds": round(time.time() - t_tr, 2),
        }
        trials.append(row)
        print(f"[{ti+1}/3] s1={s1['model_top1_text']!r} open={menu_open} pd1={row['pd1']} | "
              f"target={target_text!r} s2={s2.get('model_top1_text')!r} clicked={s2.get('clicked')} "
              f"pd2={row['pd2']} uia_added={diff_click['n_added']} dialog={dialog_appeared} | "
              f"esc={esc_attempts} restored_esc={restored_esc} esc_add/rem={diff_rest['n_added']}/{diff_rest['n_removed']} "
              f"pd_esc={row['pd_esc_restore']} | fallback={cancel_fallback} cancel={s3.get('model_top1_text')!r}"
              f"/{s3.get('clicked')} restored_cancel={restored_cancel} pd_cancel={row['pd_cancel_restore']} | "
              f"cleanup={cleanup_ok} remaining={remaining} OK={full_ok}", flush=True)
        if not cleanup_ok:
            print("[abort] cleanup failed for launched notepad", flush=True)
            aborted = True
            break

    n = len(trials)
    succ = sum(1 for t in trials if t.get("full_success"))
    clean = sum(1 for t in trials if t.get("cleanup_ok"))
    esc_ok = sum(1 for t in trials if t.get("restored_esc"))
    cancel_fb = sum(1 for t in trials if t.get("cancel_fallback"))
    if clean != n or succ < n:
        verdict = "fail"
    elif esc_ok == n:
        verdict = "strong"
    else:
        verdict = "partial"
    res = {
        "status": "ok" if not aborted else "aborted",
        "meta": {
            "n_trials": n, "first_menu": FIRST_MENU, "dialog_item": DIALOG_ITEM,
            "pixel_change_threshold": PIX_CHANGE, "pixel_restore_threshold": PIX_RESTORE,
            "model_params": 7745, "seconds": round(time.time() - t_all, 1),
            "note": "M321 fresh notepad per trial; UIA-only candidate pool; 编辑->转到 navigation dialog; "
                    "full main-window UIA desc diff for dialog detection/restore; unconditional Esc max 2; "
                    "safe 取消 button fallback if Esc fails; restore requires UIA 0 added/removed and pd<0.05; "
                    "terminate only new pid; no text input/no Go/no save/no file write; 0 collection",
        },
        "summary": {
            "n": n, "full_success": succ, "cleanup_ok": clean,
            "esc_restored": esc_ok, "cancel_fallback_used": cancel_fb,
            "verdict": verdict,
            "strong_esc_3_of_3": bool(esc_ok == 3 and succ == 3 and clean == n),
            "partial_cancel_3_of_3": bool(esc_ok < 3 and succ == 3 and clean == n),
            "fail": bool(succ < 3 or clean != n),
        },
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
