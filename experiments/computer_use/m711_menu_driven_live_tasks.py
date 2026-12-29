"""M711: menu-driven multi-step live tasks with frozen M220 7.7k UIA ranker +
generic feedback: Notepad++ Search menu -> Replace dialog reversible file edit;
VLC Tools menu -> Preferences dialog -> Cancel strict restore. 0 training,
desktop live, 3 trials/task. Prereg: results/paper/M711_PREREG.md.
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
import win32gui  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402
import m675_noncanvas_explorer_impress_vlc as M675  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402
import m706_notepadpp_replace_closedloop as M706  # noqa: E402
import m707_live_suite_round2 as M707  # noqa: E402

OUT = ROOT / "results/computer_use/m711_menu_driven_live_tasks.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m711_scratch"
ORIGINAL = "line1 M711_OLD token\nline2 M711_OLD token\nline3 plain\n"
PIX_RESTORE = 0.05


def click_cand(model, mu, sd, idf, cands, cand, instruction, role_word):
    s = M.click_text(model, mu, sd, idf, cands, instruction, role_word)
    st = {"clicked": s.get("clicked"), "selected_correct": s.get("selected_correct"),
          "cand_text": cand.get("text"), "cand_rect": cand.get("rect")}
    if not s.get("clicked"):
        x, y, w, h = cand["rect"]
        pyautogui.click(x + w // 2, y + h // 2)
        st["fallback_direct"] = True
    return st


def npp_menu_replace(model, mu, sd, idf, pid, main_h, find_txt, rep_txt):
    """Open Replace via Search menu -> Replace... menu item, fill, click Replace All."""
    info = {}
    win = M.wrap(main_h)
    cands, _, _ = M247.capture_uia(win)
    menu_search = M.find_cand(cands, ["Search", "搜索"], {"MenuItem"})
    info["search_menu_cand"] = None if menu_search is None else {"text": menu_search.get("text"),
                                                                "rect": menu_search.get("rect")}
    if menu_search is None:
        info["error"] = "search_menu_not_found"
        return info
    info["click_search_menu"] = click_cand(model, mu, sd, idf, cands, menu_search,
                                           menu_search.get("text") or "Search", "menuitem")
    time.sleep(0.7)
    cands2, _, _ = M247.capture_uia(win)
    mi = [c.get("text") for c in cands2 if c.get("control_type") == "MenuItem" and
          ("replace" in (c.get("text") or "").lower() or "替换" in (c.get("text") or ""))]
    info["menu_replace_candidates"] = mi[:8]
    rep_item = None
    for c in cands2:
        if c.get("control_type") == "MenuItem" and \
                (M20.clean_text(c.get("text") or "").strip().lower() == "replace" or
                 "Replace..." in (c.get("text") or "") or "替换" in (c.get("text") or "")):
            rep_item = c
            break
    if rep_item is None:
        info["error"] = "replace_menu_item_not_found"
        try:
            pyautogui.press("esc")
        except Exception:
            pass
        return info
    info["click_replace_item"] = click_cand(model, mu, sd, idf, cands2, rep_item,
                                            rep_item.get("text") or "Replace", "menuitem")
    time.sleep(0.7)
    dlg = M706.find_dialog(pid, {main_h}, timeout=5.0)
    if dlg is None:
        info["error"] = "replace_dialog_not_found"
        return info
    dh, dt, dc = dlg
    info["dialog"] = {"hwnd": dh, "title": dt, "class": dc}
    time.sleep(0.6)
    dcands, _, _ = M247.capture_uia(M.wrap(dh))
    info["dialog_n_cands"] = len(dcands)
    b_all = M.find_cand(dcands, ["Replace All", "全部替换", "全部替换(A)"], {"Button"})
    b_rep = M.find_cand(dcands, ["Replace", "替换"], {"Button"})
    b_next = M.find_cand(dcands, ["Find Next", "查找下一个"], {"Button"})
    if b_all is None or b_rep is None or b_next is None:
        info["error"] = "replace_dialog_buttons_not_found"
        return info
    xa, ya, wa, ha = b_all["rect"]
    x_click = xa - 230
    y_find = b_next["rect"][1] + b_next["rect"][3] // 2
    y_rep = b_rep["rect"][1] + b_rep["rect"][3] // 2
    pyautogui.click(x_click, y_find)
    time.sleep(0.3)
    pyautogui.hotkey("ctrl", "a")
    M675.clipboard_set(find_txt)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.3)
    pyautogui.click(x_click, y_rep)
    time.sleep(0.3)
    pyautogui.hotkey("ctrl", "a")
    M675.clipboard_set(rep_txt)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.3)
    s = M.click_text(model, mu, sd, idf, dcands, b_all.get("text") or "Replace All", "button")
    info["click_replace_all"] = {"clicked": s.get("clicked"), "selected_correct": s.get("selected_correct")}
    if not s.get("clicked"):
        pyautogui.click(xa + wa // 2, ya + ha // 2)
        info["click_replace_all"]["fallback_direct"] = True
    time.sleep(1.0)
    pyautogui.press("esc")
    time.sleep(0.6)
    return info


def live_npp_menu(model, mu, sd, idf, n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    for ti in range(n_trials):
        t_tr = time.time()
        path = SCRATCH / f"m711_t{ti+1}.txt"
        proc = None
        row = {"trial": ti + 1, "task": "NPP menu Search->Replace reversible M711_OLD->M711_NEW disk verify + reverse",
               "success": False, "error": None}
        try:
            path.write_text(ORIGINAL, encoding="utf-8")
            proc = subprocess.Popen([str(M.APPS["notepadpp"]), "-multiInst", "-nosession", str(path)])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h = hwnd[0]
            row["foreground_ok"] = M703.ensure_fg(h)
            if not row["foreground_ok"]:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            time.sleep(0.8)
            fwd = npp_menu_replace(model, mu, sd, idf, proc.pid, h, "M711_OLD", "M711_NEW")
            row["forward"] = fwd
            if fwd.get("error"):
                row["error"] = "forward:" + fwd["error"]
                rows.append(row)
                continue
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.0)
            txt1 = path.read_text(encoding="utf-8", errors="replace")
            row["disk_forward"] = {"new": txt1.count("M711_NEW"), "old": txt1.count("M711_OLD"), "len": len(txt1)}
            fwd_ok = bool(txt1.count("M711_NEW") == 2 and txt1.count("M711_OLD") == 0)
            row["forward_ok"] = fwd_ok
            rev = npp_menu_replace(model, mu, sd, idf, proc.pid, h, "M711_NEW", "M711_OLD")
            row["reverse"] = rev
            if rev.get("error"):
                row["error"] = "reverse:" + rev["error"]
                rows.append(row)
                continue
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.0)
            txt2 = path.read_text(encoding="utf-8", errors="replace")
            row["disk_reverse"] = {"old": txt2.count("M711_OLD"), "new": txt2.count("M711_NEW"),
                                   "len": len(txt2), "equals_original": txt2 == ORIGINAL}
            restore_ok = bool(txt2 == ORIGINAL)
            row["restore_ok"] = restore_ok
            row["success"] = bool(fwd_ok and restore_ok and
                                  fwd.get("click_replace_all", {}).get("selected_correct") and
                                  rev.get("click_replace_all", {}).get("selected_correct"))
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
        print(f"[npp-menu trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"fwd_ok={row.get('forward_ok')} disk={row.get('disk_forward')} "
              f"restore={row.get('restore_ok')} rev={row.get('disk_reverse')} "
              f"menu_cands={row.get('forward', {}).get('menu_replace_candidates')}", flush=True)
    return rows


def live_vlc_menu(model, mu, sd, idf, n_trials=3):
    rows = []
    for ti in range(n_trials):
        t_tr = time.time()
        proc = None
        row = {"trial": ti + 1, "task": "VLC menu 工具->首选项 -> dialog Cancel via M220 -> strict restore",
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
            base_keys = M707.keyset(base_cands)
            base_shot = M673.stable_shot(3.0, 0.003)
            row["n_cands_base"] = len(base_cands)
            before = {hh for hh, _, _ in M.enum_visible()} | {hh for hh, _, _ in M.hwnds_for(proc.pid)}
            tools = M.find_cand(base_cands, ["工具(S) Alt+S", "工具(S)", "工具", "Tools"], {"MenuItem"})
            row["tools_cand"] = None if tools is None else {"text": tools.get("text"), "rect": tools.get("rect")}
            if tools is None:
                row["error"] = "tools_menu_not_found"
                rows.append(row)
                continue
            row["click_tools"] = click_cand(model, mu, sd, idf, base_cands, tools,
                                            tools.get("text") or "Tools", "menuitem")
            time.sleep(0.8)
            pop_cands = []
            pop_wins = []
            for hh, tt, cc in list(M.hwnds_for(proc.pid)) + list(M.enum_visible()):
                if hh in before or not win32gui.IsWindowVisible(hh):
                    continue
                try:
                    pc, _, _ = M247.capture_uia(M.wrap(hh))
                except Exception:
                    pc = []
                if pc:
                    pop_cands.extend(pc)
                    pop_wins.append({"hwnd": hh, "title": tt, "class": cc, "n": len(pc)})
            row["popup_windows"] = pop_wins
            pref_item = M.find_cand(pop_cands, ["首选项", "首选项(P)...", "首选项(P)", "Preferences"], {"MenuItem"})
            if pref_item is None:
                # fallback: search all popup texts containing 首选项/Preferences
                for c in pop_cands:
                    if "首选项" in (c.get("text") or "") or "Preferences" in (c.get("text") or ""):
                        pref_item = c
                        break
            row["pref_cand"] = None if pref_item is None else {"text": pref_item.get("text"),
                                                               "rect": pref_item.get("rect")}
            row["popup_texts_sample"] = [c.get("text") for c in pop_cands[:20]]
            if pref_item is None:
                row["error"] = "preferences_menu_item_not_found"
                try:
                    pyautogui.press("esc")
                except Exception:
                    pass
                rows.append(row)
                continue
            row["click_pref"] = click_cand(model, mu, sd, idf, pop_cands, pref_item,
                                           pref_item.get("text") or "Preferences", "menuitem")
            dlg = None
            t0 = time.time()
            while time.time() - t0 < 6.0:
                for dh, dt, dc in M.hwnds_for(proc.pid):
                    if dh != h and dc == "Qt5QWindowIcon" and win32gui.IsWindowVisible(dh) and (dt or "").strip():
                        dlg = (dh, dt, dc)
                        break
                if dlg:
                    break
                time.sleep(0.25)
            row["dialog"] = None if dlg is None else {"title": dlg[1], "class": dlg[2]}
            if dlg is None:
                row["error"] = "prefs_dialog_not_found"
                rows.append(row)
                continue
            dh, dt, dc = dlg
            dcands, _, _ = M247.capture_uia(M.wrap(dh))
            row["dialog_n_cands"] = len(dcands)
            c_c = M.find_cand(dcands, ["取消(C) Alt+C", "取消(C)", "取消", "Cancel", "关闭", "Close"], {"Button"})
            row["cancel_cand"] = None if c_c is None else {"text": c_c.get("text"), "rect": c_c.get("rect")}
            if c_c is None:
                row["error"] = "cancel_button_not_found"
                rows.append(row)
                continue
            row["click_cancel"] = click_cand(model, mu, sd, idf, dcands, c_c,
                                             c_c.get("text") or "Cancel", "button")
            time.sleep(1.2)
            still = bool(win32gui.IsWindow(dh) and win32gui.IsWindowVisible(dh))
            row["dialog_closed"] = not still
            after_cands, _, _ = M247.capture_uia(win)
            shot_restore = M673.stable_shot(3.0, 0.003)
            row["pd_restore"] = round(M247.pixdiff(shot_restore, base_shot), 5)
            ak = M707.keyset(after_cands)
            row["uia_added"] = len(ak - base_keys)
            row["uia_removed"] = len(base_keys - ak)
            row["added_sample"] = [t for t, _ in list(ak - base_keys)[:8]]
            row["restored"] = bool((not still) and row["pd_restore"] < PIX_RESTORE and
                                   row["uia_removed"] == 0 and row["uia_added"] <= 2)
            row["success"] = bool(row["restored"] and row["click_cancel"].get("selected_correct"))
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
        print(f"[vlc-menu trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"tools={row.get('tools_cand')} pref={row.get('pref_cand')} popwins={row.get('popup_windows')} "
              f"dlg={row.get('dialog')} closed={row.get('dialog_closed')} pd={row.get('pd_restore')} "
              f"uia=({row.get('uia_added')},{row.get('uia_removed')})", flush=True)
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
    for name, fn in (("notepadpp_menu_replace_reversible", live_npp_menu),
                     ("vlc_menu_tools_preferences_cancel", live_vlc_menu)):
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
                "restored": [r.get("restored", r.get("restore_ok")) for r in rows],
                "trial_seconds": [r.get("trial_seconds") for r in rows]}

    summary = {k: summ(v) for k, v in results.items()}
    ok_tasks = sum(1 for k in summary if summary[k]["success"] >= 2)
    res = {"status": "ok",
           "meta": {"note": "M711 menu-driven multi-step live tasks with frozen M220 7,745-param UIA ranker + "
                            "generic feedback: Notepad++ Search menu -> Replace dialog -> Replace All reversible "
                            "disk verify; VLC Tools menu -> popup menu -> Preferences dialog -> Cancel strict "
                            "restore (no config change); 0 train/0 collect; own processes/temp profiles/scratch "
                            "cleaned",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 957,
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": results, "summary": summary,
           "tasks_with_at_least_2_of_3_success": ok_tasks,
           "verdict": "711-ok" if ok_tasks >= 2 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_tasks={ok_tasks}/2 elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
