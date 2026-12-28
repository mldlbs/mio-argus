"""M672: non-canvas general GUI multi-app probe + first live tasks using frozen learned
environment-feedback policy (M220 7,745-param UIA candidate ranker + generic UIA/window/pixel/
file feedback; 0 training, 0 collection, no tuning). Apps: Notepad++, VS Code, VLC, LibreOffice
Writer (probe/live if UIA feasible), SumatraPDF (probe only).
Prereg: results/paper/M672_PREREG.md.
"""
import argparse
import json
import os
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
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402
from pywinauto import Desktop  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m236_dialog_scoped_close as M36  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m251_notepad_new_tab as M251  # noqa: E402

OSS = Path(r"C:\Users\gf191\AppData\Local\Programs\oss_gui")
APPS = {
    "notepadpp": OSS / "Notepad++/notepad++.exe",
    "libreoffice": OSS / "LibreOffice/program/soffice.exe",
    "firefox": OSS / "Firefox/core/firefox.exe",
    "vlc": OSS / "VLC/vlc-3.0.24/vlc.exe",
    "sumatrapdf": OSS / "SumatraPDF/SumatraPDF-3.6.1-64.exe",
    "vscode": Path(r"C:\Users\gf191\AppData\Local\Programs\Microsoft VS Code\Code.exe"),
}
OUT_FINAL = ROOT / "results/computer_use/m672_noncanvas_multiapp.json"
OUT_PROBE = ROOT / "results/computer_use/m672_app_probe.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672"
PIX_CHANGE = 0.05
PIX_RESTORE = 0.05


def enum_visible():
    out = []
    win32gui.EnumWindows(lambda h, e: out.append((h, win32gui.GetWindowText(h), win32gui.GetClassName(h)))
                         if win32gui.IsWindowVisible(h) else None, None)
    return out


def tree_pids(pid):
    try:
        p = psutil.Process(pid)
        return {pid} | {c.pid for c in p.children(recursive=True)}
    except Exception:
        return {pid}


def kill_tree(pid, marker=None):
    procs = []
    try:
        p = psutil.Process(pid)
        procs = p.children(recursive=True) + [p]
    except Exception:
        procs = []
    if marker:
        for q in psutil.process_iter(["pid", "cmdline"]):
            try:
                cl = " ".join(q.info.get("cmdline") or [])
                if marker in cl:
                    procs.append(q)
            except Exception:
                pass
    uniq = {c.pid: c for c in procs}
    procs = list(uniq.values())
    for c in procs:
        try:
            c.terminate()
        except Exception:
            pass
    time.sleep(0.4)
    for c in procs:
        try:
            if c.is_running():
                c.kill()
        except Exception:
            pass
    return sorted({c.pid for c in procs})


def hwnds_for(pid, class_filter=None, title_substr=None):
    pids = tree_pids(pid)
    res = []
    for h, t, c in enum_visible():
        try:
            _, wpid = win32process.GetWindowThreadProcessId(h)
        except Exception:
            continue
        if wpid not in pids:
            continue
        if class_filter and c not in class_filter:
            continue
        if title_substr is not None and title_substr.lower() not in (t or "").lower():
            continue
        res.append((h, t, c))
    return res


def wait_hwnd(pid, class_filter=None, title_substr=None, timeout=20.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        hs = hwnds_for(pid, class_filter=class_filter, title_substr=title_substr)
        if hs:
            return hs[0]
        time.sleep(0.4)
    return None


def wrap(h):
    return Desktop(backend="uia").window(handle=h)


def norm(text):
    return M36.norm_btn_text(text or "")


def base_label(text):
    s = (text or "").split("\t")[0]
    if "(" in s:
        s = s.split("(")[0]
    return M20.clean_text(s).strip().lower()


def find_cand(cands, labels, control_types=None):
    want = {M20.clean_text(x).strip().lower() for x in labels}
    for c in cands:
        if control_types and (c.get("control_type") or "") not in control_types:
            continue
        t = (c.get("text") or "").strip()
        if base_label(t) in want or norm(t) in want or M20.clean_text(t).lower() in want:
            if bool(c.get("enabled", True)):
                return c
    return None


def click_text(model, mu, sd, idf, cands, text, role_word="menuitem"):
    return M251.score_click_target(model, mu, sd, idf, cands, text, role_word)


def probe_app(name, timeout=25.0):
    t0 = time.time()
    info = {"app": name, "exe": str(APPS[name]), "exists": APPS[name].exists()}
    if not APPS[name].exists():
        info["error"] = "exe_missing"
        return info
    proc = None
    marker = None
    try:
        if name == "notepadpp":
            proc = subprocess.Popen([str(APPS[name]), "-multiInst", "-nosession"])
            hwnd = wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=timeout)
        elif name == "vlc":
            proc = subprocess.Popen([str(APPS[name]), "--no-video", "--no-playlist-autostart"])
            hwnd = wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=timeout)
        elif name == "libreoffice":
            prof = Path(tempfile.mkdtemp(prefix="m672_lo_"))
            uri = "file:///" + str(prof).replace("\\", "/")
            proc = subprocess.Popen([str(APPS[name]), f"-env:UserInstallation={uri}", "--writer",
                                     "--norestore", "--nologo"])
            hwnd = wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=timeout)
        elif name == "firefox":
            prof = Path(tempfile.mkdtemp(prefix="m672_ff_"))
            marker = str(prof)
            proc = subprocess.Popen([str(APPS[name]), "-profile", str(prof), "-no-remote", "about:blank"])
            hwnd = wait_hwnd(proc.pid, class_filter={"MozillaWindowClass"}, timeout=timeout)
        elif name == "sumatrapdf":
            pdf = SCRATCH / "m672_probe.pdf"
            SCRATCH.mkdir(parents=True, exist_ok=True)
            pdf.write_bytes(minimal_pdf("M672 probe"))
            proc = subprocess.Popen([str(APPS[name]), str(pdf)])
            hwnd = wait_hwnd(proc.pid, class_filter={"SUMATRA_PDF_FRAME"}, timeout=timeout)
            if hwnd is None:
                hs = hwnds_for(proc.pid)
                hwnd = hs[0] if hs else None
        else:
            info["error"] = "not_probed"
            return info
        info["launch_seconds"] = round(time.time() - t0, 2)
        if hwnd is None:
            info["error"] = "window_not_found"
            info["alive"] = proc.poll() is None
            return info
        h, title, cls = hwnd
        info.update({"hwnd": h, "title": title, "class": cls})
        # maximize for stable interaction
        try:
            win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
            time.sleep(0.5)
        except Exception:
            pass
        cands, n_menu, obs_ms = M247.capture_uia(wrap(h))
        info["n_cands"] = len(cands)
        info["n_menuitem"] = n_menu
        info["uia_ms"] = round(obs_ms, 1)
        from collections import Counter
        info["types"] = dict(Counter(c.get("control_type") for c in cands))
        info["sample_texts"] = [c.get("text") for c in cands[:25]]
        info["menuitems"] = [c.get("text") for c in cands if c.get("control_type") == "MenuItem"][:30]
    except Exception as e:
        info["error"] = repr(e)
    finally:
        if proc is not None:
            info["killed_pids"] = kill_tree(proc.pid, marker=marker)
        info["seconds"] = round(time.time() - t0, 2)
    return info


def minimal_pdf(text):
    safe = text.replace("\\", "").replace("(", "").replace(")", "")
    stream = f"BT /F1 18 Tf 50 700 Td ({safe}) Tj ET".encode("latin-1", errors="ignore")
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, ob in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + ob + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs)+1}\n".encode()
    out += b"0000000000 65535 f \n"
    for off in offsets[1:]:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def live_notepadpp(model, mu, sd, idf, n_trials=3):
    rows = []
    for ti in range(n_trials):
        t_tr = time.time()
        proc = None
        row = {"trial": ti + 1, "task": "Notepad++ File->Open common dialog -> Cancel (restore)",
               "n_cands": 0, "success": False, "error": None}
        try:
            proc = subprocess.Popen([str(APPS["notepadpp"]), "-multiInst", "-nosession"])
            hwnd = wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            row["title"] = title
            try:
                win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
                time.sleep(0.6)
            except Exception:
                pass
            win = wrap(h)
            base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            base_cands, base_n_menu, _ = M247.capture_uia(win)
            row["n_cands"] = len(base_cands)
            row["menuitems"] = [c.get("text") for c in base_cands if c.get("control_type") == "MenuItem"][:20]
            f_c = find_cand(base_cands, ["文件", "File", "&File"], {"MenuItem"})
            if f_c is None:
                row["error"] = "no_file_menu_cand"
                rows.append(row)
                continue
            s1 = click_text(model, mu, sd, idf, base_cands, f_c["text"], "menuitem")
            row["step1"] = s1
            if not s1.get("clicked"):
                row["error"] = "step1_not_clicked"
                rows.append(row)
                continue
            time.sleep(0.9)
            after1, n_menu1, _ = M247.capture_uia(win)
            row["n_menuitems_after_open_menu"] = n_menu1
            o_c = find_cand(after1, ["打开...", "打开", "Open...", "Open", "&Open..."], {"MenuItem"})
            if o_c is None:
                row["error"] = "no_open_item_cand"
                row["after1_sample"] = [(c.get("text"), c.get("control_type")) for c in after1[:40]]
                rows.append(row)
                continue
            s2 = click_text(model, mu, sd, idf, after1, o_c["text"], "menuitem")
            row["step2"] = s2
            if not s2.get("clicked"):
                row["error"] = "step2_not_clicked"
                rows.append(row)
                continue
            # wait for common dialog #32770
            dlg = None
            t0 = time.time()
            while time.time() - t0 < 6.0:
                for dh, dt, dc in enum_visible():
                    if dc == "#32770" and (dt or "").strip() in ("打开", "Open", "Open File"):
                        dlg = (dh, dt, dc)
                        break
                if dlg:
                    break
                time.sleep(0.2)
            row["dialog"] = None if dlg is None else {"hwnd": dlg[0], "title": dlg[1], "class": dlg[2]}
            if dlg is None:
                row["error"] = "file_dialog_not_found"
                rows.append(row)
                continue
            d_win = wrap(dlg[0])
            dcands, dn_menu, dobs = M247.capture_uia(d_win)
            row["dialog_n_cands"] = len(dcands)
            row["dialog_uia_ms"] = round(dobs, 1)
            c_c = find_cand(dcands, ["取消", "Cancel"], {"Button"})
            row["cancel_cand"] = None if c_c is None else c_c.get("text")
            if c_c is None:
                row["error"] = "no_cancel_button_cand"
                rows.append(row)
                continue
            s3 = click_text(model, mu, sd, idf, dcands, c_c["text"], "button")
            row["step3"] = s3
            if not s3.get("clicked"):
                row["error"] = "step3_not_clicked"
                rows.append(row)
                continue
            time.sleep(1.0)
            still_open = any(dh == dlg[0] for dh, _, _ in enum_visible())
            row["dialog_closed"] = not still_open
            shot2 = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            row["pd_restore"] = round(M247.pixdiff(shot2, base_shot), 5)
            after3, _, _ = M247.capture_uia(win)
            base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}
            after_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after3}
            row["uia_added"] = len(after_keys - base_keys)
            row["uia_removed"] = len(base_keys - after_keys)
            row["restored"] = bool((not still_open) and row["pd_restore"] < PIX_RESTORE and
                                   row["uia_added"] == 0 and row["uia_removed"] == 0)
            row["success"] = bool(s1.get("selected_correct") and s2.get("selected_correct") and
                                  s3.get("selected_correct") and row["restored"])
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                row["killed_pids"] = kill_tree(proc.pid)
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[npp trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"pd={row.get('pd_restore')} dialog={row.get('dialog') is not None}", flush=True)
    return rows


def live_vscode(n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    note = SCRATCH / "m672_note.txt"
    seed = "seed: M672_BASE\n"
    token = "M672_OK"
    for ti in range(n_trials):
        t_tr = time.time()
        proc = None
        prof = SCRATCH / f"vsc_prof_t{ti+1}"
        row = {"trial": ti + 1, "task": "VS Code open scratch file -> editor click -> Ctrl+A type token -> Ctrl+S -> file verify",
               "success": False, "error": None}
        try:
            if prof.exists():
                shutil.rmtree(prof, ignore_errors=True)
            note.write_text(seed, encoding="utf-8")
            proc = subprocess.Popen([str(APPS["vscode"]), "--user-data-dir", str(prof),
                                     "--disable-extensions", "--disable-workspace-trust",
                                     "--skip-welcome", "--skip-release-notes", str(note)])
            hwnd = wait_hwnd(proc.pid, class_filter={"Chrome_WidgetWin_1"}, title_substr=note.name, timeout=25)
            if hwnd is None:
                row["error"] = "window_title_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            row.update({"title": title, "class": cls})
            try:
                win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
                win32gui.SetForegroundWindow(h)
            except Exception:
                pass
            time.sleep(1.5)
            l, t, r, b = win32gui.GetWindowRect(h)
            cx = int(l + 0.30 * (r - l))
            cy = int(t + 0.20 * (b - t))
            row["window_rect"] = [l, t, r, b]
            row["click_xy"] = [cx, cy]
            shot0 = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            pyautogui.click(cx, cy)
            time.sleep(0.6)
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.4)
            import tkinter
            r_tk = tkinter.Tk()
            r_tk.withdraw()
            r_tk.clipboard_clear()
            r_tk.clipboard_append(token)
            r_tk.update()
            r_tk.destroy()
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.9)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(2.2)
            shot1 = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            row["pd_after"] = round(M247.pixdiff(shot1, shot0), 5)
            content = note.read_text(encoding="utf-8", errors="replace")
            row["file_before_len"] = len(seed)
            row["file_after_len"] = len(content)
            row["file_contains_token"] = token in content
            row["file_after_sample"] = content[:80]
            row["success"] = bool(token in content and content != seed)
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                row["killed_pids"] = kill_tree(proc.pid)
            try:
                note.write_text(seed, encoding="utf-8")
            except Exception:
                pass
            shutil.rmtree(prof, ignore_errors=True)
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[vscode trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"token={row.get('file_contains_token')} len={row.get('file_after_len')}", flush=True)
    return rows


def live_vlc(model, mu, sd, idf, n_trials=3):
    rows = []
    for ti in range(n_trials):
        t_tr = time.time()
        proc = None
        row = {"trial": ti + 1, "task": "VLC Tools->Preferences dialog -> Cancel (restore)", "success": False, "error": None}
        try:
            proc = subprocess.Popen([str(APPS["vlc"]), "--no-video", "--no-playlist-autostart"])
            hwnd = wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=20)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            row["title"] = title
            try:
                win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
                time.sleep(0.6)
            except Exception:
                pass
            win = wrap(h)
            base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            base_cands, _, _ = M247.capture_uia(win)
            row["n_cands"] = len(base_cands)
            row["menuitems"] = [c.get("text") for c in base_cands if c.get("control_type") == "MenuItem"][:20]
            t_c = find_cand(base_cands, ["工具", "Tools", "&Tools"], {"MenuItem"})
            if t_c is None:
                row["error"] = "no_tools_menu_cand"
                rows.append(row)
                continue
            s1 = click_text(model, mu, sd, idf, base_cands, t_c["text"], "menuitem")
            row["step1"] = s1
            if not s1.get("clicked"):
                row["error"] = "step1_not_clicked"
                rows.append(row)
                continue
            time.sleep(0.8)
            after1, _, _ = M247.capture_uia(win)
            p_c = find_cand(after1, ["首选项", "Preferences", "偏好设置"], {"MenuItem"})
            pool = after1
            if p_c is None:
                # Qt popup menu may live in a separate top-level window (e.g. Qt5QWindowPopupDropShadowSaveBits)
                for oh, ot, oc in hwnds_for(proc.pid):
                    if oh == h:
                        continue
                    try:
                        ocands, _, _ = M247.capture_uia(wrap(oh))
                    except Exception:
                        continue
                    pc = find_cand(ocands, ["首选项", "Preferences", "偏好设置"], {"MenuItem"})
                    if pc is not None:
                        p_c, pool = pc, ocands
                        row["popup_window"] = {"title": ot, "class": oc}
                        break
            if p_c is None:
                row["error"] = "no_preferences_item_cand"
                row["after1_menuitems"] = [c.get("text") for c in after1 if c.get("control_type") == "MenuItem"][:20]
                rows.append(row)
                continue
            s2 = click_text(model, mu, sd, idf, pool, p_c["text"], "menuitem")
            row["step2"] = s2
            if not s2.get("clicked"):
                row["error"] = "step2_not_clicked"
                rows.append(row)
                continue
            time.sleep(1.5)
            pref = None
            for ph, pt, pc in hwnds_for(proc.pid):
                if ph != h and any(k in (pt or "") for k in ("首选项", "偏好设置", "Preferences")):
                    pref = (ph, pt, pc)
                    break
            row["pref_dialog"] = None if pref is None else {"hwnd": pref[0], "title": pref[1], "class": pref[2]}
            if pref is None:
                row["error"] = "pref_dialog_not_found"
                rows.append(row)
                continue
            pwin = wrap(pref[0])
            dcands, _, dobs = M247.capture_uia(pwin)
            row["dialog_n_cands"] = len(dcands)
            c_c = find_cand(dcands, ["取消", "Cancel"], {"Button"})
            row["cancel_cand"] = None if c_c is None else c_c.get("text")
            if c_c is None:
                row["error"] = "no_cancel_button_cand"
                rows.append(row)
                continue
            s3 = click_text(model, mu, sd, idf, dcands, c_c["text"], "button")
            row["step3"] = s3
            if not s3.get("clicked"):
                row["error"] = "step3_not_clicked"
                rows.append(row)
                continue
            time.sleep(0.9)
            still = any(ph == pref[0] for ph, _, _ in enum_visible())
            row["dialog_closed"] = not still
            shot2 = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            row["pd_restore"] = round(M247.pixdiff(shot2, base_shot), 5)
            row["restored"] = bool((not still) and row["pd_restore"] < PIX_RESTORE)
            row["success"] = bool(s1.get("selected_correct") and s2.get("selected_correct") and
                                  s3.get("selected_correct") and row["restored"])
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                row["killed_pids"] = kill_tree(proc.pid)
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[vlc trial {ti+1}/{n_trials}] success={row['success']} error={row['error']}", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true")
    args = ap.parse_args()
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    apps = sys.argv[1:] if False else ["notepadpp", "vlc", "vscode", "libreoffice", "sumatrapdf", "firefox"]
    probe = {}
    for a in apps:
        if a == "vscode":
            probe[a] = {"app": "vscode", "exe": str(APPS[a]), "exists": APPS[a].exists(),
                        "note": "launched in live task with isolated profile"}
            print(f"[probe {a}] skipped (live task)", flush=True)
            continue
        p = probe_app(a)
        probe[a] = p
        print(f"[probe {a}] cands={p.get('n_cands')} menu={p.get('n_menuitem')} err={p.get('error')} "
              f"title={p.get('title')}", flush=True)
    OUT_PROBE.write_text(json.dumps({"probe": probe, "seconds": round(time.time() - t_all, 1)},
                                    ensure_ascii=False, indent=1), encoding="utf-8")
    if args.probe:
        print("[probe-only] saved", OUT_PROBE, flush=True)
        return
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants}", flush=True)
    results = {}
    p_npp = probe.get("notepadpp", {})
    if p_npp.get("n_cands", 0) > 0 and any(norm(t) in ("file", "文件") for t in p_npp.get("menuitems", [])):
        results["notepadpp"] = live_notepadpp(model, mu, sd, idf, 3)
    else:
        results["notepadpp"] = [{"error": "probe_uia_infeasible", "probe": p_npp}]
    results["vscode"] = live_vscode(3)
    p_vlc = probe.get("vlc", {})
    if p_vlc.get("n_cands", 0) > 0 and any(base_label(t) in ("tools", "工具") for t in p_vlc.get("menuitems", [])):
        results["vlc"] = live_vlc(model, mu, sd, idf, 3)
    else:
        results["vlc"] = [{"error": "probe_uia_infeasible", "probe": p_vlc}]

    def summ(rows):
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        return {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                "errors": [r.get("error") for r in rows]}

    summary = {k: summ(v) for k, v in results.items()}
    res = {"status": "ok",
           "meta": {"note": "M672 non-canvas multi-app GUI probe + first live tasks using frozen M220 7,745-param "
                            "UIA candidate ranker + generic feedback; Notepad++ File->Open common dialog->Cancel; "
                            "VS Code open scratch file edit token Ctrl+S verify; VLC Tools->Preferences->Cancel; "
                            "LibreOffice/SumatraPDF/Firefox probe only; 0 training/0 collection/no tuning",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 912},
           "probe": probe, "results": results, "summary": summary,
           "verdict": "672-ok" if sum(1 for k in ("notepadpp", "vscode", "vlc") if summary[k]["success"] > 0) >= 2 else "partial"}
    OUT_FINAL.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT_FINAL}", flush=True)


if __name__ == "__main__":
    main()
