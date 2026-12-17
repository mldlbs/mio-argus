"""M237: 4-step sequential live closed loop menu A -> item -> dialog -> 取消 -> menu B.

Prereg: results/paper/M237_PREREG.md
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
import m236_dialog_scoped_close as M36  # noqa: E402
import record_chain as RC  # noqa: E402

OUT = ROOT / "results/computer_use/m237_four_step_loop.json"
TASKS = [
    ("Project", "Properties…", "Settings"),
    ("Layer", "Embed Layers and Groups…", "Project"),
    ("Settings", "Interface Customization…", "Raster"),
    ("Settings", "Options…", "Layer"),
    ("Raster", "Raster Calculator…", "Settings"),
]
MENU_WHITELIST = {"Project", "Edit", "View", "Layer", "Settings", "Plugins", "Vector",
                  "Raster", "Database", "Web", "Mesh", "Processing", "Help"}
ITEM_WHITELIST = {M20.clean_text(t[1]).lower() for t in TASKS}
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
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    base_cands = M20.live_pool()
    base_dd = M36.dd_count(base_cands)
    print(f"[base] pool={len(base_cands)} dropdown_items={base_dd} pid={pid} pid_check={pid}", flush=True)

    tasks_out = []
    aborted = False
    for ti, (menu_a, item_a, menu_b) in enumerate(TASKS):
        t_task = time.time()
        cands0_all, dd0 = M36.esc_until_closed(base_dd)
        M20.focus_qg(qg)
        instr1 = f"Click the '{menu_a}' menuitem"
        c1 = menubar_filter(cands0_all)
        bi1, li1, ph1 = M20.score(model, mu, sd, idf, c1, instr1)
        top1 = c1[bi1]; lex1 = c1[li1]
        t1_text = (top1.get("text") or "").strip(); t1_clean = M36.norm_btn_text(t1_text)
        r1 = top1.get("rect") or [0, 0, 0, 0]
        x1 = float(r1[0]) + float(r1[2]) / 2.0; y1 = float(r1[1]) + float(r1[3]) / 2.0
        sel1 = (t1_clean == M36.norm_btn_text(menu_a))
        safe1 = (t1_text in MENU_WHITELIST or t1_clean in {m.lower() for m in MENU_WHITELIST}) and y1 <= 60
        menu_clicked = False; menu_open = False; dd_open = None; cands_open = None
        if safe1:
            pyautogui.moveTo(x1, y1, duration=0.05); pyautogui.click(x1, y1); menu_clicked = True
            time.sleep(0.75)
            obs_open = RC.qgis_observation()
            cands_open = cb.dedupe(obs_open.get("affordances") or [], [2560, 1440])
            dd_open = M36.dd_count(cands_open)
            menu_open = (dd_open > dd0)
        res1 = {"instruction": instr1, "n_cands_all": len(cands0_all), "n_cands_menubar": len(c1),
                "model_top1_text": t1_text, "model_top1_rect": r1, "click_point": [round(x1, 1), round(y1, 1)],
                "selected_correct": sel1, "safe_menubar": safe1, "clicked": menu_clicked,
                "lexical2_top1_text": (lex1.get("text") or "").strip(),
                "dropdown_before": dd0, "dropdown_open": dd_open, "menu_open_verified": menu_open}

        res2 = {"performed": False, "selected_correct": False, "safe_item": False,
                "dialog_opened": False, "new_windows": [], "restored": False}
        res3 = {"performed": False, "selected_correct": False, "safe_cancel": False,
                "model_top1_text": None, "model_top1_rect": None, "top_enabled": None,
                "target_candidates": [], "dialog_button_texts": [], "dialog_closed_by_cancel": False,
                "fallback_used": False, "qgis_windows": []}
        res4 = {"performed": False, "instruction": f"Click the '{menu_b}' menuitem",
                "selected_correct": False, "safe_menubar": False, "clicked": False,
                "menu_open_verified": False, "n_cands_menubar": 0, "model_top1_text": None,
                "model_top1_rect": None, "dropdown_after": None, "lexical2_top1_text": None}
        dialog_opened = False; new_wins = []; dialog_h = None
        if menu_open and cands_open:
            instr2 = f"Click the '{item_a}' menuitem"
            bi2, li2, ph2 = M20.score(model, mu, sd, idf, cands_open, instr2)
            top2 = cands_open[bi2]; lex2 = cands_open[li2]
            t2_text = (top2.get("text") or "").strip(); t2_clean = M20.clean_text(t2_text).lower()
            target2 = M20.clean_text(item_a).lower()
            r2 = top2.get("rect") or [0, 0, 0, 0]
            x2 = float(r2[0]) + float(r2[2]) / 2.0; y2 = float(r2[1]) + float(r2[3]) / 2.0
            sel2 = (t2_clean == target2)
            safe2 = (t2_clean in ITEM_WHITELIST) and (y2 > 45) and (0 <= x2 < 2560 and 0 <= y2 < 1440)
            matches = [{"text": c.get("text"), "enabled": c.get("enabled"), "cls": c.get("cls"),
                        "rect": c.get("rect")}
                       for c in cands_open if M20.clean_text(c.get("text") or "").lower() == target2]
            wins_before2 = M20.visible_windows()
            if safe2:
                pyautogui.moveTo(x2, y2, duration=0.05); pyautogui.click(x2, y2)
                time.sleep(SETTLE_S)
                wins_after2 = M20.visible_windows()
                new_wins = M20.useful_new_windows(wins_before2, wins_after2)
                dialog_opened = len(new_wins) > 0
                if new_wins:
                    dialog_h = new_wins[0][0]
            res2 = {"performed": True, "instruction": instr2, "n_cands_open": len(cands_open),
                    "model_top1_text": t2_text, "model_top1_rect": r2, "top_enabled": top2.get("enabled"),
                    "target_candidates": matches, "lexical2_top1_text": (lex2.get("text") or "").strip(),
                    "selected_correct": sel2, "safe_item": safe2, "clicked": bool(safe2),
                    "dialog_opened": dialog_opened, "wait_seconds": SETTLE_S,
                    "new_windows": [{"title": w.get("title"), "cls": w.get("cls"), "handle": h}
                                    for h, w in new_wins]}
            if dialog_opened:
                time.sleep(0.25)
                all_cands, qwins = M36.all_qgis_candidates(pid, only_hwnds={dialog_h} if dialog_h is not None else None)
                dedup = cb.dedupe(all_cands, [2560, 1440])
                if len(dedup) != len(all_cands):
                    dedup = all_cands
                instr3 = "Click the '取消' button"
                bi3, li3, ph3 = M20.score(model, mu, sd, idf, dedup, instr3)
                top3 = dedup[bi3]; lex3 = dedup[li3]
                t3_text = (top3.get("text") or "").strip(); t3_clean = M36.norm_btn_text(t3_text)
                r3 = top3.get("rect") or [0, 0, 0, 0]
                x3 = float(r3[0]) + float(r3[2]) / 2.0; y3 = float(r3[1]) + float(r3[3]) / 2.0
                sel3 = (t3_clean == "取消")
                safe3 = (t3_clean == "取消") and (0 <= x3 < 2560 and 0 <= y3 < 1440)
                cancel_matches = [{"text": c.get("text"), "cls": c.get("cls"), "rect": c.get("rect"),
                                   "enabled": c.get("enabled"), "win_title": c.get("_win_title"),
                                   "win_handle": c.get("_win_handle")}
                                  for c in dedup if M36.norm_btn_text(c.get("text") or "") == "取消"]
                buttons = []
                seen_bt = set()
                for c in dedup:
                    ctlow = ((c.get("cls") or "") + " " + (c.get("control_type") or "")).lower()
                    if "button" in ctlow:
                        k = ((c.get("text") or "").strip(), c.get("_win_title"), c.get("enabled"))
                        if k not in seen_bt:
                            seen_bt.add(k)
                            buttons.append({"text": c.get("text"), "enabled": c.get("enabled"),
                                            "win_title": c.get("_win_title")})
                clicked3 = False; dialog_closed = False
                if safe3:
                    pyautogui.moveTo(x3, y3, duration=0.05); pyautogui.click(x3, y3); clicked3 = True
                    time.sleep(1.0)
                    wins_after3 = M20.visible_windows()
                    dialog_closed = (dialog_h is not None and dialog_h not in wins_after3)
                res3 = {"performed": True, "instruction": instr3, "n_cands_all_qgis": len(dedup),
                        "qgis_windows": qwins, "model_top1_text": t3_text, "model_top1_rect": r3,
                        "top_enabled": top3.get("enabled"), "target_candidates": cancel_matches,
                        "dialog_button_texts": buttons,
                        "lexical2_top1_text": (lex3.get("text") or "").strip(),
                        "selected_correct": sel3, "safe_cancel": safe3, "clicked": clicked3,
                        "dialog_closed_by_cancel": bool(dialog_closed), "fallback_used": False}
                if not dialog_closed:
                    res3["fallback_used"] = True
                    for h, w in new_wins:
                        M20.close_hwnd(h)
                    try:
                        call({"op": "close_dialogs"}, timeout=3)
                    except Exception:
                        pass
                    time.sleep(0.4)
                # ---- Step 4: after cancel closed dialog, open a DIFFERENT menu B ----
                if dialog_closed and not res3["fallback_used"]:
                    M20.focus_qg(qg)
                    time.sleep(0.35)
                    obs4 = RC.qgis_observation()
                    cands4_all = cb.dedupe(obs4.get("affordances") or [], [2560, 1440])
                    c4 = menubar_filter(cands4_all)
                    instr4 = f"Click the '{menu_b}' menuitem"
                    bi4, li4, ph4 = M20.score(model, mu, sd, idf, c4, instr4)
                    top4 = c4[bi4]; lex4 = c4[li4]
                    t4_text = (top4.get("text") or "").strip(); t4_clean = M36.norm_btn_text(t4_text)
                    r4 = top4.get("rect") or [0, 0, 0, 0]
                    x4 = float(r4[0]) + float(r4[2]) / 2.0; y4 = float(r4[1]) + float(r4[3]) / 2.0
                    sel4 = (t4_clean == M36.norm_btn_text(menu_b))
                    safe4 = (t4_text in MENU_WHITELIST or t4_clean in {m.lower() for m in MENU_WHITELIST}) and y4 <= 60
                    clicked4 = False; open4 = False; dd4 = None
                    if safe4:
                        pyautogui.moveTo(x4, y4, duration=0.05); pyautogui.click(x4, y4); clicked4 = True
                        time.sleep(0.75)
                        obs4b = RC.qgis_observation()
                        cands4b = cb.dedupe(obs4b.get("affordances") or [], [2560, 1440])
                        dd4 = M36.dd_count(cands4b)
                        open4 = (dd4 > 0)
                    res4 = {"performed": True, "instruction": instr4, "n_cands_all": len(cands4_all),
                            "n_cands_menubar": len(c4), "model_top1_text": t4_text, "model_top1_rect": r4,
                            "click_point": [round(x4, 1), round(y4, 1)], "selected_correct": sel4,
                            "safe_menubar": safe4, "clicked": clicked4,
                            "lexical2_top1_text": (lex4.get("text") or "").strip(),
                            "dropdown_after": dd4, "menu_open_verified": open4}
        # cleanup and restore
        cands_end, dd_end = M36.esc_until_closed(base_dd)
        M20.focus_qg(qg)
        wins_end = M20.visible_windows()
        still = [(h, w.get("title")) for h, w in new_wins if h in wins_end]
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
            still = [(h, w.get("title")) for h, w in new_wins if h in wins_end]
        try:
            ping = call({"op": "ping"}, timeout=3)
            ping_ok = bool(ping and ping.get("ok"))
        except Exception:
            ping_ok = False
        restored = (len(still) == 0) and (dd_end <= base_dd) and ping_ok
        res2["restored"] = restored
        res3["restored"] = restored
        full4 = bool(
            sel1 and safe1 and menu_clicked and menu_open and
            res2.get("performed") and res2.get("selected_correct") and res2.get("safe_item") and dialog_opened and
            res3.get("performed") and res3.get("selected_correct") and res3.get("safe_cancel") and
            res3.get("dialog_closed_by_cancel") and not res3.get("fallback_used", False) and
            res4.get("performed") and res4.get("selected_correct") and res4.get("safe_menubar") and
            res4.get("menu_open_verified") and restored
        )
        row = {"task": f"{menu_a}->{item_a}->取消->{menu_b}", "menu_a": menu_a, "item_a": item_a, "menu_b": menu_b,
               "step1": res1, "step2": res2, "step3": res3, "step4": res4,
               "full_four_step_success": full4, "restored": restored,
               "task_seconds": round(time.time() - t_task, 2)}
        tasks_out.append(row)
        print(f"[{ti+1}/{len(TASKS)} {row['task']}] s1={res1['model_top1_text']!r}({res1['selected_correct']},open={res1['menu_open_verified']}) | "
              f"s2={res2.get('model_top1_text')!r}({res2.get('selected_correct')},dlg={res2.get('dialog_opened')}) | "
              f"s3={res3.get('model_top1_text')!r}({res3.get('selected_correct')},closed={res3.get('dialog_closed_by_cancel')}) | "
              f"s4={res4.get('model_top1_text')!r}({res4.get('selected_correct')},open={res4.get('menu_open_verified')}) | "
              f"restored={restored} FULL4={full4}", flush=True)
        if not restored:
            aborted = True
            break

    n_tasks = len(tasks_out)
    full = sum(1 for r in tasks_out if r["full_four_step_success"])
    s1s = sum(1 for r in tasks_out if r["step1"]["selected_correct"])
    s1o = sum(1 for r in tasks_out if r["step1"]["menu_open_verified"])
    s2s = sum(1 for r in tasks_out if r["step2"].get("selected_correct"))
    s2o = sum(1 for r in tasks_out if r["step2"].get("dialog_opened"))
    s3s = sum(1 for r in tasks_out if r["step3"].get("selected_correct"))
    s3c = sum(1 for r in tasks_out if r["step3"].get("dialog_closed_by_cancel"))
    s4s = sum(1 for r in tasks_out if r["step4"].get("selected_correct"))
    s4o = sum(1 for r in tasks_out if r["step4"].get("menu_open_verified"))
    rest = sum(1 for r in tasks_out if r.get("restored"))
    if rest != n_tasks:
        verdict = "fail"
    elif full >= 4:
        verdict = "strong"
    elif full == 3:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "meta": {
            "tasks_defined": len(TASKS), "tasks_run": n_tasks, "aborted": aborted,
            "seconds": round(time.time() - t_all, 1), "pid": pid,
            "model_train_rows": n_rows, "model_train_variants": n_variants, "model_params": 7745,
            "base_pool": len(base_cands), "base_dropdown": base_dd,
            "note": "4-step loop: menubar-filtered menu A -> item dialog (2.5s) -> dialog-scoped 取消 closes -> "
                    "menubar-filtered different menu B opens; whitelist safety; restored; deterministic M220 refit",
        },
        "summary": {
            "n_tasks": n_tasks, "full_four_step_success": full,
            "full_four_step_rate": round(full / max(n_tasks, 1), 4),
            "step1_selected": s1s, "step1_menu_open": s1o,
            "step2_selected": s2s, "step2_dialog_opened": s2o,
            "step3_cancel_selected": s3s, "step3_dialog_closed_by_cancel": s3c,
            "step4_selected": s4s, "step4_menu_open_verified": s4o,
            "restored": rest, "verdict": verdict,
            "strong_ge_4_of_5": bool(full >= 4 and rest == n_tasks),
            "partial_3_of_5": bool(full == 3 and rest == n_tasks),
            "fail_le_2_of_5": bool(full <= 2 or rest != n_tasks),
        },
        "tasks": tasks_out,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
