"""M674: non-canvas general GUI task-family extension - LibreOffice Calc cell edit via
UIA content verify, VS Code Ctrl+Shift+S native Save As dialog Cancel, Firefox local
HTML checkbox+select form submit title verify. Frozen M220 7,745-param ranker + generic
UIA/window/pixel/file feedback; 0 train, 0 collect, no tuning.
Prereg: results/paper/M674_PREREG.md.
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

import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import tkinter  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402

OUT = ROOT / "results/computer_use/m674_noncanvas_calc_vscode_controls.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672"
TOKEN = "M674_OK"
HTML = SCRATCH / "m674_form.html"
PIX_RESTORE = 0.05


def clipboard_set(s):
    r = tkinter.Tk()
    r.withdraw()
    r.clipboard_clear()
    r.clipboard_append(s)
    r.update()
    r.destroy()


def ensure_foreground(h):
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


def live_calc(n_trials=3):
    rows = []
    for ti in range(n_trials):
        t_tr = time.time()
        prof = Path(tempfile.mkdtemp(prefix="m674_lo_"))
        proc = None
        row = {"trial": ti + 1, "task": "LibreOffice Calc: paste M674_OK into A1 -> Ctrl+S -> save ODS -> verify content.xml token",
               "success": False, "error": None}
        out_ods = SCRATCH / f"m674_calc_t{ti+1}.ods"
        if out_ods.exists():
            out_ods.unlink()
        try:
            uri = "file:///" + str(prof).replace("\\", "/")
            proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}", "--calc",
                                     "--norestore", "--nologo"])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=30)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            row["title_initial"] = title
            row["foreground_ok"] = ensure_foreground(h)
            if not row["foreground_ok"]:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            # paste token into active cell A1 then commit
            clipboard_set(TOKEN)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.8)
            pyautogui.press("enter")
            time.sleep(0.5)
            # Ctrl+S -> Save As dialog (#32770)
            pyautogui.hotkey("ctrl", "s")
            dlg = None
            t0 = time.time()
            while time.time() - t0 < 6.0:
                for dh, dt, dc in M.enum_visible():
                    if dc == "#32770" and (("另存为" in (dt or "")) or ("Save As" in (dt or ""))):
                        dlg = (dh, dt, dc)
                        break
                if dlg:
                    break
                time.sleep(0.25)
            row["save_dialog"] = None if dlg is None else {"hwnd": dlg[0], "title": dlg[1], "class": dlg[2]}
            if dlg is None:
                row["error"] = "save_dialog_not_found"
                rows.append(row)
                continue
            clipboard_set(str(out_ods))
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.25)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.5)
            pyautogui.press("enter")
            t0 = time.time()
            while time.time() - t0 < 8.0 and not out_ods.exists():
                time.sleep(0.3)
            time.sleep(0.8)
            row["ods_exists"] = out_ods.exists()
            row["ods_size"] = out_ods.stat().st_size if out_ods.exists() else None
            contains = False
            if out_ods.exists():
                try:
                    import zipfile
                    with zipfile.ZipFile(out_ods) as z:
                        xml = z.read("content.xml").decode("utf-8", errors="ignore")
                    contains = TOKEN in xml
                except Exception as e:
                    row["zip_error"] = repr(e)
            row["ods_contains_token"] = contains
            row["success"] = bool(contains)
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                row["killed_pids"] = M.kill_tree(proc.pid, marker=str(prof))
            shutil.rmtree(prof, ignore_errors=True)
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[calc trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"hits={row.get('token_hits')}", flush=True)
    return rows


def live_vscode_save_dialog(model, mu, sd, idf, n_trials=3):
    rows = []
    note = SCRATCH / "m674_note.txt"
    seed = "seed: M674_BASE\n"
    for ti in range(n_trials):
        t_tr = time.time()
        prof = SCRATCH / f"vsc674_prof_t{ti+1}"
        proc = None
        row = {"trial": ti + 1, "task": "VS Code Ctrl+Shift+S native Save As dialog -> Cancel (restore)",
               "success": False, "error": None}
        try:
            if prof.exists():
                shutil.rmtree(prof, ignore_errors=True)
            note.write_text(seed, encoding="utf-8")
            proc = subprocess.Popen([str(M.APPS["vscode"]), "--user-data-dir", str(prof),
                                     "--disable-extensions", "--disable-workspace-trust",
                                     "--skip-welcome", "--skip-release-notes", str(note)])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"Chrome_WidgetWin_1"}, title_substr=note.name, timeout=25)
            if hwnd is None:
                row["error"] = "window_title_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            row["title_initial"] = title
            row["foreground_ok"] = ensure_foreground(h)
            if not row["foreground_ok"]:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            time.sleep(1.2)
            l, t, r, b = win32gui.GetWindowRect(h)
            pyautogui.click(int(l + 0.30 * (r - l)), int(t + 0.20 * (b - t)))
            time.sleep(0.5)
            w = M.wrap(h)
            base_cands, _, _ = M247.capture_uia(w)
            base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            # command palette -> Save As -> native dialog
            pyautogui.hotkey("ctrl", "shift", "p")
            time.sleep(1.2)
            clipboard_set("Save As")
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.8)
            pyautogui.press("enter")
            dlg = None
            t0 = time.time()
            while time.time() - t0 < 6.0:
                for dh, dt, dc in M.enum_visible():
                    if dc == "#32770" and (("Save As" in (dt or "")) or ("另存为" in (dt or ""))):
                        dlg = (dh, dt, dc)
                        break
                if dlg:
                    break
                time.sleep(0.25)
            row["dialog"] = None if dlg is None else {"hwnd": dlg[0], "title": dlg[1], "class": dlg[2]}
            if dlg is None:
                row["error"] = "save_dialog_not_found"
                rows.append(row)
                continue
            dcands, _, _ = M247.capture_uia(M.wrap(dlg[0]))
            row["dialog_n_cands"] = len(dcands)
            c_c = M.find_cand(dcands, ["取消", "Cancel"], {"Button"})
            row["cancel_cand"] = None if c_c is None else c_c.get("text")
            if c_c is None:
                row["error"] = "no_cancel_button_cand"
                rows.append(row)
                continue
            s3 = M.click_text(model, mu, sd, idf, dcands, c_c["text"], "button")
            row["step_cancel"] = s3
            if not s3.get("clicked"):
                row["error"] = "cancel_not_clicked"
                rows.append(row)
                continue
            time.sleep(1.2)
            still = any(dh == dlg[0] for dh, _, _ in M.enum_visible())
            row["dialog_closed"] = not still
            shot2 = M673.stable_shot(3.0, 0.003)
            row["pd_restore"] = round(M247.pixdiff(shot2, base_shot), 5)
            after3, _, _ = M247.capture_uia(w)
            base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}
            after_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after3}
            row["uia_added"] = len(after_keys - base_keys)
            row["uia_removed"] = len(base_keys - after_keys)
            row["file_unchanged"] = note.read_text(encoding="utf-8", errors="replace") == seed
            row["restored"] = bool((not still) and row["uia_added"] == 0 and row["uia_removed"] == 0 and
                                   row["file_unchanged"])
            row["success"] = bool(s3.get("selected_correct") and row["restored"])
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                row["killed_pids"] = M.kill_tree(proc.pid, marker=str(prof))
            try:
                note.write_text(seed, encoding="utf-8")
            except Exception:
                pass
            shutil.rmtree(prof, ignore_errors=True)
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[vscode-save trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"pd={row.get('pd_restore')} uia=({row.get('uia_added')},{row.get('uia_removed')})", flush=True)
    return rows


def live_firefox_controls(n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    HTML.write_text(
        "<html><head><meta charset='utf-8'><title>M674 Controls</title></head><body>"
        "<h1>M674 controls form</h1>"
        "<form onsubmit=\"document.title='M674 '+document.getElementById('agree').checked+' '+"
        "document.getElementById('color').value; return false;\">"
        "<label><input id='agree' type='checkbox' autofocus> agree</label><br>"
        "<select id='color'><option value='red'>red</option><option value='green'>green</option>"
        "<option value='blue'>blue</option></select><br>"
        "<button type='submit'>Submit</button></form></body></html>", encoding="utf-8")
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
'''
    for ti in range(n_trials):
        t_tr = time.time()
        base_pids = M673.get_firefox_pids()
        prof = Path(tempfile.mkdtemp(prefix="m674_ff_"))
        marker = str(prof)
        row = {"trial": ti + 1, "task": "Firefox local HTML checkbox+select form: Space checkbox, Tab select End blue, Tab Enter -> title M674 true blue",
               "success": False, "error": None}
        try:
            (prof / "user.js").write_text(ff_prefs, encoding="utf-8")
            subprocess.Popen([str(M.APPS["firefox"]), "-profile", str(prof), "-no-remote", HTML.as_uri()])
            hwnd = None
            t_wait = time.time()
            while time.time() - t_wait < 30:
                cur = M673.get_firefox_pids() - base_pids
                if cur:
                    for h, t, c in M.enum_visible():
                        if "mozilla" in (c or "").lower():
                            try:
                                _, wp = win32process.GetWindowThreadProcessId(h)
                                if wp in cur and (t or "").strip() and ("M674" in (t or "") or "Mozilla" in (t or "")
                                                                         or "Firefox" in (t or "")):
                                    hwnd = (h, t, c)
                                    break
                            except Exception:
                                pass
                if hwnd:
                    break
                time.sleep(0.4)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            row["title_initial"] = title
            row["foreground_ok"] = ensure_foreground(h)
            if not row["foreground_ok"]:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            time.sleep(1.2)
            pyautogui.press("space")
            time.sleep(0.3)
            pyautogui.press("tab")
            time.sleep(0.3)
            pyautogui.press("end")
            time.sleep(0.4)
            pyautogui.press("tab")
            time.sleep(0.3)
            pyautogui.press("enter")
            time.sleep(1.5)
            title_after = win32gui.GetWindowText(h)
            row["title_after"] = title_after
            row["success"] = bool("M674" in (title_after or "") and "true" in (title_after or "").lower() and
                                  "blue" in (title_after or "").lower())
        except Exception as e:
            row["error"] = repr(e)
        finally:
            new_p = M673.get_firefox_pids() - base_pids
            for p in new_p:
                try:
                    psutil.Process(p).terminate()
                except Exception:
                    pass
            time.sleep(0.5)
            M673.kill_pids(M673.get_firefox_pids() - base_pids, marker=marker)
            shutil.rmtree(prof, ignore_errors=True)
            row["remaining_new_pids"] = sorted(M673.get_firefox_pids() - base_pids)
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[firefox-controls trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"title={row.get('title_after')}", flush=True)
    return rows


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants}", flush=True)
    results = {
        "libreoffice_calc": live_calc(3),
        "vscode_save_dialog": live_vscode_save_dialog(model, mu, sd, idf, 3),
        "firefox_controls": live_firefox_controls(3),
    }

    def summ(rows):
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        return {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                "errors": [r.get("error") for r in rows]}

    summary = {k: summ(v) for k, v in results.items()}
    ok_apps = sum(1 for k in results if summary[k]["success"] >= 2)
    res = {"status": "ok",
           "meta": {"note": "M674 non-canvas task-family extension: LibreOffice Calc paste M674_OK UIA content verify; "
                            "VS Code Ctrl+Shift+S native Save As dialog Cancel; Firefox local HTML checkbox+select form "
                            "title verify; frozen M220 7,745-param ranker + generic feedback; 0 train/0 collect/no tuning",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 915},
           "results": results, "summary": summary,
           "apps_with_at_least_2_of_3_success": ok_apps,
           "verdict": "674-ok" if ok_apps >= 2 else ("partial" if ok_apps == 1 else "fail")}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
