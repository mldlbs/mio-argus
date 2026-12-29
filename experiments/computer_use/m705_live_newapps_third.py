"""M705: third attempt at M703/M704 live new-app tasks: Impress close template
modal dialog before typing; Firefox restore criterion visual+nav+added<=2
recording residual; VS Code baseline UIA stabilization before Save As strict
restore. Frozen M220 7.7k ranker + generic feedback; 0 training; 3 trials/task.
Prereg: results/paper/M705_PREREG.md.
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

OUT = ROOT / "results/computer_use/m705_live_newapps_third.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m703_scratch"
PIX_RESTORE = 0.05


def live_impress(model, mu, sd, idf, n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    for ti in range(n_trials):
        t_tr = time.time()
        prof = Path(tempfile.mkdtemp(prefix=f"m705_lo_imp_t{ti+1}_"))
        out_odp = SCRATCH / f"m705_impress_t{ti+1}.odp"
        proc = None
        row = {"trial": ti + 1, "task": "LO Impress close template modal -> F2 text M703_OK -> save .odp verify",
               "success": False, "error": None}
        try:
            if out_odp.exists():
                out_odp.unlink()
            before = {h for h, _, _ in M.enum_visible()}
            uri = "file:///" + str(prof).replace("\\", "/")
            proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}",
                                     "--impress", "--norestore", "--nologo"])
            time.sleep(4.0)
            hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=35)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h_main = hwnd[0]
            # detect template / new modal dialog (exclude main Impress window)
            tpl = None
            for h, t, c in M.enum_visible():
                if h in before or h == h_main:
                    continue
                if any(k in (t or "") for k in ("选择模板", "Select a Template", "模板", "Template", "开始使用", "Welcome")) or \
                        (c == "#32770" and (t or "").strip()):
                    tpl = (h, t, c)
                    break
            row["template_dialog"] = None if tpl is None else {"hwnd": tpl[0], "title": tpl[1], "class": tpl[2]}
            tpl_closed = None
            if tpl is not None:
                th, tt, tc = tpl
                tcands, _, _ = M247.capture_uia(M.wrap(th))
                btn = M.find_cand(tcands, ["关闭(C)", "关闭", "Close", "取消", "Cancel", "关闭窗口"], {"Button"})
                row["template_close_cand"] = None if btn is None else btn.get("text")
                if btn is not None:
                    x, y, w, hh = btn["rect"]
                    pyautogui.click(x + w // 2, y + hh // 2)
                else:
                    try:
                        M.wrap(th).set_focus()
                    except Exception:
                        pass
                    pyautogui.press("esc")
                time.sleep(1.2)
                tpl_closed = not any(h == th for h, _, _ in M.enum_visible())
                row["template_closed"] = tpl_closed
            time.sleep(0.8)
            try:
                M.wrap(h_main).set_focus()
            except Exception:
                pass
            try:
                win32gui.ShowWindow(h_main, win32con.SW_MAXIMIZE)
            except Exception:
                pass
            time.sleep(1.5)
            row["fg_before_click"] = bool(win32gui.GetForegroundWindow() == h_main)
            row["client_rect"] = M704.client_rect_screen(h_main)
            row["focus_click"] = M704.click_client_rel(h_main, 0.5, 0.5)
            time.sleep(0.6)
            row["fg_after_click"] = bool(win32gui.GetForegroundWindow() == h_main)
            pyautogui.press("f2")
            time.sleep(0.5)
            row["text_click"] = M704.click_client_rel(h_main, 0.45, 0.40)
            time.sleep(0.6)
            pyautogui.write("M703_OK", interval=0.06)
            time.sleep(0.6)
            pyautogui.press("esc")
            time.sleep(0.5)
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
            time.sleep(0.8)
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
                        xml = z.read("content.xml").decode("utf-8", errors="ignore")
                        content_ok = "M703_OK" in xml
                        row["content_len"] = len(xml)
                except Exception as e:
                    row["zip_error"] = repr(e)
            row["content_has_marker"] = content_ok
            row["success"] = bool(row["file_exists"] and content_ok)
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
              f"tpl={row.get('template_dialog')} closed={row.get('template_closed')} "
              f"fg={row.get('fg_before_click')}->{row.get('fg_after_click')} "
              f"content={row.get('content_has_marker')} len={row.get('content_len')}", flush=True)
    return rows


def live_firefox_prefs(model, mu, sd, idf, n_trials=3):
    rows = []
    ff_prefs = M704.live_firefox_prefs.__globals__.get("FF_PREFS") if False else None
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
        prof = Path(tempfile.mkdtemp(prefix=f"m705_ff_t{ti+1}_"))
        marker = str(prof)
        row = {"trial": ti + 1, "task": "Firefox about:preferences Edit search tracking -> hits -> clear visual restore",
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
            row["foreground_ok"] = M703.ensure_fg(h)
            time.sleep(3.0)
            win = M.wrap(h)
            base_cands, _, _ = M247.capture_uia(win)
            base_shot = M673.stable_shot(3.0, 0.003)
            edits = [cc for cc in base_cands if cc.get("control_type") == "Edit"]
            row["n_cands_base"] = len(base_cands)
            row["n_edits_base"] = len(edits)
            row["edits_preview"] = [[cc.get("text"), cc.get("rect")] for cc in edits[:10]]
            cands_pref = sorted([cc for cc in edits if cc["rect"][2] > 180 and cc["rect"][1] < 350],
                                key=lambda cc: -(cc["rect"][2] * cc["rect"][3]))
            search = None
            for cc in cands_pref:
                tt = (cc.get("text") or "").lower()
                if any(k in tt for k in ("search", "搜索", "find", "查找")):
                    search = cc
                    break
            if search is None and cands_pref:
                search = cands_pref[0]
            row["search_cand"] = None if search is None else {"text": search.get("text"),
                                                              "rect": search.get("rect"),
                                                              "type": search.get("control_type")}
            if search is None:
                row["error"] = "edit_search_box_not_found"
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
            time.sleep(0.6)
            M675.clipboard_set("tracking")
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(1.8)
            after_cands, _, _ = M247.capture_uia(win)
            shot_after = M673.stable_shot(2.5, 0.003)
            base_keys = {(x.get("text"), tuple(x.get("rect") or [])) for x in base_cands}
            after_keys = {(x.get("text"), tuple(x.get("rect") or [])) for x in after_cands}
            row["uia_added"] = len(after_keys - base_keys)
            row["uia_removed"] = len(base_keys - after_keys)
            row["pd_after"] = round(M247.pixdiff(shot_after, base_shot), 5)
            track_hits = [x.get("text") for x in after_cands
                          if "track" in (x.get("text") or "").lower() or "追踪" in (x.get("text") or "")]
            row["tracking_text_hits"] = track_hits[:8]
            base_nav = {x.get("text") for x in base_cands if x.get("control_type") == "TabItem"}
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.press("backspace")
            time.sleep(0.8)
            pyautogui.press("esc")
            time.sleep(1.0)
            restored_cands, _, _ = M247.capture_uia(win)
            shot_restore = M673.stable_shot(2.5, 0.003)
            row["pd_restore"] = round(M247.pixdiff(shot_restore, base_shot), 5)
            rk = {(x.get("text"), tuple(x.get("rect") or [])) for x in restored_cands}
            row["restore_uia_added"] = len(rk - base_keys)
            row["restore_uia_removed"] = len(base_keys - rk)
            row["restore_added_sample"] = [t for t, _ in list(rk - base_keys)[:8]]
            rest_nav = {x.get("text") for x in restored_cands if x.get("control_type") == "TabItem"}
            row["nav_unchanged"] = base_nav == rest_nav
            row["restored"] = bool(row["pd_restore"] < PIX_RESTORE and row["restore_uia_removed"] == 0 and
                                   row["nav_unchanged"] and row["restore_uia_added"] <= 2)
            typed_effect = bool(row["uia_added"] > 0 or len(track_hits) > 0 or row["pd_after"] > 0.01)
            row["typed_effect"] = typed_effect
            row["success"] = bool(row["foreground_ok"] and typed_effect and row["restored"] and s.get("clicked"))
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
              f"hits={len(row.get('tracking_text_hits', []))} pd={row.get('pd_after')} "
              f"pd_r={row.get('pd_restore')} added={row.get('restore_uia_added')} rem={row.get('restore_uia_removed')} "
              f"nav={row.get('nav_unchanged')} sample={row.get('restore_added_sample')}", flush=True)
    return rows


def live_vscode_strict(model, mu, sd, idf, n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    note = SCRATCH / "m705_note.txt"
    seed = "m705 scratch baseline\n"
    for ti in range(n_trials):
        t_tr = time.time()
        prof = Path(tempfile.mkdtemp(prefix=f"m705_vsc_t{ti+1}_"))
        proc = None
        row = {"trial": ti + 1, "task": "VS Code baseline UIA stabilization -> Save As Cancel -> strict restore",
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
            row["focus_click"] = M704.click_client_rel(h, 0.30, 0.20)
            time.sleep(0.6)
            win = M.wrap(h)
            # BASELINE UIA stabilization: full key set unchanged for 3 consecutive polls (max 20 polls x0.8s)
            prev = None
            stable = 0
            base_cands = []
            for i in range(20):
                base_cands, _, _ = M247.capture_uia(win)
                keys = frozenset((a.get("text"), tuple(a.get("rect") or [])) for a in base_cands)
                if prev is not None and keys == prev:
                    stable += 1
                else:
                    stable = 0
                prev = keys
                if stable >= 2:
                    break
                time.sleep(0.8)
            row["base_stable_polls"] = i + 1
            row["base_uia_stable"] = stable >= 2
            base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}
            row["n_cands_base"] = len(base_cands)
            base_shot = M673.stable_shot(3.0, 0.003)
            pyautogui.hotkey("ctrl", "shift", "p")
            time.sleep(1.2)
            M675.clipboard_set("Save As")
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.8)
            pyautogui.press("enter")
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
            row["step_cancel"] = {"clicked": s.get("clicked"), "selected_correct": s.get("selected_correct")}
            if not s.get("clicked"):
                row["error"] = "cancel_not_clicked"
                rows.append(row)
                continue
            time.sleep(1.0)
            still = any(dh == dlg[0] for dh, _, _ in M.enum_visible())
            row["dialog_closed"] = not still
            hist = []
            after_cands = []
            after_stable = False
            for i in range(12):
                after_cands, _, _ = M247.capture_uia(win)
                after_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after_cands}
                cur = (len(after_keys - base_keys), len(base_keys - after_keys), len(after_cands))
                hist.append(cur)
                if i >= 2 and hist[-1] == hist[-2] == hist[-3]:
                    after_stable = True
                    break
                time.sleep(0.8)
            after_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after_cands}
            row["after_stable_polls"] = len(hist)
            row["after_uia_stable"] = after_stable
            row["after_poll_hist"] = hist
            after_shot = M673.stable_shot(3.0, 0.003)
            row["pd_restore"] = round(M247.pixdiff(after_shot, base_shot), 5)
            row["uia_added"] = len(after_keys - base_keys)
            row["uia_removed"] = len(base_keys - after_keys)
            row["uia_added_sample"] = [t for t, _ in list(after_keys - base_keys)[:12]]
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
        print(f"[vscode trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"base_stable={row.get('base_uia_stable')}({row.get('base_stable_polls')}) "
              f"base_cands={row.get('n_cands_base')} dlg={row.get('dialog') is not None} "
              f"pd={row.get('pd_restore')} uia=({row.get('uia_added')},{row.get('uia_removed')}) "
              f"sample={row.get('uia_added_sample')[:4]}", flush=True)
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
           "meta": {"note": "M705 third attempt live new-app tasks: Impress close template modal dialog then F2 "
                            "text M703_OK save .odp verify; Firefox Edit-only prefs search tracking + visual/nav "
                            "restore (added<=2 record residual); VS Code baseline UIA stabilization then command "
                            "palette Save As Cancel strict restore; frozen M220 7,745-param ranker + generic "
                            "feedback; 0 train; own processes/temp profiles cleaned",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 951,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": results, "summary": summary,
           "tasks_with_at_least_2_of_3_success": ok_tasks,
           "verdict": "705-ok" if ok_tasks >= 2 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_tasks={ok_tasks}/3 elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
