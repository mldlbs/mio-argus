"""M712: VLC menu-driven Tools -> 偏好设置(P) Ctrl+P -> Preferences dialog ->
Cancel via frozen M220 7.7k ranker -> strict restore. Fixed Chinese label
matching ('偏好设置'). 0 training, desktop live, 3 trials.
Prereg: results/paper/M712_PREREG.md.
"""
import json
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
import m703_noncanvas_live_newapps as M703  # noqa: E402
import m707_live_suite_round2 as M707  # noqa: E402
import m711_menu_driven_live_tasks as M711  # noqa: E402

OUT = ROOT / "results/computer_use/m712_vlc_menu_preferences.json"
PIX_RESTORE = 0.05


def live_vlc_menu_fixed(model, mu, sd, idf, n_trials=3):
    rows = []
    for ti in range(n_trials):
        t_tr = time.time()
        proc = None
        row = {"trial": ti + 1,
               "task": "VLC menu 工具(S)->偏好设置(P) Ctrl+P -> Preferences dialog -> Cancel via M220 -> strict restore",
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
            before = {hh for hh, _, _ in M.hwnds_for(proc.pid)} | {hh for hh, _, _ in M.enum_visible()}
            tools = M.find_cand(base_cands, ["工具(S) Alt+S", "工具(S)", "工具", "Tools"], {"MenuItem"})
            row["tools_cand"] = None if tools is None else {"text": tools.get("text"), "rect": tools.get("rect")}
            if tools is None:
                row["error"] = "tools_menu_not_found"
                rows.append(row)
                continue
            row["click_tools"] = M711.click_cand(model, mu, sd, idf, base_cands, tools,
                                                tools.get("text") or "Tools", "menuitem")
            time.sleep(0.8)
            pop_cands = []
            pop_wins = []
            seen_h = set()
            for hh, tt, cc in list(M.hwnds_for(proc.pid)) + list(M.enum_visible()):
                if hh in before or hh in seen_h or not win32gui.IsWindowVisible(hh):
                    continue
                seen_h.add(hh)
                if "qt5qwindowpopup" not in (cc or "").lower():
                    continue
                try:
                    pc, _, _ = M247.capture_uia(M.wrap(hh))
                except Exception:
                    pc = []
                if pc:
                    pop_cands.extend(pc)
                    pop_wins.append({"hwnd": hh, "title": tt, "class": cc, "n": len(pc)})
            row["popup_windows"] = pop_wins
            row["popup_texts_sample"] = [c.get("text") for c in pop_cands[:15]]
            pref_item = None
            for c in pop_cands:
                t = (c.get("text") or "")
                if ("偏好设置" in t or "首选项" in t or "preferences" in t.lower()) and \
                        (c.get("control_type") in ("MenuItem", None, "") or True):
                    pref_item = c
                    break
            row["pref_cand"] = None if pref_item is None else {"text": pref_item.get("text"),
                                                               "rect": pref_item.get("rect"),
                                                               "type": pref_item.get("control_type")}
            if pref_item is None:
                row["error"] = "preferences_menu_item_not_found"
                try:
                    pyautogui.press("esc")
                except Exception:
                    pass
                rows.append(row)
                continue
            row["click_pref"] = M711.click_cand(model, mu, sd, idf, pop_cands, pref_item,
                                               pref_item.get("text") or "偏好设置", "menuitem")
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
            row["click_cancel"] = M711.click_cand(model, mu, sd, idf, dcands, c_c,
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
            row["success"] = bool(row["restored"] and row["click_cancel"].get("selected_correct") and
                                  row["click_pref"].get("selected_correct"))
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
              f"tools={row.get('click_tools')} pref={row.get('pref_cand')} click_pref={row.get('click_pref')} "
              f"dlg={row.get('dialog')} n={row.get('dialog_n_cands')} cancel={row.get('cancel_cand')} "
              f"closed={row.get('dialog_closed')} pd={row.get('pd_restore')} "
              f"uia=({row.get('uia_added')},{row.get('uia_removed')}) sec={row['trial_seconds']}", flush=True)
    return rows


def main():
    t_all = time.time()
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
    rows = live_vlc_menu_fixed(model, mu, sd, idf, 3)
    n = len(rows)
    ok = sum(1 for r in rows if r.get("success"))
    res = {"status": "ok",
           "meta": {"note": "M712 VLC menu-driven Tools -> 偏好设置(P) Ctrl+P -> Preferences dialog (Qt5QWindowIcon "
                            "non-empty title) -> Cancel via frozen M220 7,745-param ranker -> strict restore "
                            "(closed, pd<0.05, removed==0, added<=2 recorded); 0 train/0 collect; own VLC process "
                            "cleaned; Cancel only no config change",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 958,
                    "cleanup": {"own_processes_only": True, "explorer_touched": False,
                                "gimp_qgis_touched": False, "vlc_config_modified": False}},
           "results": rows,
           "summary": {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                       "errors": [r.get("error") for r in rows],
                       "restored": [r.get("restored") for r in rows],
                       "pd_restore": [r.get("pd_restore") for r in rows],
                       "uia": [[r.get("uia_added"), r.get("uia_removed")] for r in rows]},
           "verdict": "712-ok" if ok >= 2 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
