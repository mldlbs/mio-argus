"""M675: non-canvas general GUI extension - Windows Explorer folder navigation (UIA item
verify, WM_CLOSE only new window, never kill explorer), VLC Ctrl+O native open dialog
Cancel via frozen M220 7,745-param ranker, VS Code Save As cancel UIA residual diagnosis.
0 training, 0 collection, no tuning. Prereg: results/paper/M675_PREREG.md.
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
import pyautogui  # noqa: E402
import tkinter  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402

OUT = ROOT / "results/computer_use/m675_noncanvas_explorer_vlc.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672"
EXP_ROOT = SCRATCH / "m675_explorer"
EXP_SUB = EXP_ROOT / "sub_m675"
PIX_RESTORE = 0.05


def clipboard_set(s):
    r = tkinter.Tk()
    r.withdraw()
    r.clipboard_clear()
    r.clipboard_append(s)
    r.update()
    r.destroy()


def live_explorer(n_trials=3):
    rows = []
    EXP_SUB.mkdir(parents=True, exist_ok=True)
    (EXP_ROOT / "root_a.txt").write_text("root file m675\n", encoding="utf-8")
    (EXP_SUB / "marker_675.txt").write_text("marker file m675\n", encoding="utf-8")
    for ti in range(n_trials):
        t_tr = time.time()
        row = {"trial": ti + 1, "task": "Explorer open scratch folder -> UIA root_a.txt -> Ctrl+L paste sub_m675 -> UIA marker_675.txt",
               "success": False, "error": None}
        h_new = None
        try:
            before = {h for h, _, c in M.enum_visible() if c == "CabinetWClass"}
            subprocess.Popen(["explorer.exe", str(EXP_ROOT)])
            t0 = time.time()
            while time.time() - t0 < 15:
                for h, t, c in M.enum_visible():
                    if c == "CabinetWClass" and (h not in before) and ("m675_explorer" in (t or "") or
                                                                       "sub_m675" in (t or "")):
                        h_new = h
                        break
                if h_new is None:
                    # fallback: any new CabinetWClass window
                    for h, t, c in M.enum_visible():
                        if c == "CabinetWClass" and h not in before:
                            h_new = h
                            break
                if h_new:
                    break
                time.sleep(0.4)
            if h_new is None:
                row["error"] = "explorer_window_not_found"
                rows.append(row)
                continue
            title0 = win32gui.GetWindowText(h_new)
            row["title_initial"] = title0
            try:
                M.wrap(h_new).set_focus()
            except Exception:
                pass
            win32gui.ShowWindow(h_new, win32con.SW_MAXIMIZE)
            time.sleep(1.0)
            row["foreground_ok"] = bool(win32gui.GetForegroundWindow() == h_new)
            c0, _, _ = M247.capture_uia(M.wrap(h_new))
            row["root_seen"] = any("root_a.txt" in (c.get("text") or "") for c in c0)
            row["n_cands_initial"] = len(c0)
            if row["foreground_ok"]:
                clipboard_set(str(EXP_SUB))
                pyautogui.hotkey("ctrl", "l")
                time.sleep(0.5)
                pyautogui.hotkey("ctrl", "a")
                time.sleep(0.2)
                pyautogui.hotkey("ctrl", "v")
                time.sleep(0.5)
                pyautogui.press("enter")
                time.sleep(1.8)
            title1 = win32gui.GetWindowText(h_new)
            row["title_after"] = title1
            c1, _, _ = M247.capture_uia(M.wrap(h_new))
            row["n_cands_after"] = len(c1)
            row["marker_seen"] = any("marker_675.txt" in (c.get("text") or "") for c in c1)
            row["title_changed"] = bool("sub_m675" in (title1 or ""))
            row["success"] = bool(row["root_seen"] and row["foreground_ok"] and row["title_changed"] and
                                  row["marker_seen"])
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if h_new is not None:
                try:
                    win32gui.PostMessage(h_new, win32con.WM_CLOSE, 0, 0)
                    time.sleep(0.8)
                    if win32gui.IsWindow(h_new) and win32gui.IsWindowVisible(h_new):
                        win32gui.PostMessage(h_new, win32con.WM_CLOSE, 0, 0)
                        time.sleep(0.5)
                    row["window_closed"] = not (win32gui.IsWindow(h_new) and win32gui.IsWindowVisible(h_new))
                except Exception as e:
                    row["close_error"] = repr(e)
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[explorer trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"root={row.get('root_seen')} marker={row.get('marker_seen')} title1={row.get('title_after')!r}", flush=True)
    return rows


def live_vlc_dialog(model, mu, sd, idf, n_trials=3):
    rows = []
    for ti in range(n_trials):
        t_tr = time.time()
        proc = None
        row = {"trial": ti + 1, "task": "VLC Ctrl+O open file dialog (#32770) -> Cancel via frozen M220 policy (restore)",
               "success": False, "error": None}
        try:
            proc = subprocess.Popen([str(M.APPS["vlc"]), "--no-video", "--no-playlist-autostart"])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=20)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            try:
                M.wrap(h).set_focus()
            except Exception:
                pass
            win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
            time.sleep(1.0)
            row["foreground_ok"] = bool(win32gui.GetForegroundWindow() == h)
            if not row["foreground_ok"]:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            win = M.wrap(h)
            base_shot = M673.stable_shot(3.0, 0.003)
            base_cands, _, _ = M247.capture_uia(win)
            row["n_cands"] = len(base_cands)
            before_dlgs = {dh for dh, dt, dc in M.enum_visible() if dc == "#32770"}
            pyautogui.hotkey("ctrl", "o")
            dlg = None
            t0 = time.time()
            while time.time() - t0 < 6.0:
                for dh, dt, dc in M.enum_visible():
                    if dc == "#32770" and dh not in before_dlgs:
                        dlg = (dh, dt, dc)
                        break
                if dlg:
                    break
                time.sleep(0.25)
            row["dialog"] = None if dlg is None else {"hwnd": dlg[0], "title": dlg[1], "class": dlg[2]}
            if dlg is None:
                row["error"] = "open_dialog_not_found"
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
            after3, _, _ = M247.capture_uia(win)
            base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}
            after_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after3}
            row["uia_added"] = len(after_keys - base_keys)
            row["uia_removed"] = len(base_keys - after_keys)
            row["restored"] = bool((not still) and row["pd_restore"] < PIX_RESTORE and
                                   row["uia_added"] == 0 and row["uia_removed"] == 0)
            row["success"] = bool(s3.get("selected_correct") and row["restored"])
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                row["killed_pids"] = M.kill_tree(proc.pid)
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[vlc-dialog trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"pd={row.get('pd_restore')} uia=({row.get('uia_added')},{row.get('uia_removed')})", flush=True)
    return rows


def diagnose_vscode_save_residual():
    """One trial reproducing M674: record added UIA elements + screenshots after Cancel."""
    row = {"task": "VS Code Save As cancel residual diagnosis (1 trial, no tuning)", "error": None}
    note = SCRATCH / "m675_vsc_note.txt"
    seed = "seed: M675_BASE\n"
    note.write_text(seed, encoding="utf-8")
    prof = Path(tempfile.mkdtemp(prefix="m675_vsc_"))
    proc = None
    try:
        proc = subprocess.Popen([str(M.APPS["vscode"]), "--user-data-dir", str(prof),
                                 "--disable-extensions", "--disable-workspace-trust",
                                 "--skip-welcome", "--skip-release-notes", str(note)])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Chrome_WidgetWin_1"}, title_substr=note.name, timeout=25)
        if hwnd is None:
            row["error"] = "window_not_found"
            return row
        h = hwnd[0]
        try:
            M.wrap(h).set_focus()
        except Exception:
            pass
        win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
        time.sleep(1.2)
        l, t, r, b = win32gui.GetWindowRect(h)
        pyautogui.click(int(l + 0.30 * (r - l)), int(t + 0.20 * (b - t)))
        time.sleep(0.5)
        w = M.wrap(h)
        base_cands, _, _ = M247.capture_uia(w)
        base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
        from PIL import Image
        Image.fromarray(base_shot.astype(np.uint8)).save(SCRATCH / "m675_vsc_before.png")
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
                if dc == "#32770" and ("Save As" in (dt or "") or "另存为" in (dt or "")):
                    dlg = (dh, dt, dc)
                    break
            if dlg:
                break
            time.sleep(0.25)
        row["dialog"] = None if dlg is None else {"title": dlg[1], "class": dlg[2]}
        if dlg:
            pyautogui.press("esc")
            time.sleep(1.2)
        row["dialog_closed_by_esc"] = True
        after_cands, _, _ = M247.capture_uia(w)
        after_shot = M673.stable_shot(3.0, 0.003)
        Image.fromarray(after_shot.astype(np.uint8)).save(SCRATCH / "m675_vsc_after.png")
        base_map = {(a.get("text"), tuple(a.get("rect") or []), a.get("control_type")) for a in base_cands}
        after_map = {(a.get("text"), tuple(a.get("rect") or []), a.get("control_type")) for a in after_cands}
        added = [{"text": a[0], "rect": list(a[1]), "type": a[2]} for a in sorted(after_map - base_map)]
        row["n_base"] = len(base_cands)
        row["n_after"] = len(after_cands)
        row["n_added"] = len(added)
        row["added_sample"] = added[:25]
        row["pd_after_cancel"] = round(M247.pixdiff(after_shot, base_shot), 5)
    except Exception as e:
        row["error"] = repr(e)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid, marker=str(prof))
        try:
            note.write_text(seed, encoding="utf-8")
        except Exception:
            pass
        shutil.rmtree(prof, ignore_errors=True)
    return row


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants}", flush=True)
    results = {
        "explorer": live_explorer(3),
        "vlc_open_dialog": live_vlc_dialog(model, mu, sd, idf, 3),
    }
    diag = diagnose_vscode_save_residual()
    print(f"[vscode-diag] added={diag.get('n_added')} pd={diag.get('pd_after_cancel')} "
          f"sample={[x['text'] for x in diag.get('added_sample', [])][:8]}", flush=True)

    def summ(rows):
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        return {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                "errors": [r.get("error") for r in rows]}

    summary = {k: summ(v) for k, v in results.items()}
    ok_apps = sum(1 for k in results if summary[k]["success"] >= 2)
    res = {"status": "ok",
           "meta": {"note": "M675 non-canvas extension: Windows Explorer folder navigation (UIA items, WM_CLOSE new "
                            "window only, never kill explorer), VLC Ctrl+O native #32770 open dialog Cancel via frozen "
                            "M220 7,745-param ranker, VS Code Save As cancel residual diagnosis; 0 train/0 collect/no "
                            "tuning",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 917},
           "results": results, "summary": summary,
           "vscode_residual_diagnosis": diag,
           "apps_with_at_least_2_of_3_success": ok_apps,
           "verdict": "675-ok" if (ok_apps >= 2 and not diag.get("error")) else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
