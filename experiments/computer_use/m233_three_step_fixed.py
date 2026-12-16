"""M233: fixed 3-step live closed loop menu -> item -> dialog -> click Cancel in dialog.

Prereg: results/paper/M233_PREREG.md
Fixes M232 instrument bug: enumerate all visible top-level hwnds for QGIS pid via
win32gui.EnumWindows + GetWindowThreadProcessId, wrap each hwnd with pywinauto UIA,
collect controls including dialog buttons; step3 instruction Click the 'Cancel' button.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import pyautogui  # noqa: E402

import candidate_bench as cb  # noqa: E402
import m220_paraphrase_policy as M20  # noqa: E402
import record_chain as RC  # noqa: E402

OUT = ROOT / "results/computer_use/m233_three_step_fixed.json"
TASKS = [
    ("Project", "Properties…"),
    ("Project", "Snapping Options…"),
    ("Settings", "Keyboard Shortcuts…"),
    ("Settings", "Interface Customization…"),
    ("Settings", "Options…"),
    ("Raster", "Raster Calculator…"),
]
MENU_WHITELIST = {"Project", "Edit", "View", "Layer", "Settings", "Plugins", "Vector",
                  "Raster", "Database", "Web", "Mesh", "Processing", "Help"}
ITEM_WHITELIST = {M20.clean_text(t[1]).lower() for t in TASKS}
SETTLE_S = 2.5


def dd_count(cands):
    n = 0
    for a in cands:
        r = a.get("rect") or [0, 0, 0, 0]
        cls = ((a.get("cls") or "") + " " + (a.get("control_type") or "")).lower()
        if "menuitem" in cls and r[1] > 50:
            n += 1
    return n


def esc_until_closed(base_dd):
    for _ in range(3):
        pyautogui.press("esc")
        time.sleep(0.25)
    time.sleep(0.25)
    try:
        from client import call
        call({"op": "close_dialogs"}, timeout=3)
    except Exception:
        pass
    obs = RC.qgis_observation()
    cands = cb.dedupe(obs.get("affordances") or [], [2560, 1440])
    return cands, dd_count(cands)


def norm_btn_text(s):
    return M20.clean_text(s or "").lower().replace("&", "").strip()


def qgis_hwnd_windows(pid):
    import win32gui
    import win32process
    windows = []

    def cb_(h, _):
        try:
            if not win32gui.IsWindowVisible(h):
                return True
            _, wp = win32process.GetWindowThreadProcessId(h)
            if wp != pid:
                return True
            l, t, r, b = win32gui.GetWindowRect(h)
            ww, hh = r - l, b - t
            if ww <= 2 or hh <= 2:
                return True
            windows.append({"handle": int(h),
                            "title": win32gui.GetWindowText(h) or "",
                            "cls": win32gui.GetClassName(h) or "",
                            "rect": [int(l), int(t), int(ww), int(hh)]})
        except Exception:
            pass
        return True

    win32gui.EnumWindows(cb_, None)
    return windows


def wrap_hwnd(h):
    from pywinauto import Desktop, Application
    try:
        w = Desktop(backend="uia").window(handle=h)
        _ = w.element_info.control_type
        return w
    except Exception:
        try:
            app = Application(backend="uia").connect(handle=h, timeout=5)
            w = app.window(handle=h)
            _ = w.element_info.control_type
            return w
        except Exception:
            return None


def all_qgis_candidates(pid):
    cts = {"Button", "CheckBox", "ComboBox", "Edit", "RadioButton", "TabItem",
           "ToolButton", "SplitButton", "MenuItem", "ListItem", "TreeItem"}
    out = []
    seen = set()
    windows = qgis_hwnd_windows(pid)
    for info in windows:
        hwnd = info["handle"]
        title = info["title"]
        w = wrap_hwnd(hwnd)
        if w is None:
            continue
        try:
            for c in w.descendants():
                try:
                    ct = c.element_info.control_type
                    if ct not in cts:
                        continue
                    text = (c.window_text() or "").strip()
                    if not text:
                        continue
                    rr = c.rectangle()
                    ww, hh = rr.width(), rr.height()
                    if ww < 4 or hh < 4:
                        continue
                    box = [int(rr.left), int(rr.top), int(ww), int(hh)]
                    key = (text, tuple(box))
                    if key in seen:
                        continue
                    seen.add(key)
                    out.append({"text": text, "rect": box, "cls": ct, "path": "",
                                "enabled": bool(c.is_enabled()), "kind": "uia",
                                "control_type": ct, "shortcut": "", "objectName": "",
                                "_win_title": title, "_win_handle": hwnd})
                except Exception:
                    continue
        except Exception:
            continue
    return out, windows


def main():
    t_all = time.time()
    from client import call
    try:
        ping0 = call({"op": "ping"}, timeout=3)
        print("[bridge]", ping0, flush=True)
        pid = int(ping0.get("pid"))
        call({"op": "close_dialogs"}, timeout=3)
    except Exception as e:
        print("[warn] bridge", e, flush=True)
        pid = None
    pyautogui.press("esc")
    time.sleep(0.4)
    qg = None
    for _ in range(20):
        qg = M20.find_qgis_window()
        if qg is not None:
            break
        time.sleep(1.0)
    if qg is None:
        raise SystemExit("no QGIS window")
    if pid is None:
        try:
            pid = int(qg.element_info.process_id)
        except Exception:
            pid = 18700
    M20.focus_qg(qg)
    print(f"[pid] qgis pid={pid}", flush=True)

    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    base_cands = M20.live_pool()
    base_dd = dd_count(base_cands)
    print(f"[base] pool={len(base_cands)} dropdown_items={base_dd}", flush=True)

    tasks_out = []
    aborted = False
    for ti, (menu, item) in enumerate(TASKS):
        t_task = time.time()
        cands0_all, dd0 = esc_until_closed(base_dd)
        M20.focus_qg(qg)
        instr1 = f"Click the '{menu}' menuitem"
        cands0 = []
        for a in cands0_all:
            r = a.get("rect") or [0, 0, 0, 0]
            cx = float(r[0]) + float(r[2]) / 2.0
            cy = float(r[1]) + float(r[3]) / 2.0
            if 0 <= cx < 2560 and 0 <= cy < 60:
                cands0.append(a)
        bi1, li1, ph1 = M20.score(model, mu, sd, idf, cands0, instr1)
        top1 = cands0[bi1]
        lex1 = cands0[li1]
        t1_text = (top1.get("text") or "").strip()
        t1_clean = M20.clean_text(t1_text).lower()
        r1 = top1.get("rect") or [0, 0, 0, 0]
        x1 = float(r1[0]) + float(r1[2]) / 2.0
        y1 = float(r1[1]) + float(r1[3]) / 2.0
        sel1 = (t1_clean == M20.clean_text(menu).lower())
        safe1 = (t1_text in MENU_WHITELIST or t1_clean in {m.lower() for m in MENU_WHITELIST}) and y1 <= 60
        menu_clicked = False
        menu_open = False
        dd_open = None
        cands_open = None
        if safe1:
            pyautogui.moveTo(x1, y1, duration=0.05)
            pyautogui.click(x1, y1)
            menu_clicked = True
            time.sleep(0.75)
            obs_open = RC.qgis_observation()
            cands_open = cb.dedupe(obs_open.get("affordances") or [], [2560, 1440])
            dd_open = dd_count(cands_open)
            menu_open = (dd_open > dd0)

        res2 = {"performed": False, "selected_correct": False, "safe_item": False,
                "dialog_opened": False, "new_windows": [], "restored": False}
        res3 = {"performed": False, "selected_correct": False, "safe_cancel": False,
                "top_text": None, "top_rect": None, "top_enabled": None,
                "target_candidates": [], "dialog_closed_by_cancel": False,
                "fallback_used": False, "new_windows_after": []}
        dialog_h = None
        dialog_opened = False
        new_wins = []
        if menu_open and cands_open:
            instr2 = f"Click the '{item}' menuitem"
            bi2, li2, ph2 = M20.score(model, mu, sd, idf, cands_open, instr2)
            top2 = cands_open[bi2]
            lex2 = cands_open[li2]
            t2_text = (top2.get("text") or "").strip()
            t2_clean = M20.clean_text(t2_text).lower()
            target_clean = M20.clean_text(item).lower()
            r2 = top2.get("rect") or [0, 0, 0, 0]
            x2 = float(r2[0]) + float(r2[2]) / 2.0
            y2 = float(r2[1]) + float(r2[3]) / 2.0
            sel2 = (t2_clean == target_clean)
            safe2 = (t2_clean in ITEM_WHITELIST) and (y2 > 45) and (0 <= x2 < 2560 and 0 <= y2 < 1440)
            matches = []
            for c in cands_open:
                ct = M20.clean_text(c.get("text") or "").lower()
                if ct == target_clean:
                    matches.append({"text": c.get("text"), "cls": c.get("cls"),
                                    "kind": c.get("kind"), "rect": c.get("rect"),
                                    "enabled": c.get("enabled")})
            wins_before2 = M20.visible_windows()
            if safe2:
                pyautogui.moveTo(x2, y2, duration=0.05)
                pyautogui.click(x2, y2)
                time.sleep(SETTLE_S)
                wins_after2 = M20.visible_windows()
                new_wins = M20.useful_new_windows(wins_before2, wins_after2)
                dialog_opened = len(new_wins) > 0
                if new_wins:
                    dialog_h = new_wins[0][0]
            res2 = {
                "performed": True, "instruction": instr2, "n_cands_open": len(cands_open),
                "model_top1_text": t2_text, "model_top1_rect": r2,
                "top_enabled": top2.get("enabled"), "target_candidates": matches,
                "lexical2_top1_text": (lex2.get("text") or "").strip(),
                "selected_correct": sel2,
                "lexical2_correct": ((lex2.get("text") or "").strip().lower() == item.lower()),
                "safe_item": safe2, "clicked": bool(safe2), "dialog_opened": dialog_opened,
                "wait_seconds": SETTLE_S,
                "new_windows": [{"title": w.get("title"), "cls": w.get("cls"),
                                 "w": w.get("w"), "h": w.get("h"), "handle": h}
                                for h, w in new_wins],
            }
            # ---- Step 3: click Cancel in open dialog via all-QGIS-window UIA candidate pool ----
            if dialog_opened:
                time.sleep(0.3)
                all_cands, qwins = all_qgis_candidates(pid)
                dedup_cands = cb.dedupe(all_cands, [2560, 1440])
                if len(dedup_cands) != len(all_cands):
                    dedup_cands = all_cands
                instr3 = "Click the 'Cancel' button"
                bi3, li3, ph3 = M20.score(model, mu, sd, idf, dedup_cands, instr3)
                top3 = dedup_cands[bi3]
                lex3 = dedup_cands[li3]
                t3_text = (top3.get("text") or "").strip()
                t3_clean = norm_btn_text(t3_text)
                r3 = top3.get("rect") or [0, 0, 0, 0]
                x3 = float(r3[0]) + float(r3[2]) / 2.0
                y3 = float(r3[1]) + float(r3[3]) / 2.0
                sel3 = (t3_clean == "cancel")
                safe3 = (t3_clean == "cancel") and (0 <= x3 < 2560 and 0 <= y3 < 1440)
                cancel_matches = []
                button_texts = []
                seen_bt = set()
                for c in dedup_cands:
                    ctlow = ((c.get("cls") or "") + " " + (c.get("control_type") or "")).lower()
                    if "button" in ctlow:
                        k = ((c.get("text") or "").strip(), c.get("_win_title"), c.get("enabled"))
                        if k not in seen_bt:
                            seen_bt.add(k)
                            button_texts.append({"text": c.get("text"), "enabled": c.get("enabled"),
                                                 "win_title": c.get("_win_title"),
                                                 "win_handle": c.get("_win_handle")})
                    if norm_btn_text(c.get("text") or "") == "cancel":
                        cancel_matches.append({"text": c.get("text"), "cls": c.get("cls"),
                                               "kind": c.get("kind"), "rect": c.get("rect"),
                                               "enabled": c.get("enabled"),
                                               "win_title": c.get("_win_title"),
                                               "win_handle": c.get("_win_handle")})
                clicked3 = False
                dialog_closed = False
                new_wins_after = []
                if safe3:
                    pyautogui.moveTo(x3, y3, duration=0.05)
                    pyautogui.click(x3, y3)
                    clicked3 = True
                    time.sleep(1.0)
                    wins_after3 = M20.visible_windows()
                    dialog_closed = (dialog_h is not None and dialog_h not in wins_after3)
                    # capture any new windows after step3 vs before step3 (for diagnostics)
                    new_wins_after = [(h, w) for h, w in wins_after3.items() if h not in wins_before2]
                res3 = {
                    "performed": True, "instruction": instr3, "n_cands_all_qgis": len(dedup_cands),
                    "qgis_windows": qwins,
                    "model_top1_text": t3_text, "model_top1_rect": r3,
                    "top_enabled": top3.get("enabled"), "target_candidates": cancel_matches,
                    "dialog_button_texts": button_texts,
                    "lexical2_top1_text": (lex3.get("text") or "").strip(),
                    "selected_correct": sel3, "safe_cancel": safe3, "clicked": clicked3,
                    "dialog_closed_by_cancel": bool(dialog_closed),
                    "new_windows_after": [{"title": w.get("title"), "cls": w.get("cls"),
                                           "handle": h} for h, w in new_wins_after],
                }
                if not dialog_closed:
                    # safe fallback: close dialog window(s) via WM_CLOSE + bridge close_dialogs
                    res3["fallback_used"] = True
                    for h, w in new_wins:
                        M20.close_hwnd(h)
                    try:
                        call({"op": "close_dialogs"}, timeout=3)
                    except Exception:
                        pass
                    time.sleep(0.5)
            else:
                # no dialog opened; close menu/restore
                pass
        # end step2/3; cleanup and restore
        for h, w in new_wins:
            # if dialog still open after failed/failed-step3, close safely
            pass
        cands_end, dd_end = esc_until_closed(base_dd)
        M20.focus_qg(qg)
        wins_end = M20.visible_windows()
        still = [(h, w.get("title"), w.get("cls")) for h, w in new_wins if h in wins_end]
        # ensure any lingering new dialog is closed
        if still:
            for h, _, _ in still:
                try:
                    M20.close_hwnd(h)
                except Exception:
                    pass
            try:
                call({"op": "close_dialogs"}, timeout=3)
            except Exception:
                pass
            time.sleep(0.4)
            wins_end = M20.visible_windows()
            still = [(h, w.get("title"), w.get("cls")) for h, w in new_wins if h in wins_end]
        try:
            ping = call({"op": "ping"}, timeout=3)
            ping_ok = bool(ping and ping.get("ok"))
        except Exception:
            ping_ok = False
        restored = (len(still) == 0) and (dd_end <= base_dd) and ping_ok
        res2["restored"] = restored
        res2["restore_leftover_windows"] = still
        res2["dropdown_after_restore"] = dd_end
        res3["restored"] = restored
        full_ok = bool(
            sel1 and safe1 and menu_clicked and menu_open and
            res2.get("performed") and res2.get("selected_correct") and
            res2.get("safe_item") and dialog_opened and
            res3.get("performed") and res3.get("selected_correct") and
            res3.get("safe_cancel") and res3.get("dialog_closed_by_cancel") and
            not res3.get("fallback_used", False) and restored
        )
        row = {
            "task": f"{menu} -> {item}", "menu": menu, "item": item,
            "step1_instruction": instr1,
            "step1": {
                "n_cands_all": len(cands0_all), "n_cands_menubar_filtered": len(cands0),
                "model_top1_text": t1_text, "model_top1_rect": r1,
                "click_point": [round(x1, 1), round(y1, 1)],
                "selected_correct": sel1, "safe_menubar": safe1, "clicked": menu_clicked,
                "lexical2_top1_text": (lex1.get("text") or "").strip(),
                "lexical2_correct": ((lex1.get("text") or "").strip().lower() == menu.lower()),
                "dropdown_before": dd0, "dropdown_open": dd_open, "menu_open_verified": menu_open,
            },
            "step2": res2, "step3": res3,
            "full_three_step_success": full_ok,
            "restored": restored,
            "task_seconds": round(time.time() - t_task, 2),
        }
        tasks_out.append(row)
        print(f"[{ti+1}/{len(TASKS)} {menu}->{item}] s1={t1_text!r}({sel1},open={menu_open}) | "
              f"s2={res2.get('model_top1_text')!r}({res2.get('selected_correct')},dlg={dialog_opened},"
              f"title={[w.get('title') for w in res2.get('new_windows', [])]}) | "
              f"s3 top={res3.get('model_top1_text')!r} sel={res3.get('selected_correct')} safe={res3.get('safe_cancel')} "
              f"enabled={res3.get('top_enabled')} closed={res3.get('dialog_closed_by_cancel')} "
              f"fallback={res3.get('fallback_used')} restored={restored} FULL={full_ok}", flush=True)
        if not restored:
            print("[abort] restoration failed; stopping remaining tasks", flush=True)
            aborted = True
            break

    n_tasks = len(tasks_out)
    full_success = sum(1 for r in tasks_out if r["full_three_step_success"])
    s1_sel = sum(1 for r in tasks_out if r["step1"]["selected_correct"])
    s1_open = sum(1 for r in tasks_out if r["step1"]["menu_open_verified"])
    s2_sel = sum(1 for r in tasks_out if r.get("step2", {}).get("selected_correct"))
    s2_open = sum(1 for r in tasks_out if r.get("step2", {}).get("dialog_opened"))
    s3_sel = sum(1 for r in tasks_out if r.get("step3", {}).get("selected_correct"))
    s3_closed = sum(1 for r in tasks_out if r.get("step3", {}).get("dialog_closed_by_cancel"))
    restored_n = sum(1 for r in tasks_out if r.get("restored"))
    if restored_n != n_tasks:
        verdict = "fail"
    elif full_success >= 5:
        verdict = "strong"
    elif full_success == 4:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "meta": {
            "tasks_defined": len(TASKS), "tasks_run": n_tasks, "aborted": aborted,
            "seconds": round(time.time() - t_all, 1),
            "model_train_rows": n_rows, "model_train_variants": n_variants,
            "model_params": 7745, "base_pool": len(base_cands), "base_dropdown": base_dd,
            "settle_seconds": SETTLE_S, "qgis_pid": pid,
            "note": "3-step live loop: menubar-filtered step1, 2.5s dialog settle step2, step3 all-QGIS-process UIA "
                    "controls instruction Click the 'Cancel' button, whitelist clean_text=='cancel', verify dialog "
                    "window disappears; fallback close only if step3 fails; deterministic M220 refit",
        },
        "summary": {
            "n_tasks": n_tasks, "full_three_step_success": full_success,
            "full_three_step_rate": round(full_success / max(n_tasks, 1), 4),
            "step1_selected": s1_sel, "step1_menu_open": s1_open,
            "step2_selected": s2_sel, "step2_dialog_opened": s2_open,
            "step3_cancel_selected": s3_sel, "step3_dialog_closed_by_cancel": s3_closed,
            "restored": restored_n, "verdict": verdict,
            "strong_ge_5_of_6": bool(full_success >= 5 and restored_n == n_tasks),
            "partial_4_of_6": bool(full_success == 4 and restored_n == n_tasks),
            "fail_le_3": bool(full_success <= 3 or restored_n != n_tasks),
        },
        "tasks": tasks_out,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
