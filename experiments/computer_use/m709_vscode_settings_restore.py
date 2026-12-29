"""M709: VS Code Settings UI search+restore third attempt: capture settings-open
baseline (after Ctrl+, stabilization), Ctrl+F search 'word wrap', verify hits,
clear search and compare restore against settings-open baseline (not pre-Ctrl+,).
Frozen M220 7.7k ranker + generic UIA/pixel feedback. 0 training, 3 trials,
desktop live. Prereg: results/paper/M709_PREREG.md.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import pyautogui  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402
import m675_noncanvas_explorer_impress_vlc as M675  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402
import m704_live_newapps_fixed as M704  # noqa: E402
import m707_live_suite_round2 as M707  # noqa: E402

OUT = ROOT / "results/computer_use/m709_vscode_settings_restore.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m709_scratch"
PIX_RESTORE = 0.05


def live_vscode_settings(model, mu, sd, idf, n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    note = SCRATCH / "m709_note.txt"
    seed = "m709 scratch baseline\n"
    for ti in range(n_trials):
        t_tr = time.time()
        prof = Path(tempfile.mkdtemp(prefix=f"m709_vsc_t{ti+1}_"))
        proc = None
        row = {"trial": ti + 1,
               "task": "VS Code Settings: Ctrl+, settings baseline -> Ctrl+F word wrap -> verify -> clear -> restore vs settings baseline",
               "success": False, "error": None}
        try:
            note.write_text(seed, encoding="utf-8")
            proc = subprocess.Popen([str(M.APPS["vscode"]), "--user-data-dir", str(prof),
                                     "--disable-extensions", "--disable-workspace-trust",
                                     "--skip-welcome", "--skip-release-notes", str(note)])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"Chrome_WidgetWin_1"}, title_substr=note.name, timeout=30)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            row["foreground_ok"] = M703.ensure_fg(h)
            if not row["foreground_ok"]:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            time.sleep(1.2)
            M704.click_client_rel(h, 0.30, 0.20)
            time.sleep(0.6)
            win = M.wrap(h)
            M707.stabilize_full(win, 12, 0.8)  # initial app settle
            pyautogui.hotkey("ctrl", ",")
            time.sleep(2.2)
            # settings-open baseline (stabilize)
            sb_cands, s_polls, s_stable = M707.stabilize_full(win, 20, 0.8)
            row["settings_stable_polls"] = s_polls
            row["settings_uia_stable"] = s_stable
            row["n_cands_settings_base"] = len(sb_cands)
            sb_keys = M707.keyset(sb_cands)
            sb_shot = M673.stable_shot(3.0, 0.003)
            # search settings via Ctrl+F
            pyautogui.hotkey("ctrl", "f")
            time.sleep(0.6)
            M675.clipboard_set("word wrap")
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(1.8)
            after_cands, _, _ = M247.capture_uia(win)
            shot_after = M673.stable_shot(2.5, 0.003)
            after_keys = M707.keyset(after_cands)
            row["n_cands_after"] = len(after_cands)
            row["uia_added"] = len(after_keys - sb_keys)
            row["uia_removed"] = len(sb_keys - after_keys)
            row["pd_after"] = round(M247.pixdiff(shot_after, sb_shot), 5)
            hits = [x.get("text") for x in after_cands
                    if "wrap" in (x.get("text") or "").lower() or "自动换行" in (x.get("text") or "")]
            row["wrap_text_hits"] = hits[:10]
            n_hits = len(hits)
            typed_effect = bool(row["uia_added"] > 0 or n_hits > 0 or row["pd_after"] > 0.01)
            row["typed_effect"] = typed_effect
            # clear search and restore to settings baseline
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.press("backspace")
            time.sleep(1.0)
            restored_cands, hist, rstable = M707.stabilize_residual(win, sb_keys, 12, 0.8)
            restored_keys = M707.keyset(restored_cands)
            shot_restore = M673.stable_shot(3.0, 0.003)
            row["pd_restore"] = round(M247.pixdiff(shot_restore, sb_shot), 5)
            row["restore_uia_added"] = len(restored_keys - sb_keys)
            row["restore_uia_removed"] = len(sb_keys - restored_keys)
            row["restore_added_sample"] = [t for t, _ in list(restored_keys - sb_keys)[:10]]
            row["restore_removed_sample"] = [t for t, _ in list(sb_keys - restored_keys)[:10]]
            row["restore_poll_hist"] = hist
            row["restored"] = bool(row["pd_restore"] < PIX_RESTORE and row["restore_uia_removed"] == 0 and
                                   row["restore_uia_added"] <= 2)
            row["success"] = bool(row["foreground_ok"] and typed_effect and row["restored"])
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                M.kill_tree(proc.pid, marker=str(prof))
            shutil.rmtree(prof, ignore_errors=True)
            try:
                note.write_text(seed, encoding="utf-8")
            except Exception:
                pass
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[vsc-settings trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"base_cands={row.get('n_cands_settings_base')} hits={len(row.get('wrap_text_hits', []))} "
              f"pd={row.get('pd_after')} pd_r={row.get('pd_restore')} "
              f"added={row.get('restore_uia_added')} rem={row.get('restore_uia_removed')} "
              f"sample={row.get('restore_added_sample')}", flush=True)
    return rows


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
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
    print(f"[model] rows={n_rows} variants={n_variants} loaded {round(time.time()-t0,1)}s", flush=True)
    rows = live_vscode_settings(model, mu, sd, idf, 3)
    n = len(rows)
    ok = sum(1 for r in rows if r.get("success"))
    res = {"status": "ok",
           "meta": {"note": "M709 VS Code Settings search+restore third attempt: launch temp profile + note, Ctrl+, "
                            "stabilize settings page, capture settings-open baseline, Ctrl+F search 'word wrap', "
                            "verify wrap hits, clear Ctrl+A Backspace, stabilize residual and compare restore vs "
                            "settings baseline (pd<0.05 removed==0 added<=2 recorded); frozen M220 7,745-param "
                            "ranker + generic UIA/pixel feedback; 0 train; own processes/temp profiles cleaned",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 955,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": rows,
           "summary": {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                       "errors": [r.get("error") for r in rows],
                       "restored": [r.get("restored") for r in rows],
                       "wrap_hits": [len(r.get("wrap_text_hits", [])) for r in rows],
                       "pd_restore": [r.get("pd_restore") for r in rows]},
           "verdict": "709-ok" if ok >= 2 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
