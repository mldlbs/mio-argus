"""M239: 6-step two-dialog composition on 6 NEW safe pairs including file dialogs."""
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
import m236_dialog_scoped_close as M36  # noqa: E402
import record_chain as RC  # noqa: E402

OUT = ROOT / "results/computer_use/m239_six_step_new_pairs.json"
TASKS = [
    ("Project", "Open…", "Layer", "Embed Layers and Groups…"),
    ("Project", "Save As…", "Mesh", "Mesh Calculator…"),
    ("Layer", "Add from Layer Definition File…", "Raster", "Raster Calculator…"),
    ("Settings", "Interface Customization…", "Project", "Open…"),
    ("Mesh", "Mesh Calculator…", "Settings", "Options…"),
    ("Layer", "Embed Layers and Groups…", "Project", "Save As…"),
]
MENU_WHITELIST = {"Project", "Edit", "View", "Layer", "Settings", "Plugins", "Vector",
                  "Raster", "Database", "Web", "Mesh", "Processing", "Help"}
ITEM_WHITELIST = {M20.clean_text(t[1]).lower() for t in TASKS} | {M20.clean_text(t[3]).lower() for t in TASKS}
SETTLE_S = 2.5


def menubar_filter(cands):
    out = []
    for a in cands:
        r = a.get("rect") or [0, 0, 0, 0]
        cx = float(r[0]) + float(r[2]) / 2.0
        cy = float(r[1]) + float(r[3]) / 2.0
        if 0 <= cx < 2560 and 0 <= cy < 60:
            out.append(a)
    return out


def open_menu(qg, model, mu, sd, idf, menu, base_dd):
    M20.focus_qg(qg)
    obs = RC.qgis_observation()
    all_c = cb.dedupe(obs.get("affordances") or [], [2560, 1440])
    c = menubar_filter(all_c)
    instr = f"Click the '{menu}' menuitem"
    bi, li, ph = M20.score(model, mu, sd, idf, c, instr)
    top = c[bi]
    lex = c[li]
    txt = (top.get("text") or "").strip()
    clean = M36.norm_btn_text(txt)
    r = top.get("rect") or [0, 0, 0, 0]
    x = float(r[0]) + float(r[2]) / 2.0
    y = float(r[1]) + float(r[3]) / 2.0
    sel = (clean == M36.norm_btn_text(menu))
    safe = (txt in MENU_WHITELIST or clean in {m.lower() for m in MENU_WHITELIST}) and y <= 60
    clicked = False
    opened = False
    dd_after = None
    cands_open = None
    if safe:
        pyautogui.moveTo(x, y, duration=0.05)
        pyautogui.click(x, y)
        clicked = True
        time.sleep(0.75)
        obs2 = RC.qgis_observation()
        cands_open = cb.dedupe(obs2.get("affordances") or [], [2560, 1440])
        dd_after = M36.dd_count(cands_open)
        opened = (dd_after > 0)
    res = {"performed": True, "instruction": instr, "n_cands_all": len(all_c),
           "n_cands_menubar": len(c),
           "model_top1_text": txt, "model_top1_rect": r, "click_point": [round(x, 1), round(y, 1)],
           "selected_correct": sel, "safe_menubar": safe, "clicked": clicked,
           "lexical2_top1_text": (lex.get("text") or "").strip(),
           "dropdown_after": dd_after, "menu_open_verified": opened}
    return res, cands_open


def open_dialog_from_menu(model, mu, sd, idf, cands_open, item):
    instr = f"Click the '{item}' menuitem"
    bi, li, ph = M20.score(model, mu, sd, idf, cands_open, instr)
    top = cands_open[bi]
    lex = cands_open[li]
    txt = (top.get("text") or "").strip()
    clean = M20.clean_text(txt).lower()
    target = M20.clean_text(item).lower()
    r = top.get("rect") or [0, 0, 0, 0]
    x = float(r[0]) + float(r[2]) / 2.0
    y = float(r[1]) + float(r[3]) / 2.0
    sel = (clean == target)
    safe = (clean in ITEM_WHITELIST) and (y > 45) and (0 <= x < 2560 and 0 <= y < 1440)
    wins_before = M20.visible_windows()
    new_wins = []
    dialog_opened = False
    dialog_h = None
    if safe:
        pyautogui.moveTo(x, y, duration=0.05)
        pyautogui.click(x, y)
        time.sleep(SETTLE_S)
        wins_after = M20.visible_windows()
        new_wins = M20.useful_new_windows(wins_before, wins_after)
        dialog_opened = len(new_wins) > 0
        if new_wins:
            # choose largest-area new window as primary (file dialogs can create transient helper windows)
            dialog_h = max(new_wins, key=lambda hw: (hw[1].get("w", 0) or 0) * (hw[1].get("h", 0) or 0))[0]
    targets = [{"text": c.get("text"), "enabled": c.get("enabled"), "cls": c.get("cls"),
                "rect": c.get("rect")}
               for c in cands_open if M20.clean_text(c.get("text") or "").lower() == target]
    res = {"performed": True, "instruction": instr, "n_cands_open": len(cands_open), "model_top1_text": txt,
           "model_top1_rect": r, "top_enabled": top.get("enabled"), "target_candidates": targets,
           "lexical2_top1_text": (lex.get("text") or "").strip(), "selected_correct": sel,
           "safe_item": safe, "clicked": bool(safe), "dialog_opened": dialog_opened,
           "wait_seconds": SETTLE_S,
           "new_windows": [{"title": w.get("title"), "cls": w.get("cls"), "handle": h}
                           for h, w in new_wins]}
    return res, dialog_opened, new_wins, dialog_h


def cancel_dialog(pid, dialog_h, new_wins, call):
    if dialog_h is None or not new_wins:
        return {"performed": False, "selected_correct": False, "safe_cancel": False,
                "dialog_closed_by_cancel": False, "fallback_used": False, "restored": False}
    time.sleep(0.25)
    scope_handles = {h for h, _ in new_wins}
    all_cands, qwins = M36.all_qgis_candidates(pid, only_hwnds=scope_handles)
    dedup = cb.dedupe(all_cands, [2560, 1440])
    if len(dedup) != len(all_cands):
        dedup = all_cands
    if not dedup:
        res = {"performed": True, "instruction": "Click the '取消' button", "n_cands_all_qgis": 0,
               "qgis_windows": qwins, "model_top1_text": None, "model_top1_rect": None,
               "top_enabled": None, "target_candidates": [], "dialog_button_texts": [],
               "lexical2_top1_text": None, "selected_correct": False, "safe_cancel": False,
               "clicked": False, "dialog_closed_by_cancel": False, "fallback_used": True,
               "error": "empty_candidate_pool"}
        for h, w in new_wins:
            M20.close_hwnd(h)
        try:
            call({"op": "close_dialogs"}, timeout=3)
        except Exception:
            pass
        time.sleep(0.4)
        return res
    instr = "Click the '取消' button"
    bi, li, ph = M20.score(MODEL_CTX["model"], MODEL_CTX["mu"], MODEL_CTX["sd"], MODEL_CTX["idf"], dedup, instr)
    top = dedup[bi]
    lex = dedup[li]
    txt = (top.get("text") or "").strip()
    clean = M36.norm_btn_text(txt)
    r = top.get("rect") or [0, 0, 0, 0]
    x = float(r[0]) + float(r[2]) / 2.0
    y = float(r[1]) + float(r[3]) / 2.0
    sel = (clean == "取消")
    safe = (clean == "取消") and (0 <= x < 2560 and 0 <= y < 1440)
    targets = [{"text": c.get("text"), "cls": c.get("cls"), "rect": c.get("rect"),
                "enabled": c.get("enabled"), "win_title": c.get("_win_title"),
                "win_handle": c.get("_win_handle")}
               for c in dedup if M36.norm_btn_text(c.get("text") or "") == "取消"]
    buttons = []
    seen = set()
    for c in dedup:
        ctlow = ((c.get("cls") or "") + " " + (c.get("control_type") or "")).lower()
        if "button" in ctlow:
            k = ((c.get("text") or "").strip(), c.get("_win_title"), c.get("enabled"))
            if k not in seen:
                seen.add(k)
                buttons.append({"text": c.get("text"), "enabled": c.get("enabled"),
                                "win_title": c.get("_win_title")})
    clicked = False
    closed = False
    if safe:
        pyautogui.moveTo(x, y, duration=0.05)
        pyautogui.click(x, y)
        clicked = True
        time.sleep(1.0)
        wins_after = M20.visible_windows()
        closed = all(h not in wins_after for h, _ in new_wins)
    res = {"performed": True, "instruction": instr, "n_cands_all_qgis": len(dedup),
           "qgis_windows": qwins, "model_top1_text": txt, "model_top1_rect": r,
           "top_enabled": top.get("enabled"), "target_candidates": targets,
           "dialog_button_texts": buttons, "lexical2_top1_text": (lex.get("text") or "").strip(),
           "selected_correct": sel, "safe_cancel": safe, "clicked": clicked,
           "dialog_closed_by_cancel": bool(closed), "fallback_used": False}
    if not closed:
        res["fallback_used"] = True
        for h, w in new_wins:
            M20.close_hwnd(h)
        try:
            call({"op": "close_dialogs"}, timeout=3)
        except Exception:
            pass
        time.sleep(0.4)
    return res


MODEL_CTX = {}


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
        pid = int(qg.element_info.process_id)
    M20.focus_qg(qg)
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    MODEL_CTX.update({"model": model, "mu": mu, "sd": sd, "idf": idf})
    base_cands = M20.live_pool()
    base_dd = M36.dd_count(base_cands)
    print(f"[base] pool={len(base_cands)} dropdown_items={base_dd} pid={pid}", flush=True)

    tasks_out = []
    aborted = False
    for ti, (menu_a, item_a, menu_b, item_b) in enumerate(TASKS):
        t_task = time.time()
        M36.esc_until_closed(base_dd)
        M20.focus_qg(qg)
        res1, cands_open_a = open_menu(qg, model, mu, sd, idf, menu_a, base_dd)
        res2 = {"performed": False, "selected_correct": False, "safe_item": False,
                "dialog_opened": False, "new_windows": [], "restored": False}
        res3 = {"performed": False, "selected_correct": False, "safe_cancel": False,
                "dialog_closed_by_cancel": False, "fallback_used": False, "restored": False}
        res4 = {"performed": False, "selected_correct": False, "safe_menubar": False,
                "clicked": False, "menu_open_verified": False}
        res5 = {"performed": False, "selected_correct": False, "safe_item": False,
                "dialog_opened": False, "new_windows": [], "restored": False}
        res6 = {"performed": False, "selected_correct": False, "safe_cancel": False,
                "dialog_closed_by_cancel": False, "fallback_used": False, "restored": False}
        wins_a = []
        wins_b = []
        dialog_a = False
        dialog_b = False
        if res1["menu_open_verified"] and cands_open_a:
            res2, dialog_a, wins_a, dh_a = open_dialog_from_menu(model, mu, sd, idf, cands_open_a, item_a)
            if dialog_a:
                res3 = cancel_dialog(pid, dh_a, wins_a, call)
                if res3.get("dialog_closed_by_cancel") and not res3.get("fallback_used"):
                    M20.focus_qg(qg)
                    time.sleep(0.35)
                    res4, cands_open_b = open_menu(qg, model, mu, sd, idf, menu_b, base_dd)
                    if res4.get("menu_open_verified") and cands_open_b:
                        res5, dialog_b, wins_b, dh_b = open_dialog_from_menu(model, mu, sd, idf, cands_open_b, item_b)
                        if dialog_b:
                            res6 = cancel_dialog(pid, dh_b, wins_b, call)
        # cleanup and restore
        M36.esc_until_closed(base_dd)
        M20.focus_qg(qg)
        all_wins = list(wins_a) + list(wins_b)
        wins_end = M20.visible_windows()
        still = [(h, w.get("title")) for h, w in all_wins if h in wins_end]
        if still:
            for h, _ in still:
                try:
                    M20.close_hwnd(h)
                except Exception:
                    pass
            try:
                call({"op": "close_dialogs"}, timeout=3)
            except Exception:
                pass
            time.sleep(0.35)
            wins_end = M20.visible_windows()
            still = [(h, w.get("title")) for h, w in all_wins if h in wins_end]
        try:
            ping = call({"op": "ping"}, timeout=3)
            ping_ok = bool(ping and ping.get("ok"))
        except Exception:
            ping_ok = False
        cands_end = M20.live_pool()
        dd_end = M36.dd_count(cands_end)
        restored = (len(still) == 0) and (dd_end <= base_dd) and ping_ok
        res2["restored"] = restored
        res3["restored"] = restored
        res5["restored"] = restored
        res6["restored"] = restored
        full6 = bool(
            res1["selected_correct"] and res1["safe_menubar"] and res1["clicked"] and res1["menu_open_verified"] and
            res2.get("performed") and res2.get("selected_correct") and res2.get("safe_item") and dialog_a and
            res3.get("performed") and res3.get("selected_correct") and res3.get("safe_cancel") and
            res3.get("dialog_closed_by_cancel") and not res3.get("fallback_used") and
            res4.get("performed") and res4.get("selected_correct") and res4.get("safe_menubar") and
            res4.get("menu_open_verified") and
            res5.get("performed") and res5.get("selected_correct") and res5.get("safe_item") and dialog_b and
            res6.get("performed") and res6.get("selected_correct") and res6.get("safe_cancel") and
            res6.get("dialog_closed_by_cancel") and not res6.get("fallback_used") and restored
        )
        row = {"task": f"{menu_a}->{item_a} + {menu_b}->{item_b}",
               "menu_a": menu_a, "item_a": item_a, "menu_b": menu_b, "item_b": item_b,
               "step1": res1, "step2": res2, "step3": res3,
               "step4": res4, "step5": res5, "step6": res6,
               "full_six_step_success": full6, "restored": restored,
               "task_seconds": round(time.time() - t_task, 2)}
        tasks_out.append(row)
        print(f"[{ti+1}/{len(TASKS)} {row['task']}] s1={res1['model_top1_text']!r}({res1['selected_correct']},open={res1['menu_open_verified']}) "
              f"s2={res2.get('model_top1_text')!r}({res2.get('selected_correct')},dlg={dialog_a}) "
              f"s3={res3.get('model_top1_text')!r}({res3.get('selected_correct')},closed={res3.get('dialog_closed_by_cancel')}) "
              f"s4={res4.get('model_top1_text')!r}({res4.get('selected_correct')},open={res4.get('menu_open_verified')}) "
              f"s5={res5.get('model_top1_text')!r}({res5.get('selected_correct')},dlg={dialog_b}) "
              f"s6={res6.get('model_top1_text')!r}({res6.get('selected_correct')},closed={res6.get('dialog_closed_by_cancel')}) "
              f"restored={restored} FULL6={full6}", flush=True)
        if not restored:
            aborted = True
            break

    n_tasks = len(tasks_out)
    full = sum(1 for r in tasks_out if r["full_six_step_success"])
    def cnt(step, key):
        return sum(1 for r in tasks_out if r.get(step, {}).get(key))
    rest = sum(1 for r in tasks_out if r.get("restored"))
    if rest != n_tasks:
        verdict = "fail"
    elif full >= 5:
        verdict = "strong"
    elif full == 4:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "meta": {
            "tasks_defined": len(TASKS), "tasks_run": n_tasks, "aborted": aborted,
            "seconds": round(time.time() - t_all, 1), "pid": pid,
            "model_train_rows": n_rows, "model_train_variants": n_variants, "model_params": 7745,
            "base_pool": len(base_cands), "base_dropdown": base_dd,
            "note": "6-step composed loop: menu A -> item A dialog -> 取消 closes A -> menu B -> item B dialog -> 取消 closes B; "
                    "menubar-filtered menu steps; 2.5s dialog settle; dialog-scoped UIA cancel buttons; restore checked",
        },
        "summary": {
            "n_tasks": n_tasks, "full_six_step_success": full,
            "full_six_step_rate": round(full / max(n_tasks, 1), 4),
            "step1_selected": cnt("step1", "selected_correct"), "step1_menu_open": cnt("step1", "menu_open_verified"),
            "step2_selected": cnt("step2", "selected_correct"), "step2_dialog_opened": cnt("step2", "dialog_opened"),
            "step3_cancel_selected": cnt("step3", "selected_correct"), "step3_dialog_closed": cnt("step3", "dialog_closed_by_cancel"),
            "step4_selected": cnt("step4", "selected_correct"), "step4_menu_open": cnt("step4", "menu_open_verified"),
            "step5_selected": cnt("step5", "selected_correct"), "step5_dialog_opened": cnt("step5", "dialog_opened"),
            "step6_cancel_selected": cnt("step6", "selected_correct"), "step6_dialog_closed": cnt("step6", "dialog_closed_by_cancel"),
            "restored": rest, "verdict": verdict,
            "strong_ge_5_of_6": bool(full >= 5 and rest == n_tasks),
            "partial_4_of_6": bool(full == 4 and rest == n_tasks),
            "fail_le_3_of_6": bool(full <= 3 or rest != n_tasks),
        },
        "tasks": tasks_out,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
