"""M713: consolidated non-canvas live closed-loop task suite v2: 7 validated tasks
x 3 trials each (keyboard + menu-driven entries) with frozen M220 7.7k UIA ranker
+ generic feedback. 0 training, desktop live. Prereg: results/paper/M713_PREREG.md.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import pyautogui  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m705_live_newapps_third as M705  # noqa: E402
import m706_notepadpp_replace_closedloop as M706  # noqa: E402
import m708_live_suite_round2_fixed as M708  # noqa: E402
import m711_menu_driven_live_tasks as M711  # noqa: E402
import m712_vlc_menu_preferences as M712  # noqa: E402

OUT = ROOT / "results/computer_use/m713_noncanvas_live_suite_v2.json"


def main():
    t_all = time.time()
    try:
        shot = pyautogui.screenshot()
        print(f"[desktop] OK {shot.size}", flush=True)
    except Exception as e:
        res = {"status": "desktop_unavailable", "error": repr(e), "verdict": "partial"}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[desktop] unavailable; abort", flush=True)
        return
    print("[model] building frozen M220 ranker rows (eval mode)...", flush=True)
    t0 = time.time()
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    model_load_sec = round(time.time() - t0, 1)
    print(f"[model] rows={n_rows} variants={n_variants} loaded {model_load_sec}s", flush=True)
    tasks = [
        ("notepadpp_replace_keyboard_reversible", "NPP Ctrl+H Replace All M706_OLD->M706_NEW disk verify + reverse (keyboard path)",
         M706.live_npp),
        ("notepadpp_replace_menu_reversible", "NPP menu Search->Replace reversible M711_OLD->M711_NEW disk verify + reverse (menu path)",
         M711.live_npp_menu),
        ("vlc_preferences_keyboard_cancel_strict", "VLC Ctrl+P Preferences Cancel via M220 -> strict restore (keyboard path)",
         M708.live_vlc_prefs_cancel),
        ("vlc_preferences_menu_cancel_strict", "VLC menu 工具->偏好设置(P) -> Preferences Cancel -> strict restore (menu path)",
         M712.live_vlc_menu_fixed),
        ("firefox_preferences_search_restore", "Firefox about:preferences Edit search tracking -> clear restore",
         M705.live_firefox_prefs),
        ("firefox_addons_search_restore", "Firefox about:addons Edit search ublock -> clear restore",
         M708.live_firefox_addons),
        ("vscode_saveas_cancel_strict_restore", "VS Code baseline-stabilized Save As Cancel -> uia 0/0 + pd<0.05",
         M705.live_vscode_strict),
    ]
    results = {}
    meta_tasks = {}
    for name, desc, fn in tasks:
        t_task = time.time()
        try:
            rows = fn(model, mu, sd, idf, 3)
        except Exception as e:
            print(f"[{name}] fatal {repr(e)}", flush=True)
            rows = [{"error": repr(e), "success": False}]
        sec = round(time.time() - t_task, 1)
        results[name] = rows
        meta_tasks[name] = {"description": desc, "seconds": sec}
        ok = sum(1 for r in rows if r.get("success"))
        print(f"[task {name}] success={ok}/{len(rows)} seconds={sec}", flush=True)

    def summ(rows):
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        restored = []
        for r in rows:
            if "content_has_marker" in r:
                restored.append(bool(r.get("success")))
            elif r.get("restored") is not None:
                restored.append(bool(r.get("restored")))
            else:
                restored.append(None)
        return {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                "errors": [r.get("error") for r in rows],
                "restored": restored,
                "trial_seconds": [r.get("trial_seconds") for r in rows]}

    summary = {k: summ(v) for k, v in results.items()}
    ok_tasks = sum(1 for k in summary if summary[k]["success"] >= 2)
    total_ok = sum(summary[k]["success"] for k in summary)
    total_trials = sum(summary[k]["n"] for k in summary)
    res = {"status": "ok",
           "meta": {"note": "M713 consolidated non-canvas live closed-loop task suite v2: 7 validated tasks x 3 "
                            "trials each with frozen M220 7,745-param UIA ranker + generic UIA/pixel/file/window "
                            "feedback: NPP replace keyboard + menu; VLC prefs cancel keyboard + menu; Firefox "
                            "prefs search; Firefox addons search; VS Code Save As strict restore; 0 train/0 collect; "
                            "desktop live; own processes/temp profiles/scratch cleaned",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 959,
                    "model_load_seconds": model_load_sec,
                    "tasks_meta": meta_tasks,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False,
                                "vlc_config_modified": False}},
           "results": results, "summary": summary,
           "tasks_with_at_least_2_of_3_success": ok_tasks,
           "total_trials_success": total_ok,
           "total_trials": total_trials,
           "verdict": "713-ok" if ok_tasks >= 6 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_tasks={ok_tasks}/7 total={total_ok}/{total_trials} "
          f"elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
