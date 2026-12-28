"""M696: real app data expansion collection round 4 (new apps VS Code / Firefox /
Obsidian + LibreOffice Impress/Draw + NPP Replace + VLC Preferences + SumatraPDF
more states). Collection session only: 0 training. Own launched processes only;
temp profiles removed; no explorer.exe kill; GIMP/QGIS untouched.
Prereg: results/paper/M696_PREREG.md.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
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

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402
import m687_crop_v5_capacity_aug as M687  # noqa: E402

OUT_DATA = ROOT / "results/computer_use/m696_real_dataset.json"
SCREENS = ROOT / "artifacts/computer_use/m5v/noncanvas_ground/m696_screens"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_ground/m696_scratch"
M687_CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt"
W0, H0 = 2560, 1440
OBSIDIAN_EXE = Path(r"C:\Users\gf191\AppData\Local\Programs\Obsidian\Obsidian.exe")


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


def click_rect(rect):
    x, y, w, h = rect
    pyautogui.click(x + w // 2, y + h // 2)


def annotate_hwnds(app, state, hwnds):
    anns, seen = [], set()
    for h in hwnds:
        try:
            cands, _, _ = M247.capture_uia(M.wrap(h))
        except Exception:
            continue
        for c in cands:
            t = (c.get("text") or "").strip()
            if not t or not bool(c.get("enabled", True)):
                continue
            x, y, w, hh = [int(v) for v in (c.get("rect") or [0, 0, 0, 0])]
            if w < 4 or hh < 4 or x < -2 or y < -2 or x + w > W0 + 2 or y + hh > H0 + 2:
                continue
            x0, y0, x1, y1 = max(0, x), max(0, y), min(W0, x + w), min(H0, y + hh)
            if x1 <= x0 or y1 <= y0:
                continue
            key = (t, c.get("control_type") or "", (x0, y0, x1 - x0, y1 - y0))
            if key in seen:
                continue
            seen.add(key)
            anns.append({"app": app, "state": state, "text": t,
                         "role": c.get("control_type") or c.get("cls") or "",
                         "rect": [x0, y0, x1 - x0, y1 - y0], "enabled": True})
    return anns


def add_state(states, app, name, hwnds, extra=None):
    if isinstance(hwnds, int):
        hwnds = [hwnds]
    SCREENS.mkdir(parents=True, exist_ok=True)
    path = SCREENS / f"{app}_{name}.png"
    pyautogui.screenshot().convert("RGB").save(path)
    anns = annotate_hwnds(app, name, hwnds)
    rec = {"app": app, "state": name, "screenshot": str(path.relative_to(ROOT)).replace("\\", "/"),
           "n_controls": len(anns), "annotations": anns}
    if extra:
        rec.update(extra)
    states.append(rec)
    print(f"[state] {app}/{name}: controls={len(anns)}", flush=True)
    return len(anns)


def find_new_window(pid, exclude=(), title_keys=(), timeout=5.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for h, t, c in M.hwnds_for(pid):
            if h in exclude:
                continue
            if not title_keys or any(k in (t or "") for k in title_keys):
                return h, t, c
        time.sleep(0.25)
    return None


def close_dialog_or_esc(h):
    try:
        dc, _, _ = M247.capture_uia(M.wrap(h))
        cancel = M.find_cand(dc, ["取消", "Cancel", "关闭", "Close"], {"Button"})
        if cancel:
            click_rect(cancel["rect"])
            time.sleep(0.6)
            return True
    except Exception:
        pass
    pyautogui.press("esc")
    time.sleep(0.5)
    return False


def wait_dialog_any_new(exclude=(), title_keys=(), timeout=5.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for h, t, c in M.enum_visible():
            if h in exclude:
                continue
            if c == "#32770" and (not title_keys or any(k in (t or "") for k in title_keys)):
                return h, t, c
        time.sleep(0.25)
    return None


def capture_vscode(states):
    prof = Path(tempfile.mkdtemp(prefix="m696_vsc_"))
    proc = None
    try:
        SCRATCH.mkdir(parents=True, exist_ok=True)
        note = SCRATCH / "m696_note.txt"
        note.write_text("m696 scratch baseline\n", encoding="utf-8")
        proc = subprocess.Popen([str(M.APPS["vscode"]), "--user-data-dir", str(prof),
                                 "--disable-extensions", "--disable-workspace-trust",
                                 "--skip-welcome", "--skip-release-notes", str(note)])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Chrome_WidgetWin_1"}, title_substr=note.name, timeout=30)
        if hwnd is None:
            print("[vscode] window_not_found", flush=True)
            return
        h, t, c = hwnd
        ensure_fg(h)
        time.sleep(3.0)
        add_state(states, "vscode", "main", h, {"title": t, "class": c})
        pyautogui.click(int(0.45 * W0), int(0.45 * H0))
        time.sleep(0.5)
        pyautogui.hotkey("ctrl", "shift", "p")
        time.sleep(1.3)
        add_state(states, "vscode", "command_palette", h)
        pyautogui.press("esc")
        time.sleep(0.6)
        pyautogui.hotkey("ctrl", ",")
        time.sleep(1.8)
        add_state(states, "vscode", "settings_ui", h)
        time.sleep(0.4)
        pyautogui.hotkey("ctrl", "shift", "s")
        dlg = wait_dialog_any_new(title_keys=("Save As", "另存为"), timeout=6.0)
        if dlg is not None:
            dh, dt, dc = dlg
            add_state(states, "vscode", "save_as_dialog", [h, dh], {"title": dt})
            close_dialog_or_esc(dh)
        else:
            print("[vscode] save_as_dialog_not_found", flush=True)
            pyautogui.press("esc")
    except Exception as e:
        print("[vscode err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid, marker=str(prof))
        shutil.rmtree(prof, ignore_errors=True)
        try:
            pyautogui.press("esc")
        except Exception:
            pass


def capture_firefox(states):
    base_pids = M673.get_firefox_pids()
    prof = Path(tempfile.mkdtemp(prefix="m696_ff_"))
    marker = str(prof)
    try:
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
            print("[firefox] window_not_found", flush=True)
            return
        h, t, c = hwin
        ensure_fg(h)
        time.sleep(3.0)
        n = add_state(states, "firefox", "preferences_page", h, {"title": t, "class": c})
        if n == 0:
            print("[firefox] zero UIA controls; stop route", flush=True)
            return
        cands, _, _ = M247.capture_uia(M.wrap(h))
        btn = M.find_cand(cands, ["打开应用程序菜单", "Open Application Menu", "应用程序菜单"], {"Button"})
        if btn:
            click_rect(btn["rect"])
            time.sleep(0.9)
            add_state(states, "firefox", "app_menu", h)
            pyautogui.press("esc")
            time.sleep(0.4)
        pyautogui.hotkey("ctrl", "l")
        time.sleep(0.4)
        pyautogui.write("about:addons", interval=0.03)
        pyautogui.press("enter")
        time.sleep(2.5)
        add_state(states, "firefox", "addons_page", h)
    except Exception as e:
        print("[firefox err]", repr(e), flush=True)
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


def capture_obsidian(states):
    if not OBSIDIAN_EXE.exists():
        print("[obsidian] exe missing", flush=True)
        return
    prof = Path(tempfile.mkdtemp(prefix="m696_obs_"))
    proc = None
    try:
        before = {h for h, _, _ in M.enum_visible()}
        proc = subprocess.Popen([str(OBSIDIAN_EXE), f"--user-data-dir={prof}", "--force-renderer-accessibility"])
        hwin = None
        t0 = time.time()
        while time.time() - t0 < 25:
            for h, t, c in M.enum_visible():
                if h in before:
                    continue
                if "obsidian" in (t or "").lower() or ("chrome_widgetwin" in (c or "").lower() and (t or "").strip()):
                    hwin = (h, t, c)
                    break
            if hwin:
                break
            time.sleep(0.5)
        if hwin is None:
            print("[obsidian] window_not_found", flush=True)
            return
        h, t, c = hwin
        ensure_fg(h)
        time.sleep(4.0)
        n = add_state(states, "obsidian", "main", h, {"title": t, "class": c})
        print(f"[obsidian] main controls={n}", flush=True)
    except Exception as e:
        print("[obsidian err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid, marker=str(prof))
        shutil.rmtree(prof, ignore_errors=True)


def capture_lo_mode(states, mode, app):
    prof = Path(tempfile.mkdtemp(prefix=f"m696_lo_{mode}_"))
    proc = None
    try:
        uri = "file:///" + str(prof).replace("\\", "/")
        proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}",
                                 f"--{mode}", "--norestore", "--nologo"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=35)
        if hwnd is None:
            print(f"[lo {mode}] window_not_found", flush=True)
            return
        h, t, c = hwnd
        ensure_fg(h)
        time.sleep(1.5)
        add_state(states, app, "main", h, {"title": t})
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        f = M.find_cand(c0, ["文件(F)", "文件", "File"], {"MenuItem"})
        if f:
            click_rect(f["rect"])
            time.sleep(0.9)
            c1, _, _ = M247.capture_uia(win)
            prop = M.find_cand(c1, ["属性", "属性(I)...", "Properties"], {"MenuItem"})
            if prop:
                click_rect(prop["rect"])
                time.sleep(1.4)
                nw = find_new_window(proc.pid, exclude={h}, title_keys=("属性", "Properties"), timeout=4.0)
                if nw:
                    dh, dt, dc = nw
                    add_state(states, app, "properties_dialog", dh, {"title": dt})
                    close_dialog_or_esc(dh)
            else:
                pyautogui.press("esc")
        c0, _, _ = M247.capture_uia(win)
        ins = M.find_cand(c0, ["插入(I)", "插入", "Insert"], {"MenuItem"})
        if ins:
            click_rect(ins["rect"])
            time.sleep(0.9)
            add_state(states, app, "menu_insert", h)
            pyautogui.press("esc")
    except Exception as e:
        print(f"[lo {mode} err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid, marker=str(prof))
        shutil.rmtree(prof, ignore_errors=True)


def capture_npp_more(states):
    proc = None
    try:
        proc = subprocess.Popen([str(M.APPS["notepadpp"]), "-multiInst", "-nosession"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)
        if hwnd is None:
            return
        h = hwnd[0]
        ensure_fg(h)
        time.sleep(0.8)
        add_state(states, "notepadpp", "main", h)
        pyautogui.hotkey("ctrl", "h")
        nw = find_new_window(proc.pid, exclude={h}, timeout=4.0)
        if nw:
            dh, dt, dc = nw
            add_state(states, "notepadpp", "replace_dialog", [h, dh], {"title": dt})
            close_dialog_or_esc(dh)
        else:
            print("[npp] replace dialog not found", flush=True)
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        sc = M.find_cand(c0, ["Settings", "设置"], {"MenuItem"})
        if sc:
            click_rect(sc["rect"])
            time.sleep(0.8)
            add_state(states, "notepadpp", "menu_Settings", h)
            after, _, _ = M247.capture_uia(win)
            pref = M.find_cand(after, ["Preferences", "Preferences...", "首选项"], {"MenuItem"})
            if pref:
                click_rect(pref["rect"])
                time.sleep(1.2)
                nw2 = find_new_window(proc.pid, exclude={h}, title_keys=("Preferences", "首选项"), timeout=4.0)
                if nw2:
                    dh, dt, dc = nw2
                    add_state(states, "notepadpp", "preferences_dialog", dh, {"title": dt})
                    close_dialog_or_esc(dh)
            else:
                pyautogui.press("esc")
    except Exception as e:
        print("[npp err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def capture_vlc_prefs(states):
    proc = None
    try:
        proc = subprocess.Popen([str(M.APPS["vlc"]), "--no-video", "--no-playlist-autostart"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=20)
        if hwnd is None:
            return
        h = hwnd[0]
        ensure_fg(h)
        time.sleep(1.0)
        add_state(states, "vlc", "main", h)
        pyautogui.hotkey("ctrl", "p")
        time.sleep(1.5)
        nw = find_new_window(proc.pid, exclude={h}, timeout=4.0)
        if nw:
            dh, dt, dc = nw
            add_state(states, "vlc", "preferences_dialog", dh, {"title": dt})
            close_dialog_or_esc(dh)
        else:
            print("[vlc] preferences dialog not found", flush=True)
            pyautogui.press("esc")
    except Exception as e:
        print("[vlc err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def capture_sumatra_more(states):
    proc = None
    try:
        SCRATCH.mkdir(parents=True, exist_ok=True)
        pdf = SCRATCH / "m696_2page.pdf"
        if not pdf.exists():
            pdf.write_bytes(M673.make_pdf_pages(2))
        proc = subprocess.Popen([str(M.APPS["sumatrapdf"]), str(pdf)])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SUMATRA_PDF_FRAME"}, timeout=20)
        if hwnd is None:
            return
        h = hwnd[0]
        ensure_fg(h)
        time.sleep(0.8)
        add_state(states, "sumatrapdf", "main", h)
        pyautogui.hotkey("ctrl", "f")
        time.sleep(0.9)
        add_state(states, "sumatrapdf", "find_bar", h)
        pyautogui.press("esc")
        time.sleep(0.4)
        pyautogui.hotkey("ctrl", "g")
        time.sleep(0.9)
        nw = find_new_window(proc.pid, exclude={h}, timeout=2.0)
        if nw:
            dh, dt, dc = nw
            add_state(states, "sumatrapdf", "goto_page_dialog", [h, dh], {"title": dt})
            close_dialog_or_esc(dh)
        else:
            add_state(states, "sumatrapdf", "goto_page", h)
            pyautogui.press("esc")
    except Exception as e:
        print("[sumatra err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def main():
    t_all = time.time()
    SCREENS.mkdir(parents=True, exist_ok=True)
    try:
        shot = pyautogui.screenshot()
        print(f"[desktop] OK size={shot.size}", flush=True)
    except Exception as e:
        res = {"status": "desktop_unavailable", "error": repr(e), "verdict": "partial"}
        OUT_DATA.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[desktop] unavailable; abort", flush=True)
        return
    states = []
    for fn in (capture_vscode, capture_firefox, capture_obsidian,
               lambda s: capture_lo_mode(s, "impress", "libreoffice_impress"),
               lambda s: capture_lo_mode(s, "draw", "libreoffice_draw"),
               capture_npp_more, capture_vlc_prefs, capture_sumatra_more):
        try:
            fn(states)
        except Exception as e:
            print("[capture fn err]", repr(e), flush=True)
    all_anns = [(s["app"], s["state"], a) for s in states for a in s["annotations"]]
    dstats = {"n_screenshots": len(states), "n_annotations": len(all_anns),
              "screenshots_by_app": dict(Counter(s["app"] for s in states)),
              "annotations_by_app": dict(Counter(app for app, _, _ in all_anns)),
              "states": [[s["app"], s["state"], s["n_controls"]] for s in states]}
    # matched projection onto current M687 vocab80 (checkpoint) for holdout vs candidate train apps
    matched = {}
    try:
        import torch  # noqa: F401
        ck = torch.load(str(M687_CKPT), map_location="cpu", weights_only=False)
        vocab = list(ck["vocab"])
        vmap = {w: i for i, w in enumerate(vocab)}
    except Exception as e:
        print("[vocab] checkpoint load failed:", repr(e), flush=True)
        vocab = []
        vmap = {}
    by_app_matched = Counter()
    unmatched_labels = Counter()
    for sc in states:
        for a in sc["annotations"]:
            lab = M687.norm_label(a["text"])
            if lab in vmap:
                by_app_matched[sc["app"]] += 1
            else:
                unmatched_labels[lab] += 1
    matched = {"vocab_size": len(vocab),
               "matched_by_app": dict(by_app_matched),
               "total_matched": int(sum(by_app_matched.values())),
               "top_unmatched_labels": dict(unmatched_labels.most_common(30))}
    print("[dataset]", json.dumps(dstats, ensure_ascii=False), flush=True)
    print("[matched]", json.dumps(matched, ensure_ascii=False), flush=True)
    ok_apps = len({s["app"] for s in states if s["n_controls"] > 0})
    verdict = "696-capture-ok" if (len(states) >= 2 and ok_apps >= 2) else "partial"
    res = {"status": "ok",
           "meta": {"note": "M696 real app data expansion collection round 4 (0 training): new apps VS Code/"
                            "Firefox/Obsidian + LibreOffice Impress/Draw + NPP Replace/Preferences + VLC "
                            "Preferences + SumatraPDF main/find/goto. Own launched processes only; temp profiles "
                            "cleaned; no explorer.exe kill; GIMP/QGIS untouched.",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 942,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "stats": dstats, "matched_vs_m687_vocab80": matched,
           "screens": states, "verdict": verdict}
    OUT_DATA.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} elapsed={res['meta']['seconds']}s out={OUT_DATA}", flush=True)


if __name__ == "__main__":
    main()
