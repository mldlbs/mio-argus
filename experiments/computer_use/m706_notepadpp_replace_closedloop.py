"""M706: live closed-loop task on Notepad++ Replace All with reversible on-disk
file feedback: forward replace M706_OLD->M706_NEW (2 occurrences), save & verify
disk; reverse replace back and verify exact restore. Frozen M220 7.7k UIA ranker
+ generic UIA/file feedback. 0 training, 3 trials, desktop live.
Prereg: results/paper/M706_PREREG.md.
"""
import json
import shutil
import subprocess
import sys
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

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m675_noncanvas_explorer_impress_vlc as M675  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402

OUT = ROOT / "results/computer_use/m706_notepadpp_replace_closedloop.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m706_scratch"
ORIGINAL = "line1 M706_OLD token\nline2 M706_OLD token\nline3 plain\n"


def find_dialog(pid, exclude_main, timeout=4.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for h, t, c in M.hwnds_for(pid):
            if h in exclude_main:
                continue
            if win32gui.IsWindowVisible(h):
                return h, t, c
        for h, t, c in M.enum_visible():
            if h in exclude_main:
                continue
            if c == "#32770" and (t or "").strip():
                return h, t, c
        time.sleep(0.25)
    return None


def fill_and_click(model, mu, sd, idf, pid, main_h, find_txt, rep_txt, n_trials_ref):
    """Open Replace via Ctrl+H, fill find/replace using button-derived geometry, click Replace All."""
    info = {}
    before = {h for h, _, _ in M.enum_visible()}
    pyautogui.hotkey("ctrl", "h")
    dlg = find_dialog(pid, {main_h}, timeout=5.0)
    if dlg is None:
        info["error"] = "replace_dialog_not_found"
        return info
    dh, dt, dc = dlg
    info["dialog"] = {"hwnd": dh, "title": dt, "class": dc}
    time.sleep(0.7)
    cands, _, _ = M247.capture_uia(M.wrap(dh))
    info["n_cands"] = len(cands)
    b_all = M.find_cand(cands, ["Replace All", "全部替换", "全部替换(A)"], {"Button"})
    b_rep = M.find_cand(cands, ["Replace", "替换"], {"Button"})
    b_next = M.find_cand(cands, ["Find Next", "查找下一个"], {"Button"})
    info["buttons"] = {"replace_all": None if b_all is None else b_all["rect"],
                       "replace": None if b_rep is None else b_rep["rect"],
                       "find_next": None if b_next is None else b_next["rect"]}
    if b_all is None or b_next is None or b_rep is None:
        info["error"] = "buttons_not_found"
        return info
    xa, ya, wa, ha = b_all["rect"]
    x_click = xa - 230
    y_find = b_next["rect"][1] + b_next["rect"][3] // 2
    y_rep = b_rep["rect"][1] + b_rep["rect"][3] // 2
    info["edit_clicks"] = [[x_click, y_find], [x_click, y_rep]]
    # fill find
    pyautogui.click(x_click, y_find)
    time.sleep(0.3)
    pyautogui.hotkey("ctrl", "a")
    M675.clipboard_set(find_txt)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.3)
    # fill replace
    pyautogui.click(x_click, y_rep)
    time.sleep(0.3)
    pyautogui.hotkey("ctrl", "a")
    M675.clipboard_set(rep_txt)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.3)
    # click Replace All via frozen M220 ranker (candidate list passed)
    s = M.click_text(model, mu, sd, idf, cands, b_all.get("text") or "Replace All", "button")
    info["click"] = {"clicked": s.get("clicked"), "selected_correct": s.get("selected_correct")}
    if not s.get("clicked"):
        pyautogui.click(xa + wa // 2, ya + ha // 2)
        info["click"]["fallback_direct"] = True
    time.sleep(1.0)
    # handle possible result message box (#32770 new window not dh)
    msg = None
    for h, t, c in M.enum_visible():
        if h in before or h == dh or h == main_h:
            continue
        if c == "#32770" and win32gui.IsWindowVisible(h):
            msg = (h, t, c)
            break
    info["message_box"] = None if msg is None else {"title": msg[1], "class": msg[2]}
    if msg is not None:
        mc, _, _ = M247.capture_uia(M.wrap(msg[0]))
        info["message_texts"] = [x.get("text") for x in mc[:6]]
        okb = M.find_cand(mc, ["OK", "确定", "是(Y)", "Yes"], {"Button"})
        if okb is not None:
            x, y, w, h = okb["rect"]
            pyautogui.click(x + w // 2, y + h // 2)
        else:
            pyautogui.press("enter")
        time.sleep(0.6)
    # close replace dialog (Esc; if still visible click Close via ranker)
    pyautogui.press("esc")
    time.sleep(0.6)
    if win32gui.IsWindowVisible(dh):
        c2, _, _ = M247.capture_uia(M.wrap(dh))
        b_close = M.find_cand(c2, ["Close", "关闭", "取消"], {"Button"})
        if b_close is not None:
            x, y, w, h = b_close["rect"]
            pyautogui.click(x + w // 2, y + h // 2)
            time.sleep(0.5)
    return info


def live_npp(model, mu, sd, idf, n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    for ti in range(n_trials):
        t_tr = time.time()
        path = SCRATCH / f"m706_t{ti+1}.txt"
        proc = None
        row = {"trial": ti + 1,
               "task": "Notepad++ Ctrl+H Replace All M706_OLD->M706_NEW save+disk verify, reverse replace restore exact",
               "success": False, "error": None}
        try:
            path.write_text(ORIGINAL, encoding="utf-8")
            proc = subprocess.Popen([str(M.APPS["notepadpp"]), "-multiInst", "-nosession", str(path)])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)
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
            time.sleep(0.8)
            # forward replace
            fwd = fill_and_click(model, mu, sd, idf, proc.pid, h, "M706_OLD", "M706_NEW", ti)
            row["forward"] = fwd
            if fwd.get("error"):
                row["error"] = "forward:" + fwd["error"]
                rows.append(row)
                continue
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.0)
            txt1 = path.read_text(encoding="utf-8", errors="replace")
            row["disk_forward"] = {"new_count": txt1.count("M706_NEW"), "old_count": txt1.count("M706_OLD"),
                                   "len": len(txt1)}
            forward_ok = bool(txt1.count("M706_NEW") == 2 and txt1.count("M706_OLD") == 0)
            row["forward_ok"] = forward_ok
            # reverse replace
            rev = fill_and_click(model, mu, sd, idf, proc.pid, h, "M706_NEW", "M706_OLD", ti)
            row["reverse"] = rev
            if rev.get("error"):
                row["error"] = "reverse:" + rev["error"]
                rows.append(row)
                continue
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.0)
            txt2 = path.read_text(encoding="utf-8", errors="replace")
            row["disk_reverse"] = {"old_count": txt2.count("M706_OLD"), "new_count": txt2.count("M706_NEW"),
                                   "len": len(txt2), "equals_original": txt2 == ORIGINAL}
            restore_ok = bool(txt2 == ORIGINAL)
            row["restore_ok"] = restore_ok
            row["success"] = bool(forward_ok and restore_ok and
                                  fwd.get("click", {}).get("selected_correct") and
                                  rev.get("click", {}).get("selected_correct"))
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                M.kill_tree(proc.pid)
            try:
                if path.exists():
                    path.unlink()
            except Exception:
                pass
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[npp-replace trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"fwd_ok={row.get('forward_ok')} fwd={row.get('disk_forward')} "
              f"restore={row.get('restore_ok')} rev={row.get('disk_reverse')}", flush=True)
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
    rows = live_npp(model, mu, sd, idf, 3)
    n = len(rows)
    ok = sum(1 for r in rows if r.get("success"))
    res = {"status": "ok",
           "meta": {"note": "M706 live Notepad++ Replace All reversible file-feedback closed loop: scratch file "
                            "(2x M706_OLD) -> Ctrl+H fill via dialog button-derived geometry -> M.click_text frozen "
                            "M220 7,745-param ranker Replace All -> Ctrl+S -> disk verify NEW=2/OLD=0 -> reverse "
                            "replace back -> Ctrl+S -> disk exact restore; 0 train; own NPP processes/scratch cleaned",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 952,
                    "cleanup": {"own_processes_only": True, "scratch_files_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": rows,
           "summary": {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                       "forward_ok": [r.get("forward_ok") for r in rows],
                       "restore_ok": [r.get("restore_ok") for r in rows],
                       "errors": [r.get("error") for r in rows]},
           "verdict": "706-ok" if ok >= 2 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
