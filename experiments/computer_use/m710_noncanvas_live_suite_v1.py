"""M710: consolidated non-canvas live closed-loop task suite v1: 5 validated tasks
x 3 trials each with frozen M220 7.7k UIA ranker + generic feedback. 0 training,
desktop live. Prereg: results/paper/M710_PREREG.md.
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

OUT = ROOT / "results/computer_use/m710_noncanvas_live_suite.json"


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
        ("notepadpp_replace_all_reversible", "Notepad++ Replace All M706_OLD->M706_NEW disk verify + reverse restore",
         M706.live_npp),
        ("vlc_preferences_cancel_strict_restore", "VLC Ctrl+P Preferences Cancel via M220 -> closed + strict restore",
         M708.live_vlc_prefs_cancel),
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
           "meta": {"note": "M710 consolidated non-canvas live closed-loop task suite v1: 5 validated tasks x 3 "
                            "trials each with frozen M220 7,745-param UIA ranker + generic UIA/pixel/file/window "
                            "feedback: Notepad++ Replace All reversible; VLC Preferences cancel strict restore; "
                            "Firefox about:preferences search restore; Firefox about:addons search restore; VS Code "
                            "Save As cancel strict restore (baseline stabilized); 0 train/0 collect; desktop live; "
                            "own processes/temp profiles/scratch cleaned",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 956,
                    "model_load_seconds": model_load_sec,
                    "tasks_meta": meta_tasks,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": results, "summary": summary,
           "tasks_with_at_least_2_of_3_success": ok_tasks,
           "total_trials_success": total_ok,
           "total_trials": total_trials,
           "verdict": "710-ok" if ok_tasks >= 4 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_tasks={ok_tasks}/5 total={total_ok}/{total_trials} "
          f"elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
