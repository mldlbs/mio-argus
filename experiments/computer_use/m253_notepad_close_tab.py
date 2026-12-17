"""M253: fresh-process Notepad reversible new-tab create then close via menu items.

Prereg: results/paper/M253_PREREG.md
Per trial: open 文件 -> 新建标签页 (+1 TabItem) -> reopen 文件 -> 关闭选项卡 (-1 back to baseline)
-> terminate only launched new pid; no input/no save. UIA-only candidate pool.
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

OUT = ROOT / "results/computer_use/m253_notepad_close_tab.json"
N_TRIALS = 3
PIX_CHANGE = 0.05
CLOSE_ITEM_EXACT = "关闭选项卡"


def count_type(cands, ct):
    return sum(1 for a in cands if (a.get("control_type") or "") == ct)


def find_new_item(cands):
    for a in cands:
        if (a.get("control_type") or "") != "MenuItem":
            continue
        t = (a.get("text") or "").strip()
        if t.startswith("新建标签") and bool(a.get("enabled", True)):
            return a
    return None


def find_close_item(cands):
    for a in cands:
        if (a.get("control_type") or "") != "MenuItem":
            continue
        t = (a.get("text") or "").strip()
        if t == CLOSE_ITEM_EXACT and bool(a.get("enabled", True)):
            return a
    return None


def step_menu_click(model, mu, sd, idf, cands, text):
    return M251.score_click_target(model, mu, sd, idf, cands, text, "menuitem")


def capture(win):
    cands, nmenu, obs_ms = M247.capture_uia(win)
    shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
    return cands, nmenu, shot, obs_ms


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
        base_cands, base_n_menu, base_shot, base_obs_ms = capture(win)
        base_n_tab = count_type(base_cands, "TabItem")
        base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}

        # Step1 open 文件
        s1 = step_menu_click(model, mu, sd, idf, base_cands, "文件")
        after1 = []
        n_menu1 = None
        pd1 = None
        menu1_open = False
        if s1["clicked"]:
            time.sleep(0.8)
            after1, n_menu1, shot1, _ = capture(win)
            pd1 = M247.pixdiff(shot1, base_shot)
            menu1_open = bool(pd1 > PIX_CHANGE or (n_menu1 or 0) > base_n_menu)
        new_item = find_new_item(after1) if menu1_open else None
        new_text = None if new_item is None else (new_item.get("text") or "").strip()

        # Step2 click 新建标签*
        s2 = {"instruction": None, "selected_correct": False, "safe": False, "clicked": False}
        after2 = []
        n_tab_after2 = None
        pd2 = None
        tab_created = False
        if new_item is not None:
            s2 = step_menu_click(model, mu, sd, idf, after1, new_text)
            if s2["clicked"]:
                time.sleep(1.0)
                after2, _, shot2, _ = capture(win)
                n_tab_after2 = count_type(after2, "TabItem")
                pd2 = M247.pixdiff(shot2, base_shot)
                tab_created = bool(n_tab_after2 == base_n_tab + 1)

        # Step3 reopen 文件
        s3 = {"instruction": None, "selected_correct": False, "safe": False, "clicked": False}
        after3 = []
        n_menu3 = None
        pd3 = None
        menu3_open = False
        if tab_created and after2:
            s3 = step_menu_click(model, mu, sd, idf, after2, "文件")
            if s3["clicked"]:
                time.sleep(0.8)
                after3, n_menu3, shot3, _ = capture(win)
                pd3 = M247.pixdiff(shot3, base_shot)
                menu3_open = bool(pd3 > PIX_CHANGE or (n_menu3 or 0) > base_n_menu)
        close_item = find_close_item(after3) if menu3_open else None
        close_text = None if close_item is None else (close_item.get("text") or "").strip()

        # Step4 click 关闭选项卡
        s4 = {"instruction": None, "selected_correct": False, "safe": False, "clicked": False}
        after4 = []
        n_tab_after4 = None
        pd4 = None
        tab_restored = False
        if close_item is not None:
            s4 = step_menu_click(model, mu, sd, idf, after3, close_text)
            if s4["clicked"]:
                time.sleep(1.0)
                after4, _, shot4, _ = capture(win)
                n_tab_after4 = count_type(after4, "TabItem")
                pd4 = M247.pixdiff(shot4, base_shot)
                tab_restored = bool(n_tab_after4 == base_n_tab)

        killed = M248.terminate_only_new(before)
        cleanup_ok, remaining = M248.cleanup_check(before)
        full_ok = bool(
            s1["selected_correct"] and s1["safe"] and s1["clicked"] and menu1_open and
            new_item is not None and s2.get("selected_correct") and s2.get("safe") and s2.get("clicked") and tab_created and
            s3.get("selected_correct") and s3.get("safe") and s3.get("clicked") and menu3_open and
            close_item is not None and s4.get("selected_correct") and s4.get("safe") and s4.get("clicked") and
            tab_restored and cleanup_ok
        )
        row = {
            "trial": ti + 1, "notepad_title": title, "notepad_class": cls,
            "new_pids": sorted(new_pids), "killed_pids": killed, "remaining_pids": remaining,
            "base_n_cands": len(base_cands), "base_n_menuitem": base_n_menu,
            "base_n_tabitem": base_n_tab, "base_obs_ms": round(base_obs_ms, 2),
            "step1_open_file": s1, "pd1": None if pd1 is None else round(pd1, 4),
            "n_menu1": n_menu1, "menu1_open": menu1_open,
            "new_item_text": new_text,
            "new_item": None if new_item is None else {"rect": new_item.get("rect"), "class": new_item.get("class_name"),
                                                      "control_type": new_item.get("control_type"),
                                                      "enabled": new_item.get("enabled")},
            "step2_click_new": s2, "n_tab_after2": n_tab_after2, "tab_created": tab_created,
            "pd2": None if pd2 is None else round(pd2, 4),
            "step3_reopen_file": s3, "pd3": None if pd3 is None else round(pd3, 4),
            "n_menu3": n_menu3, "menu3_open": menu3_open,
            "close_item_text": close_text,
            "close_item": None if close_item is None else {"rect": close_item.get("rect"),
                                                           "class": close_item.get("class_name"),
                                                           "control_type": close_item.get("control_type"),
                                                           "enabled": close_item.get("enabled")},
            "step4_click_close": s4, "n_tab_after4": n_tab_after4, "tab_restored": tab_restored,
            "pd4": None if pd4 is None else round(pd4, 4),
            "cleanup_ok": cleanup_ok, "full_success": full_ok,
            "trial_seconds": round(time.time() - t_tr, 2),
        }
        trials.append(row)
        print(f"[{ti+1}/3] base_tab={base_n_tab} | s1={s1['model_top1_text']!r} open={menu1_open} pd1={row['pd1']} | "
              f"new={new_text!r} s2={s2.get('model_top1_text')!r} tab2={n_tab_after2} created={tab_created} | "
              f"s3={s3.get('model_top1_text')!r} open3={menu3_open} | close={close_text!r} "
              f"s4={s4.get('model_top1_text')!r} tab4={n_tab_after4} restored={tab_restored} | "
              f"cleanup={cleanup_ok} remaining={remaining} OK={full_ok}", flush=True)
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
            "n_trials": n, "first_menu": "文件", "new_prefix": "新建标签",
            "close_item": CLOSE_ITEM_EXACT, "pixel_change_threshold": PIX_CHANGE,
            "model_params": 7745, "seconds": round(time.time() - t_all, 1),
            "note": "fresh notepad per trial; UIA-only; open 文件 -> new tab item -> reopen 文件 -> 关闭选项卡; "
                    "verify TabItem +1 then back to baseline; cleanup only launched new pid; no input/no save",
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
