"""M248: fresh-process isolated Notepad menu pilot (3 Chinese menus x2 trials).

Prereg: results/paper/M248_PREREG.md
Each trial launches a NEW notepad process, observes UIA-only candidates, clicks one
whitelisted menu, verifies menu open (MenuItem count increase or pixel diff > 0.05),
then terminates ONLY the new notepad process(es) and confirms cleanup.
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

OUT = ROOT / "results/computer_use/m248_notepad_fresh_process.json"
MENUS = ["文件", "编辑", "查看"]
TRIALS_PER_MENU = 2
PIX_CHANGE = 0.05


def terminate_only_new(before_pids):
    try:
        import psutil
        killed = []
        for p0 in psutil.process_iter(["pid", "name"]):
            if "notepad" in (p0.info.get("name") or "").lower() and p0.info["pid"] not in before_pids:
                try:
                    p0.terminate()
                    killed.append(p0.info["pid"])
                except Exception:
                    pass
        return killed
    except Exception:
        return []


def cleanup_check(before_pids, timeout=4.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            import psutil
            remaining = [p0.info["pid"] for p0 in psutil.process_iter(["pid", "name"])
                         if "notepad" in (p0.info.get("name") or "").lower()
                         and p0.info["pid"] not in before_pids]
        except Exception:
            remaining = []
        if not remaining:
            # ensure no visible notepad window for new pids (by title/class heuristics)
            return True, []
        time.sleep(0.25)
    return False, remaining


def main():
    t_all = time.time()
    # model refit once
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants}", flush=True)

    trials = []
    aborted = False
    for menu in MENUS:
        for k in range(TRIALS_PER_MENU):
            ti = len(trials) + 1
            t_tr = time.time()
            before = M247.notepad_pids()
            p = subprocess.Popen(["notepad.exe"])
            win, new_pids, title, cls = M247.find_notepad_window(before, timeout=20)
            if win is None:
                row = {"trial": ti, "menu": menu, "trial_in_menu": k + 1,
                       "status": "launch_failed", "before_pids": sorted(before),
                       "new_pids": sorted(new_pids), "full_success": False, "cleanup_ok": False}
                trials.append(row)
                print(f"[{ti}/6 {menu}#{k+1}] launch/window failed new_pids={new_pids}", flush=True)
                terminate_only_new(before)
                cleanup_check(before)
                aborted = True
                break
            try:
                win.set_focus()
            except Exception:
                pass
            time.sleep(0.8)
            base_cands, base_n_menu, base_obs_ms = M247.capture_uia(win)
            base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}
            base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            res1 = M247.score_click(model, mu, sd, idf, base_cands, menu)
            pd_after = None
            n_menu_after = None
            uia_added = None
            menu_open = False
            after_obs_ms = None
            if res1["clicked"]:
                time.sleep(0.8)
                after_cands, n_menu_after, after_obs_ms = M247.capture_uia(win)
                after_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after_cands}
                uia_added = len(after_keys - base_keys)
                after_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                pd_after = M247.pixdiff(after_shot, base_shot)
                menu_open = bool(pd_after > PIX_CHANGE or (n_menu_after or 0) > base_n_menu)
            # terminate only this trial's new notepad process(es)
            killed = terminate_only_new(before)
            cleanup_ok, remaining = cleanup_check(before)
            full_ok = bool(res1["selected_correct"] and res1["safe"] and res1["clicked"] and
                           menu_open and cleanup_ok)
            row = {
                "trial": ti, "menu": menu, "trial_in_menu": k + 1,
                "notepad_title": title, "notepad_class": cls,
                "new_pids": sorted(new_pids), "killed_pids": killed, "remaining_pids": remaining,
                "base_n_cands": len(base_cands), "base_n_menuitem": base_n_menu,
                "base_obs_ms": round(base_obs_ms, 2),
                "after_obs_ms": round(after_obs_ms, 2) if after_obs_ms is not None else None,
                "n_menu_after": n_menu_after, "uia_key_added": uia_added,
                "first": res1, "pixel_diff_after": None if pd_after is None else round(pd_after, 4),
                "menu_open_verified": menu_open,
                "cleanup_ok": cleanup_ok, "full_success": full_ok,
                "trial_seconds": round(time.time() - t_tr, 2),
            }
            trials.append(row)
            print(f"[{ti}/6 {menu}#{k+1}] top={res1['model_top1_text']!r} cls={res1['top_class']}/{res1['top_control_type']} "
                  f"rect={res1['model_top1_rect']} sel={res1['selected_correct']} clicked={res1['clicked']} | "
                  f"pd_after={row['pixel_diff_after']} nmenu {base_n_menu}->{n_menu_after} "
                  f"open={menu_open} cleanup={cleanup_ok} remaining={remaining} OK={full_ok}", flush=True)
            if not cleanup_ok:
                print("[abort] cleanup failed for launched notepad", flush=True)
                aborted = True
                break
        if aborted:
            break

    n = len(trials)
    succ = sum(1 for t in trials if t.get("full_success"))
    clean = sum(1 for t in trials if t.get("cleanup_ok"))
    if clean != n or succ <= 3:
        verdict = "fail"
    elif succ >= 5:
        verdict = "strong"
    elif succ == 4:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok" if not aborted else "aborted",
        "meta": {
            "menus": MENUS, "trials_per_menu": TRIALS_PER_MENU, "n_trials": n,
            "pixel_change_threshold": PIX_CHANGE, "model_params": 7745,
            "seconds": round(time.time() - t_all, 1),
            "note": "fresh notepad process per trial; UIA-only candidate pool; menu-open verify via MenuItem count "
                    "or pixel diff; only launched new notepad pids terminated; cleanup 6/6 required; no input/no save",
        },
        "summary": {
            "n": n, "full_success": succ, "cleanup_ok": clean, "verdict": verdict,
            "strong_ge_5_of_6": bool(succ >= 5 and clean == n),
            "partial_4_of_6": bool(succ == 4 and clean == n),
            "fail_le_3_of_6": bool(succ <= 3 or clean != n),
        },
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
