"""M703: non-canvas live closed-loop general GUI tasks on new apps/task families
(LibreOffice Impress save .odp verify, Firefox about:preferences search, VS Code
Save As cancel strict restore with generic UIA stabilization). Frozen M220 7.7k
UIA ranker + generic feedback; 0 training. Desktop live eval, 3 trials/task.
Prereg: results/paper/M703_PREREG.md.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402
import m675_noncanvas_explorer_impress_vlc as M675  # noqa: E402

OUT = ROOT / "results/computer_use/m703_noncanvas_live_newapps.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m703_scratch"
PIX_RESTORE = 0.05


def ensure_fg(h):
    try:
        M.wrap(h).set_focus()
    except Exception:
        pass
    try:
        win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
    except Exception:
        pass
    time.sleep(0.8)
    return win32gui.GetForegroundWindow() == h


def stable_uia(win, interval=0.7, max_polls=10, need_stable=2):
    prev = None
    stable = 0
    hist = []
    for i in range(max_polls):
        cands, _, _ = M247.capture_uia(win)
        keys = frozenset((c.get("text"), tuple(c.get("rect") or [])) for c in cands)
        hist.append(len(cands))
        if prev is not None and keys == prev:
            stable += 1
        else:
            stable = 0
        prev = keys
        if stable >= need_stable:
            return cands, i + 1, True, hist
        time.sleep(interval)
    return cands, max_polls, False, hist


def live_impress(model, mu, sd, idf, n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    for ti in range(n_trials):
        t_tr = time.time()
        prof = Path(tempfile.mkdtemp(prefix=f"m703_lo_imp_t{ti+1}_"))
        out_odp = SCRATCH / f"m703_impress_t{ti+1}.odp"
        proc = None
        row = {"trial": ti + 1, "task": "LO Impress new presentation type M703_OK Ctrl+S save .odp verify content.xml",
               "success": False, "error": None}
        try:
            if out_odp.exists():
                out_odp.unlink()
            uri = "file:///" + str(prof).replace("\\", "/")
            proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}",
                                     "--impress", "--norestore", "--nologo"])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=35)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            row["foreground_ok"] = ensure_fg(h)
            time.sleep(2.0)
            # create text box with F2, click slide area, type marker, exit edit
            pyautogui.press("f2")
            time.sleep(0.5)
            pyautogui.click(int(0.42 * 2560), int(0.45 * 1440))
            time.sleep(0.6)
            M675.clipboard_set("M703_OK")
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.6)
            pyautogui.press("esc")
            time.sleep(0.5)
            # save
            pyautogui.hotkey("ctrl", "s")
            dlg = None
            t0 = time.time()
            while time.time() - t0 < 8.0:
                for dh, dt, dc in M.enum_visible():
                    if dc == "#32770":
                        dlg = (dh, dt, dc)
                        break
                if dlg:
                    break
                time.sleep(0.3)
            row["save_dialog"] = None if dlg is None else {"title": dlg[1], "class": dlg[2]}
            if dlg is None:
                row["error"] = "save_dialog_not_found"
                rows.append(row)
                continue
            dh = dlg[0]
            time.sleep(0.8)
            # filename field: ctrl+a paste full path enter
            M675.clipboard_set(str(out_odp))
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.5)
            pyautogui.press("enter")
            t0 = time.time()
            while time.time() - t0 < 12.0 and not out_odp.exists():
                time.sleep(0.4)
            time.sleep(1.2)
            row["file_exists"] = out_odp.exists()
            content_ok = False
            if out_odp.exists():
                try:
                    with zipfile.ZipFile(out_odp) as z:
                        names = z.namelist()
                        xml = z.read("content.xml").decode("utf-8", errors="ignore")
                        content_ok = "M703_OK" in xml
                        row["odp_names_sample"] = names[:12]
                except Exception as e:
                    row["zip_error"] = repr(e)
            row["content_has_marker"] = content_ok
            row["success"] = bool(row["foreground_ok"] and row["file_exists"] and content_ok)
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                M.kill_tree(proc.pid, marker=str(prof))
            shutil.rmtree(prof, ignore_errors=True)
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[impress trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"exists={row.get('file_exists')} content={row.get('content_has_marker')}", flush=True)
    return rows


def live_firefox_prefs(model, mu, sd, idf, n_trials=3):
    rows = []
    ff_prefs = '''user_pref("browser.aboutwelcome.enabled", false);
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
    for ti in range(n_trials):
        t_tr = time.time()
        base_pids = M673.get_firefox_pids()
        prof = Path(tempfile.mkdtemp(prefix=f"m703_ff_t{ti+1}_"))
        marker = str(prof)
        row = {"trial": ti + 1, "task": "Firefox about:preferences search box typing 'tracking' -> UI changes, clear/Esc restore",
               "success": False, "error": None}
        try:
            (prof / "user.js").write_text(ff_prefs, encoding="utf-8")
            subprocess.Popen([str(M.APPS["firefox"]), "-profile", str(prof), "-no-remote", "about:preferences"])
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
            row["foreground_ok"] = ensure_fg(h)
            time.sleep(3.0)
            win = M.wrap(h)
            base_cands, _, _ = M247.capture_uia(win)
            base_shot = M673.stable_shot(3.0, 0.003)
            row["n_cands_base"] = len(base_cands)
            # locate preferences search box: text match or top wide Edit fallback
            search = M.find_cand(base_cands, ["Find in Settings", "Search", "搜索设置", "搜索选项", "搜索", "Search settings"])
            if search is None:
                edits = [cc for cc in base_cands if (cc.get("control_type") == "Edit" and cc["rect"][2] > 180
                                                     and cc["rect"][1] < 350)]
                search = edits[0] if edits else None
            row["search_cand"] = None if search is None else {"text": search.get("text"),
                                                              "type": search.get("control_type"),
                                                              "rect": search.get("rect")}
            if search is None:
                row["error"] = "search_box_not_found"
                rows.append(row)
                continue
            if not row["foreground_ok"]:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            # use frozen M220 ranker to pick the search candidate by its own text
            s = M.click_text(model, mu, sd, idf, base_cands, search.get("text") or "Search", "edit")
            row["click_step"] = {"clicked": s.get("clicked"), "selected_correct": s.get("selected_correct"),
                                 "score": s.get("score")}
            if not s.get("clicked"):
                # fallback direct click on the UIA search candidate rect
                x, y, w, hh = search["rect"]
                pyautogui.click(x + w // 2, y + hh // 2)
                row["click_step"]["fallback_direct"] = True
            time.sleep(0.6)
            M675.clipboard_set("tracking")
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(1.8)
            after_cands, _, _ = M247.capture_uia(win)
            shot_after = M673.stable_shot(2.5, 0.003)
            row["n_cands_after"] = len(after_cands)
            base_keys = {(x.get("text"), tuple(x.get("rect") or [])) for x in base_cands}
            after_keys = {(x.get("text"), tuple(x.get("rect") or [])) for x in after_cands}
            row["uia_added"] = len(after_keys - base_keys)
            row["uia_removed"] = len(base_keys - after_keys)
            row["pd_after"] = round(M247.pixdiff(shot_after, base_shot), 5)
            track_hits = [x.get("text") for x in after_cands
                          if "track" in (x.get("text") or "").lower() or "追踪" in (x.get("text") or "")]
            row["tracking_text_hits"] = track_hits[:8]
            # clear search and Esc to restore
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.press("backspace")
            time.sleep(0.8)
            pyautogui.press("esc")
            time.sleep(0.8)
            restored_cands, _, _ = M247.capture_uia(win)
            shot_restore = M673.stable_shot(2.5, 0.003)
            row["pd_restore"] = round(M247.pixdiff(shot_restore, base_shot), 5)
            rk = {(x.get("text"), tuple(x.get("rect") or [])) for x in restored_cands}
            row["restore_uia_added"] = len(rk - base_keys)
            row["restore_uia_removed"] = len(base_keys - rk)
            row["restored"] = bool(row["pd_restore"] < PIX_RESTORE and row["restore_uia_added"] == 0 and
                                   row["restore_uia_removed"] == 0)
            typed_effect = bool(row["uia_added"] > 0 or len(track_hits) > 0 or row["pd_after"] > 0.01)
            row["typed_effect"] = typed_effect
            row["success"] = bool(row["foreground_ok"] and typed_effect and row["restored"] and
                                  s.get("clicked"))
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
        print(f"[ffprefs trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"cands={row.get('n_cands_base')}->{row.get('n_cands_after')} pd={row.get('pd_after')} "
              f"hits={row.get('tracking_text_hits')} restore={row.get('restored')} pd_r={row.get('pd_restore')}",
              flush=True)
    return rows


def live_vscode_strict(model, mu, sd, idf, n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    note = SCRATCH / "m703_note.txt"
    seed = "m703 scratch baseline\n"
    for ti in range(n_trials):
        t_tr = time.time()
        prof = Path(tempfile.mkdtemp(prefix=f"m703_vsc_t{ti+1}_"))
        proc = None
        row = {"trial": ti + 1, "task": "VS Code Ctrl+Shift+S Save As dialog -> Cancel via M220 ranker -> generic UIA stabilization -> strict restore",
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
            row["foreground_ok"] = ensure_fg(h)
            if not row["foreground_ok"]:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            time.sleep(1.2)
            pyautogui.click(int(0.30 * 2560), int(0.20 * 1440))
            time.sleep(0.6)
            win = M.wrap(h)
            # stabilize baseline UIA before task
            base_cands, polls, stable_ok, hist = stable_uia(win, interval=0.7, max_polls=8, need_stable=2)
            row["base_stable_polls"] = polls
            row["base_uia_stable"] = stable_ok
            base_shot = M673.stable_shot(3.0, 0.003)
            base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}
            row["n_cands_base"] = len(base_cands)
            pyautogui.hotkey("ctrl", "shift", "s")
            dlg = None
            t0 = time.time()
            while time.time() - t0 < 8.0:
                for dh, dt, dc in M.enum_visible():
                    if dc == "#32770" and (("Save As" in (dt or "")) or ("另存为" in (dt or ""))):
                        dlg = (dh, dt, dc)
                        break
                if dlg:
                    break
                time.sleep(0.25)
            row["dialog"] = None if dlg is None else {"title": dlg[1], "class": dlg[2]}
            if dlg is None:
                row["error"] = "save_dialog_not_found"
                rows.append(row)
                continue
            dcands, _, _ = M247.capture_uia(M.wrap(dlg[0]))
            row["dialog_n_cands"] = len(dcands)
            c_c = M.find_cand(dcands, ["取消", "Cancel"], {"Button"})
            if c_c is None:
                row["error"] = "no_cancel_cand"
                rows.append(row)
                continue
            s = M.click_text(model, mu, sd, idf, dcands, c_c.get("text"), "button")
            row["step_cancel"] = {"clicked": s.get("clicked"), "selected_correct": s.get("selected_correct"),
                                  "score": s.get("score")}
            if not s.get("clicked"):
                row["error"] = "cancel_not_clicked"
                rows.append(row)
                continue
            time.sleep(1.0)
            still = any(dh == dlg[0] for dh, _, _ in M.enum_visible())
            row["dialog_closed"] = not still
            # generic stabilization after cancel
            after_cands, polls2, stable2, hist2 = stable_uia(win, interval=0.7, max_polls=12, need_stable=2)
            row["after_stable_polls"] = polls2
            row["after_uia_stable"] = stable2
            row["after_polls_hist"] = hist2
            after_shot = M673.stable_shot(3.0, 0.003)
            row["pd_restore"] = round(M247.pixdiff(after_shot, base_shot), 5)
            after_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after_cands}
            row["uia_added"] = len(after_keys - base_keys)
            row["uia_removed"] = len(base_keys - after_keys)
            row["uia_added_sample"] = [t for t, _ in list(after_keys - base_keys)[:10]]
            row["file_unchanged"] = note.read_text(encoding="utf-8", errors="replace") == seed
            row["restored"] = bool((not still) and row["uia_added"] == 0 and row["uia_removed"] == 0 and
                                   row["pd_restore"] < PIX_RESTORE and row["file_unchanged"])
            row["success"] = bool(s.get("clicked") and row["restored"])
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
        print(f"[vscode strict trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"pd={row.get('pd_restore')} uia=({row.get('uia_added')},{row.get('uia_removed')}) "
              f"stable={row.get('after_uia_stable')} polls={row.get('after_stable_polls')}", flush=True)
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
    for name, fn in (("impress_save_odp", live_impress), ("firefox_prefs_search", live_firefox_prefs),
                     ("vscode_saveas_strict_stabilized", live_vscode_strict)):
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
                "restored": [r.get("restored", r.get("content_has_marker")) for r in rows]}

    summary = {k: summ(v) for k, v in results.items()}
    ok_tasks = sum(1 for k in results if summary[k]["success"] >= 2)
    res = {"status": "ok",
           "meta": {"note": "M703 non-canvas live closed-loop tasks on new apps/task families: LibreOffice Impress "
                            "type M703_OK + Ctrl+S .odp verify content.xml; Firefox about:preferences search box "
                            "'tracking' -> UI change -> clear/Esc restore; VS Code Ctrl+Shift+S Save As Cancel via "
                            "frozen M220 7,745-param UIA ranker + generic UIA stabilization strict restore; 0 train; "
                            "own processes/temp profiles cleaned; low-privacy scratch",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 949,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": results, "summary": summary,
           "tasks_with_at_least_2_of_3_success": ok_tasks,
           "verdict": "703-ok" if ok_tasks >= 2 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_tasks={ok_tasks}/3 elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
