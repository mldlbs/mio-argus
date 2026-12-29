"""M707: live non-canvas closed-loop task suite round 2 (VS Code Settings UI
search, Firefox about:addons search, VLC Preferences dialog Cancel strict
restore). Frozen M220 7.7k UIA ranker + generic UIA/pixel/window feedback.
0 training, desktop live, 3 trials/task. Prereg: results/paper/M707_PREREG.md.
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
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402
import m675_noncanvas_explorer_impress_vlc as M675  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402
import m704_live_newapps_fixed as M704  # noqa: E402

OUT = ROOT / "results/computer_use/m707_live_suite_round2.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m707_scratch"
PIX_RESTORE = 0.05
FF_PREFS = '''user_pref("browser.aboutwelcome.enabled", false);
user_pref("browser.aboutwelcome.showOnStartup", false);
user_pref("termsofuse.bypassNotification", true);
user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("startup.homepage_welcome_url", "");
user_pref("startup.homepage_welcome_url.additional", "");
user_pref("startup.homepage_override.mstone", "ignore");
user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);
user_pref("browser.discovery.enabled", false);
user_pref("accessibility.force_disabled", -1);
'''


def uia_edits(h):
    out = []
    try:
        win = M.wrap(h)
        elems = win.descendants(control_type="Edit")
    except Exception:
        elems = []
    for c in elems:
        try:
            t = (c.window_text() or "").strip()
            r = c.rectangle()
            if r.width() < 4 or r.height() < 4:
                continue
            out.append({"text": t, "rect": [int(r.left), int(r.top), int(r.width()), int(r.height())],
                        "control_type": "Edit", "enabled": bool(c.is_enabled())})
        except Exception:
            continue
    return out


def keyset(cands):
    return {(c.get("text"), tuple(c.get("rect") or [])) for c in cands}


def stabilize_full(win, max_polls=20, interval=0.8):
    prev = None
    stable = 0
    cands = []
    for i in range(max_polls):
        cands, _, _ = M247.capture_uia(win)
        keys = frozenset(keyset(cands))
        if prev is not None and keys == prev:
            stable += 1
        else:
            stable = 0
        prev = keys
        if stable >= 2:
            return cands, i + 1, True
        time.sleep(interval)
    return cands, max_polls, False


def stabilize_residual(win, base_keys, max_polls=12, interval=0.8):
    hist = []
    cands = []
    stable = False
    for i in range(max_polls):
        cands, _, _ = M247.capture_uia(win)
        ks = keyset(cands)
        cur = (len(ks - base_keys), len(base_keys - ks), len(cands))
        hist.append(cur)
        if i >= 2 and hist[-1] == hist[-2] == hist[-3]:
            stable = True
            break
        time.sleep(interval)
    return cands, hist, stable


def pick_top_edit(edits, exclude_types=()):
    pref = sorted([c for c in edits if c.get("enabled", True) and c["rect"][2] > 180 and c["rect"][1] < 350],
                  key=lambda c: (c["rect"][1], -c["rect"][2]))
    return pref[0] if pref else None


def live_vscode_settings(model, mu, sd, idf, n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    note = SCRATCH / "m707_note.txt"
    seed = "m707 scratch baseline\n"
    for ti in range(n_trials):
        t_tr = time.time()
        prof = Path(tempfile.mkdtemp(prefix=f"m707_vsc_t{ti+1}_"))
        proc = None
        row = {"trial": ti + 1, "task": "VS Code Ctrl+, Settings UI Edit search 'word wrap' -> UI change -> clear + Ctrl+W restore",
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
            base_cands, bpolls, bstable = stabilize_full(win, 20, 0.8)
            row["base_stable_polls"] = bpolls
            row["base_uia_stable"] = bstable
            row["n_cands_base"] = len(base_cands)
            base_keys = keyset(base_cands)
            base_shot = M673.stable_shot(3.0, 0.003)
            pyautogui.hotkey("ctrl", ",")
            time.sleep(2.0)
            edits = uia_edits(h)
            row["n_edits_settings"] = len(edits)
            row["edits_preview"] = [[e["text"], e["rect"]] for e in edits[:8]]
            search = pick_top_edit(edits)
            row["search_cand"] = None if search is None else {"text": search.get("text"), "rect": search.get("rect")}
            if search is None:
                row["error"] = "settings_search_edit_not_found"
                rows.append(row)
                continue
            s = M.click_text(model, mu, sd, idf, [search], search.get("text") or "search", "edit")
            row["click_step"] = {"clicked": s.get("clicked"), "selected_correct": s.get("selected_correct")}
            if not s.get("clicked"):
                x, y, w, hh = search["rect"]
                pyautogui.click(x + w // 2, y + hh // 2)
                row["click_step"]["fallback_direct"] = True
            time.sleep(0.5)
            M675.clipboard_set("word wrap")
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(1.8)
            after_cands, _, _ = M247.capture_uia(win)
            shot_after = M673.stable_shot(2.5, 0.003)
            after_keys = keyset(after_cands)
            row["n_cands_after"] = len(after_cands)
            row["uia_added"] = len(after_keys - base_keys)
            row["uia_removed"] = len(base_keys - after_keys)
            row["pd_after"] = round(M247.pixdiff(shot_after, base_shot), 5)
            hits = [x.get("text") for x in after_cands
                    if "wrap" in (x.get("text") or "").lower() or "自动换行" in (x.get("text") or "")]
            row["wrap_text_hits"] = hits[:8]
            typed_effect = bool(row["uia_added"] > 0 or len(hits) > 0 or row["pd_after"] > 0.01)
            row["typed_effect"] = typed_effect
            # clear search and close settings tab
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.press("backspace")
            time.sleep(0.8)
            pyautogui.hotkey("ctrl", "w")
            time.sleep(1.0)
            restored_cands, hist, rstable = stabilize_residual(win, base_keys, 12, 0.8)
            restored_keys = keyset(restored_cands)
            shot_restore = M673.stable_shot(3.0, 0.003)
            row["pd_restore"] = round(M247.pixdiff(shot_restore, base_shot), 5)
            row["restore_uia_added"] = len(restored_keys - base_keys)
            row["restore_uia_removed"] = len(base_keys - restored_keys)
            row["restore_added_sample"] = [t for t, _ in list(restored_keys - base_keys)[:8]]
            row["restore_poll_hist"] = hist
            row["restored"] = bool(row["pd_restore"] < PIX_RESTORE and row["restore_uia_removed"] == 0 and
                                   row["restore_uia_added"] <= 2)
            row["success"] = bool(row["foreground_ok"] and s.get("clicked") and typed_effect and row["restored"])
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
              f"edits={row.get('n_edits_settings')} search={row.get('search_cand')} "
              f"hits={len(row.get('wrap_text_hits', []))} pd={row.get('pd_after')} "
              f"pd_r={row.get('pd_restore')} added={row.get('restore_uia_added')} rem={row.get('restore_uia_removed')} "
              f"sample={row.get('restore_added_sample')}", flush=True)
    return rows


def live_firefox_addons(model, mu, sd, idf, n_trials=3):
    rows = []
    for ti in range(n_trials):
        t_tr = time.time()
        base_pids = M673.get_firefox_pids()
        prof = Path(tempfile.mkdtemp(prefix=f"m707_ff_t{ti+1}_"))
        marker = str(prof)
        row = {"trial": ti + 1, "task": "Firefox about:addons Edit search 'ublock' -> UI response -> clear/Esc restore",
               "success": False, "error": None}
        try:
            (prof / "user.js").write_text(FF_PREFS, encoding="utf-8")
            subprocess.Popen([str(M.APPS["firefox"]), "-profile", str(prof), "-no-remote", "about:addons"])
            hwin = None
            t0 = time.time()
            while time.time() - t0 < 35:
                cur = M673.get_firefox_pids() - base_pids
                if cur:
                    for h, t, c in M.enum_visible():
                        if "mozilla" in (c or "").lower() and (t or "").strip():
                            try:
                                _, wp = win32process.GetWindowThreadProcessId(h)
                                if wp in cur:
                                    hwin = (h, t, c)
                                    break
                            except Exception:
                                pass
                if hwin:
                    break
                time.sleep(0.5)
            if hwin is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, t, c = hwin
            row["foreground_ok"] = M703.ensure_fg(h)
            time.sleep(3.0)
            win = M.wrap(h)
            base_cands, _, _ = M247.capture_uia(win)
            base_shot = M673.stable_shot(3.0, 0.003)
            base_keys = keyset(base_cands)
            base_nav = {x.get("text") for x in base_cands if x.get("control_type") == "TabItem"}
            row["n_cands_base"] = len(base_cands)
            edits = uia_edits(h)
            row["n_edits_base"] = len(edits)
            row["edits_preview"] = [[e["text"], e["rect"]] for e in edits[:8]]
            search = pick_top_edit(edits)
            row["search_cand"] = None if search is None else {"text": search.get("text"), "rect": search.get("rect")}
            if search is None:
                row["error"] = "addons_search_edit_not_found"
                rows.append(row)
                continue
            if not row["foreground_ok"]:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            s = M.click_text(model, mu, sd, idf, [search], search.get("text") or "search", "edit")
            row["click_step"] = {"clicked": s.get("clicked"), "selected_correct": s.get("selected_correct")}
            if not s.get("clicked"):
                x, y, w, hh = search["rect"]
                pyautogui.click(x + w // 2, y + hh // 2)
                row["click_step"]["fallback_direct"] = True
            time.sleep(0.5)
            M675.clipboard_set("ublock")
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(2.0)
            after_cands, _, _ = M247.capture_uia(win)
            shot_after = M673.stable_shot(2.5, 0.003)
            after_keys = keyset(after_cands)
            row["n_cands_after"] = len(after_cands)
            row["uia_added"] = len(after_keys - base_keys)
            row["uia_removed"] = len(base_keys - after_keys)
            row["pd_after"] = round(M247.pixdiff(shot_after, base_shot), 5)
            hits = [x.get("text") for x in after_cands
                    if "ublock" in (x.get("text") or "").lower() or "未找到" in (x.get("text") or "") or
                    "no results" in (x.get("text") or "").lower()]
            row["addon_text_hits"] = hits[:8]
            typed_effect = bool(row["uia_added"] > 0 or len(hits) > 0 or row["pd_after"] > 0.01)
            row["typed_effect"] = typed_effect
            # clear search and restore
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.press("backspace")
            time.sleep(0.8)
            pyautogui.press("esc")
            time.sleep(1.0)
            restored_cands, _, _ = M247.capture_uia(win)
            shot_restore = M673.stable_shot(2.5, 0.003)
            row["pd_restore"] = round(M247.pixdiff(shot_restore, base_shot), 5)
            rk = keyset(restored_cands)
            row["restore_uia_added"] = len(rk - base_keys)
            row["restore_uia_removed"] = len(base_keys - rk)
            row["restore_added_sample"] = [t for t, _ in list(rk - base_keys)[:8]]
            rest_nav = {x.get("text") for x in restored_cands if x.get("control_type") == "TabItem"}
            row["nav_unchanged"] = base_nav == rest_nav
            row["restored"] = bool(row["pd_restore"] < PIX_RESTORE and row["restore_uia_removed"] == 0 and
                                   row["nav_unchanged"] and row["restore_uia_added"] <= 2)
            row["success"] = bool(row["foreground_ok"] and s.get("clicked") and typed_effect and row["restored"])
        except Exception as e:
            row["error"] = repr(e)
        finally:
            try:
                M673.kill_pids(M673.get_firefox_pids() - base_pids, marker=marker)
            except Exception:
                pass
            shutil.rmtree(prof, ignore_errors=True)
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[ff-addons trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"edits={row.get('n_edits_base')} search={row.get('search_cand')} hits={row.get('addon_text_hits')} "
              f"pd={row.get('pd_after')} pd_r={row.get('pd_restore')} added={row.get('restore_uia_added')} "
              f"rem={row.get('restore_uia_removed')} nav={row.get('nav_unchanged')}", flush=True)
    return rows


def live_vlc_prefs_cancel(model, mu, sd, idf, n_trials=3):
    rows = []
    for ti in range(n_trials):
        t_tr = time.time()
        proc = None
        row = {"trial": ti + 1, "task": "VLC Ctrl+P Preferences dialog -> Cancel via M220 ranker -> strict restore (no config change)",
               "success": False, "error": None}
        try:
            proc = subprocess.Popen([str(M.APPS["vlc"]), "--no-video", "--no-playlist-autostart"])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=20)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h = hwnd[0]
            row["foreground_ok"] = M703.ensure_fg(h)
            time.sleep(1.0)
            win = M.wrap(h)
            base_cands, _, _ = M247.capture_uia(win)
            base_keys = keyset(base_cands)
            base_shot = M673.stable_shot(3.0, 0.003)
            row["n_cands_base"] = len(base_cands)
            pyautogui.hotkey("ctrl", "p")
            time.sleep(1.5)
            dlg = None
            for dh, dt, dc in M.hwnds_for(proc.pid):
                if dh != h and win32gui.IsWindowVisible(dh):
                    dlg = (dh, dt, dc)
                    break
            if dlg is None:
                for dh, dt, dc in M.enum_visible():
                    if dh != h and win32gui.IsWindowVisible(dh) and ("首选项" in (dt or "") or "Preferences" in (dt or "")):
                        dlg = (dh, dt, dc)
                        break
            row["dialog"] = None if dlg is None else {"title": dlg[1], "class": dlg[2]}
            if dlg is None:
                row["error"] = "prefs_dialog_not_found"
                rows.append(row)
                continue
            dh, dt, dc = dlg
            dcands, _, _ = M247.capture_uia(M.wrap(dh))
            row["dialog_n_cands"] = len(dcands)
            c_c = M.find_cand(dcands, ["取消", "Cancel", "关闭", "Close"], {"Button"})
            row["cancel_cand"] = None if c_c is None else {"text": c_c.get("text"), "rect": c_c.get("rect")}
            if c_c is None:
                row["error"] = "cancel_button_not_found"
                rows.append(row)
                continue
            s = M.click_text(model, mu, sd, idf, dcands, c_c.get("text"), "button")
            row["step_cancel"] = {"clicked": s.get("clicked"), "selected_correct": s.get("selected_correct")}
            if not s.get("clicked"):
                x, y, w, hh = c_c["rect"]
                pyautogui.click(x + w // 2, y + hh // 2)
                row["step_cancel"]["fallback_direct"] = True
            time.sleep(1.2)
            still = bool(win32gui.IsWindow(dh) and win32gui.IsWindowVisible(dh))
            row["dialog_closed"] = not still
            after_cands, _, _ = M247.capture_uia(win)
            shot_restore = M673.stable_shot(3.0, 0.003)
            row["pd_restore"] = round(M247.pixdiff(shot_restore, base_shot), 5)
            ak = keyset(after_cands)
            row["uia_added"] = len(ak - base_keys)
            row["uia_removed"] = len(base_keys - ak)
            row["added_sample"] = [t for t, _ in list(ak - base_keys)[:8]]
            row["restored"] = bool((not still) and row["pd_restore"] < PIX_RESTORE and
                                   row["uia_removed"] == 0 and row["uia_added"] <= 2)
            row["success"] = bool(s.get("clicked") and row["restored"])
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                M.kill_tree(proc.pid)
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[vlc-prefs trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"dlg={row.get('dialog')} n_cands={row.get('dialog_n_cands')} cancel={row.get('cancel_cand')} "
              f"click={row.get('step_cancel')} closed={row.get('dialog_closed')} "
              f"pd={row.get('pd_restore')} uia=({row.get('uia_added')},{row.get('uia_removed')}) "
              f"sample={row.get('added_sample')}", flush=True)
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
    results = {}
    for name, fn in (("vscode_settings_search", live_vscode_settings),
                     ("firefox_addons_search", live_firefox_addons),
                     ("vlc_prefs_cancel", live_vlc_prefs_cancel)):
        try:
            results[name] = fn(model, mu, sd, idf, 3)
        except Exception as e:
            print(f"[{name}] fatal {repr(e)}", flush=True)
            results[name] = [{"error": repr(e), "success": False}]

    def summ(rows):
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        return {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                "errors": [r.get("error") for r in rows],
                "restored": [r.get("restored") for r in rows]}

    summary = {k: summ(v) for k, v in results.items()}
    ok_tasks = sum(1 for k in results if summary[k]["success"] >= 2)
    res = {"status": "ok",
           "meta": {"note": "M707 live non-canvas suite round 2: VS Code Ctrl+, Settings UI Edit search 'word wrap' -> "
                            "UI change -> clear + Ctrl+W close settings restore; Firefox about:addons Edit search "
                            "'ublock' -> UI response -> clear/Esc restore; VLC Ctrl+P Preferences dialog Cancel via "
                            "frozen M220 7,745-param ranker -> strict restore (Cancel only, user config not modified); "
                            "0 train; own processes/temp profiles cleaned",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 953,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": results, "summary": summary,
           "tasks_with_at_least_2_of_3_success": ok_tasks,
           "verdict": "707-ok" if ok_tasks >= 2 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_tasks={ok_tasks}/3 elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
