"""M251: fresh-process Notepad 2-step menu item action: 文件 menu -> 新建标签* item -> TabItem count increases.

Prereg: results/paper/M251_PREREG.md
3 trials; fresh notepad each trial; UIA-only; verify menu open, find target item by UIA,
score/click target, verify TabItem count increase, terminate only new pid.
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
import m236_dialog_scoped_close as M36  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m248_notepad_fresh_process as M248  # noqa: E402

OUT = ROOT / "results/computer_use/m251_notepad_new_tab.json"
N_TRIALS = 3
PIX_CHANGE = 0.05


def count_type(cands, ct):
    return sum(1 for a in cands if (a.get("control_type") or "") == ct)


def find_target_item(cands):
    out = []
    for a in cands:
        if (a.get("control_type") or "") != "MenuItem":
            continue
        t = (a.get("text") or "").strip()
        if t.startswith("新建标签") and bool(a.get("enabled", True)):
            out.append(a)
    # prefer exact 5-char label 新建标签页 if present, else first
    for a in out:
        if (a.get("text") or "").strip() == "新建标签页":
            return a, out
    return (out[0] if out else None), out


def score_click_target(model, mu, sd, idf, cands, text, role_word="menuitem"):
    instr = f"Click the '{text}' {role_word}"
    target = M20.clean_text(text).lower()
    t0 = time.perf_counter()
    bi, li, ph = M20.score(model, mu, sd, idf, cands, instr)
    score_ms = (time.perf_counter() - t0) * 1000.0
    top = cands[bi]
    lex = cands[li]
    txt = (top.get("text") or "").strip()
    clean = M36.norm_btn_text(txt)
    r = top.get("rect") or [0, 0, 0, 0]
    cx = float(r[0]) + float(r[2]) / 2.0
    cy = float(r[1]) + float(r[3]) / 2.0
    sel = (clean == target)
    safe = (clean == target) and bool(top.get("enabled", True)) and (0 <= cx < 2560 and 0 <= cy < 1440)
    clicked = False
    if safe:
        pyautogui.moveTo(cx, cy, duration=0.05)
        pyautogui.click(cx, cy)
        clicked = True
    return {"instruction": instr, "n_cands": len(cands), "model_top1_text": txt,
            "model_top1_rect": r, "top_enabled": top.get("enabled"),
            "top_class": top.get("class_name"), "top_control_type": top.get("control_type"),
            "click_point": [round(cx, 1), round(cy, 1)], "score_ms": round(score_ms, 2),
            "selected_correct": sel, "safe": safe, "clicked": clicked,
            "lexical2_top1_text": (lex.get("text") or "").strip()}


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
            trials.append({"trial": ti + 1, "status": "launch_failed", "cleanup_ok": False, "full_success": False})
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
        base_n_tab = count_type(base_cands, "TabItem")
        base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}
        base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
        # Step1 open 文件 menu
        step1 = score_click_target(model, mu, sd, idf, base_cands, "文件", "menuitem")
        pd1 = None
        n_menu1 = None
        after1_cands = []
        menu_open = False
        if step1["clicked"]:
            time.sleep(0.8)
            after1_cands, n_menu1, _ = M247.capture_uia(win)
            after1_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after1_cands}
            shot1 = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            pd1 = M247.pixdiff(shot1, base_shot)
            menu_open = bool(pd1 > PIX_CHANGE or (n_menu1 or 0) > base_n_menu)
        target, target_matches = find_target_item(after1_cands)
        step2 = {"instruction": None, "selected_correct": False, "safe": False, "clicked": False}
        n_tab_after = None
        pd2 = None
        if target is not None and menu_open:
            target_text = (target.get("text") or "").strip()
            step2 = score_click_target(model, mu, sd, idf, after1_cands, target_text, "menuitem")
            if step2["clicked"]:
                time.sleep(1.0)
                after2_cands, _, _ = M247.capture_uia(win)
                n_tab_after = count_type(after2_cands, "TabItem")
                shot2 = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                pd2 = M247.pixdiff(shot2, base_shot)
        tab_increased = bool(n_tab_after is not None and n_tab_after > base_n_tab)
        killed = M248.terminate_only_new(before)
        cleanup_ok, remaining = M248.cleanup_check(before)
        full_ok = bool(
            step1["selected_correct"] and step1["safe"] and step1["clicked"] and menu_open and
            target is not None and
            step2.get("selected_correct") and step2.get("safe") and step2.get("clicked") and
            tab_increased and cleanup_ok
        )
        row = {
            "trial": ti + 1, "notepad_title": title, "notepad_class": cls,
            "new_pids": sorted(new_pids), "killed_pids": killed, "remaining_pids": remaining,
            "base_n_cands": len(base_cands), "base_n_menuitem": base_n_menu,
            "base_n_tabitem": base_n_tab, "base_obs_ms": round(base_obs_ms, 2),
            "step1": step1, "pixel_diff_after_step1": None if pd1 is None else round(pd1, 4),
            "n_menuitem_after_step1": n_menu1, "menu_open_verified": menu_open,
            "target_matches": [{"text": a.get("text"), "rect": a.get("rect"),
                                "class_name": a.get("class_name"),
                                "control_type": a.get("control_type"), "enabled": a.get("enabled")}
                               for a in target_matches],
            "target_text": None if target is None else (target.get("text") or "").strip(),
            "step2": step2, "n_tabitem_after": n_tab_after,
            "tab_increased": tab_increased,
            "pixel_diff_after_step2": None if pd2 is None else round(pd2, 4),
            "cleanup_ok": cleanup_ok, "full_success": full_ok,
            "trial_seconds": round(time.time() - t_tr, 2),
        }
        trials.append(row)
        print(f"[{ti+1}/3] s1={step1['model_top1_text']!r} sel={step1['selected_correct']} clicked={step1['clicked']} "
              f"pd1={row['pixel_diff_after_step1']} nmenu {base_n_menu}->{n_menu1} open={menu_open} | "
              f"target={row['target_text']!r} nmatches={len(target_matches)} | s2 top={step2.get('model_top1_text')!r} "
              f"sel={step2.get('selected_correct')} clicked={step2.get('clicked')} tab {base_n_tab}->{n_tab_after} "
              f"pd2={row['pixel_diff_after_step2']} cleanup={cleanup_ok} remaining={remaining} OK={full_ok}", flush=True)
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
            "n_trials": n, "first_menu": "文件", "target_prefix": "新建标签",
            "pixel_change_threshold": PIX_CHANGE, "model_params": 7745,
            "seconds": round(time.time() - t_all, 1),
            "note": "fresh notepad per trial; UIA-only candidates; step1 open 文件 menu; discover target MenuItem "
                    "with text prefix 新建标签; score/click target; verify TabItem count increase; terminate only new pid",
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
