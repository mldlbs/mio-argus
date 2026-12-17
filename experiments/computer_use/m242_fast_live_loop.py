"""M242: integrate M241 optimized observer into live 3-step closed loop and time steps.

Prereg: results/paper/M242_PREREG.md
Uses fast_obs(qg,'targeted') for main observations; dialog-scoped per-hwnd UIA for step3.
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

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402

import candidate_bench as cb  # noqa: E402
import m220_paraphrase_policy as M20  # noqa: E402
import m236_dialog_scoped_close as M36  # noqa: E402
import m241_optimize_observer as M41  # noqa: E402

OUT = ROOT / "results/computer_use/m242_fast_live_loop.json"
TASKS = [
    ("Project", "Properties…"),
    ("Settings", "Custom Projections…"),
    ("Settings", "Interface Customization…"),
    ("Settings", "Options…"),
    ("Raster", "Raster Calculator…"),
]
MENU_WHITELIST = {"Project", "Edit", "View", "Layer", "Settings", "Plugins", "Vector",
                  "Raster", "Database", "Web", "Mesh", "Processing", "Help"}
ITEM_WHITELIST = {M20.clean_text(t[1]).lower() for t in TASKS}
SETTLE_S = 2.5


def pct(xs, q):
    return float(np.percentile(np.asarray(xs, dtype=np.float64), q))


def stat(xs):
    if not xs:
        return None
    return {"n": len(xs), "median": round(pct(xs, 50), 2), "mean": round(float(np.mean(xs)), 2),
            "p25": round(pct(xs, 25), 2), "p75": round(pct(xs, 75), 2),
            "min": round(float(min(xs)), 2), "max": round(float(max(xs)), 2)}


def esc_fast(qg, base_dd):
    for _ in range(3):
        pyautogui.press("esc")
        time.sleep(0.25)
    time.sleep(0.25)
    try:
        from client import call
        call({"op": "close_dialogs"}, timeout=3)
    except Exception:
        pass
    cands, _ms = M41.fast_obs(qg, "targeted")
    return cands, M36.dd_count(cands)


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
    qg = M20.find_qgis_window()
    if qg is None:
        raise SystemExit("no QGIS window")
    if pid is None:
        pid = int(qg.element_info.process_id)
    M20.focus_qg(qg)
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    base_cands, base_obs_ms = M41.fast_obs(qg, "targeted")
    base_dd = M36.dd_count(base_cands)
    print(f"[base] pool={len(base_cands)} dropdown={base_dd} obs={base_obs_ms:.1f}ms pid={pid}", flush=True)

    tasks_out = []
    all_active, all_obs, all_score = [], [], []
    aborted = False
    for ti, (menu, item) in enumerate(TASKS):
        t_task = time.time()
        cands0_all, dd0 = esc_fast(qg, base_dd)
        M20.focus_qg(qg)
        instr1 = f"Click the '{menu}' menuitem"
        # Step1 observation already included in esc_fast cands0_all? measure fresh observation for timing
        cands_all, obs1_ms = M41.fast_obs(qg, "targeted")
        c1 = M41.filter_mb(cands_all)
        t0 = time.perf_counter()
        bi1, li1, ph1 = M20.score(model, mu, sd, idf, c1, instr1)
        score1_ms = (time.perf_counter() - t0) * 1000.0
        top1 = c1[bi1] if c1 else {}
        lex1 = c1[li1] if c1 else {}
        t1_text = (top1.get("text") or "").strip()
        t1_clean = M36.norm_btn_text(t1_text)
        r1 = top1.get("rect") or [0, 0, 0, 0]
        x1 = float(r1[0]) + float(r1[2]) / 2.0
        y1 = float(r1[1]) + float(r1[3]) / 2.0
        sel1 = (t1_clean == M36.norm_btn_text(menu))
        safe1 = (t1_text in MENU_WHITELIST or t1_clean in {m.lower() for m in MENU_WHITELIST}) and y1 <= 60
        menu_clicked = False
        menu_open = False
        dd_open = None
        cands_open = None
        obs2_ms = None
        score2_ms = None
        if safe1:
            pyautogui.moveTo(x1, y1, duration=0.05)
            pyautogui.click(x1, y1)
            menu_clicked = True
            time.sleep(0.75)
            cands_open, obs2_ms = M41.fast_obs(qg, "targeted")
            dd_open = M36.dd_count(cands_open)
            menu_open = (dd_open > dd0)
        step1 = {"instruction": instr1, "obs_ms": round(obs1_ms, 2), "score_ms": round(score1_ms, 2),
                 "active_ms": round(obs1_ms + score1_ms, 2),
                 "n_cands_all": len(cands_all), "n_cands_menubar": len(c1),
                 "model_top1_text": t1_text, "model_top1_rect": r1,
                 "selected_correct": sel1, "safe_menubar": safe1, "clicked": menu_clicked,
                 "lexical2_top1_text": (lex1.get("text") or "").strip(),
                 "dropdown_before": dd0, "dropdown_open": dd_open, "menu_open_verified": menu_open}
        res2 = {"performed": False, "selected_correct": False, "safe_item": False,
                "dialog_opened": False, "new_windows": [], "restored": False,
                "obs_ms": None, "score_ms": None, "active_ms": None}
        res3 = {"performed": False, "selected_correct": False, "safe_cancel": False,
                "dialog_closed_by_cancel": False, "fallback_used": False, "restored": False,
                "obs_ms": None, "score_ms": None, "active_ms": None}
        dialog_opened = False
        new_wins = []
        dialog_h = None
        if menu_open and cands_open:
            instr2 = f"Click the '{item}' menuitem"
            t0 = time.perf_counter()
            bi2, li2, ph2 = M20.score(model, mu, sd, idf, cands_open, instr2)
            score2_ms = (time.perf_counter() - t0) * 1000.0
            top2 = cands_open[bi2]
            lex2 = cands_open[li2]
            t2_text = (top2.get("text") or "").strip()
            t2_clean = M20.clean_text(t2_text).lower()
            target2 = M20.clean_text(item).lower()
            r2 = top2.get("rect") or [0, 0, 0, 0]
            x2 = float(r2[0]) + float(r2[2]) / 2.0
            y2 = float(r2[1]) + float(r2[3]) / 2.0
            sel2 = (t2_clean == target2)
            safe2 = (t2_clean in ITEM_WHITELIST) and (y2 > 45) and (0 <= x2 < 2560 and 0 <= y2 < 1440)
            matches = [{"text": c.get("text"), "enabled": c.get("enabled"), "cls": c.get("cls"),
                        "rect": c.get("rect")}
                       for c in cands_open if M20.clean_text(c.get("text") or "").lower() == target2]
            wins_before2 = M20.visible_windows()
            if safe2:
                pyautogui.moveTo(x2, y2, duration=0.05)
                pyautogui.click(x2, y2)
                time.sleep(SETTLE_S)
                wins_after2 = M20.visible_windows()
                new_wins = M20.useful_new_windows(wins_before2, wins_after2)
                dialog_opened = len(new_wins) > 0
                if new_wins:
                    dialog_h = max(new_wins, key=lambda hw: (hw[1].get("w", 0) or 0) * (hw[1].get("h", 0) or 0))[0]
            res2 = {"performed": True, "instruction": instr2,
                    "obs_ms": round(obs2_ms or 0.0, 2),
                    "score_ms": round(score2_ms or 0.0, 2),
                    "active_ms": round((obs2_ms or 0.0) + (score2_ms or 0.0), 2),
                    "n_cands_open": len(cands_open), "model_top1_text": t2_text,
                    "model_top1_rect": r2, "top_enabled": top2.get("enabled"),
                    "target_candidates": matches, "lexical2_top1_text": (lex2.get("text") or "").strip(),
                    "selected_correct": sel2, "safe_item": safe2, "clicked": bool(safe2),
                    "dialog_opened": dialog_opened, "wait_seconds": SETTLE_S,
                    "new_windows": [{"title": w.get("title"), "cls": w.get("cls"), "handle": h}
                                    for h, w in new_wins]}
            if dialog_opened:
                time.sleep(0.25)
                t0 = time.perf_counter()
                all_cands, qwins = M36.all_qgis_candidates(pid, only_hwnds={dialog_h} if dialog_h is not None else None)
                dedup = cb.dedupe(all_cands, [2560, 1440])
                if len(dedup) != len(all_cands):
                    dedup = all_cands
                obs3_ms = (time.perf_counter() - t0) * 1000.0
                instr3 = "Click the '取消' button"
                t0 = time.perf_counter()
                if dedup:
                    bi3, li3, ph3 = M20.score(model, mu, sd, idf, dedup, instr3)
                    score3_ms = (time.perf_counter() - t0) * 1000.0
                    top3 = dedup[bi3]
                    lex3 = dedup[li3]
                    t3_text = (top3.get("text") or "").strip()
                    t3_clean = M36.norm_btn_text(t3_text)
                    r3 = top3.get("rect") or [0, 0, 0, 0]
                    x3 = float(r3[0]) + float(r3[2]) / 2.0
                    y3 = float(r3[1]) + float(r3[3]) / 2.0
                    sel3 = (t3_clean == "取消")
                    safe3 = (t3_clean == "取消") and (0 <= x3 < 2560 and 0 <= y3 < 1440)
                else:
                    score3_ms = (time.perf_counter() - t0) * 1000.0
                    top3 = lex3 = {}
                    t3_text = ""
                    t3_clean = ""
                    r3 = [0, 0, 0, 0]
                    x3 = y3 = 0.0
                    sel3 = False
                    safe3 = False
                cancel_matches = [{"text": c.get("text"), "cls": c.get("cls"), "rect": c.get("rect"),
                                   "enabled": c.get("enabled"), "win_title": c.get("_win_title")}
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
                clicked3 = False
                dialog_closed = False
                if safe3:
                    pyautogui.moveTo(x3, y3, duration=0.05)
                    pyautogui.click(x3, y3)
                    clicked3 = True
                    time.sleep(1.0)
                    wins_after3 = M20.visible_windows()
                    dialog_closed = all(h not in wins_after3 for h, _ in new_wins)
                res3 = {"performed": True, "instruction": instr3,
                        "obs_ms": round(obs3_ms, 2), "score_ms": round(score3_ms, 2),
                        "active_ms": round(obs3_ms + score3_ms, 2),
                        "n_cands_all_qgis": len(dedup), "qgis_windows": qwins,
                        "model_top1_text": t3_text, "model_top1_rect": r3,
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
        # cleanup and restore
        esc_fast(qg, base_dd)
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
        cands_end, _ = M41.fast_obs(qg, "targeted")
        dd_end = M36.dd_count(cands_end)
        restored = (len(still) == 0) and (dd_end <= base_dd) and ping_ok
        res2["restored"] = restored
        res3["restored"] = restored
        full3 = bool(
            sel1 and safe1 and menu_clicked and menu_open and
            res2.get("performed") and res2.get("selected_correct") and res2.get("safe_item") and dialog_opened and
            res3.get("performed") and res3.get("selected_correct") and res3.get("safe_cancel") and
            res3.get("dialog_closed_by_cancel") and not res3.get("fallback_used", False) and restored
        )
        for st in (step1, res2, res3):
            if st.get("active_ms") is not None:
                all_active.append(float(st["active_ms"]))
                all_obs.append(float(st.get("obs_ms") or 0.0))
                all_score.append(float(st.get("score_ms") or 0.0))
        row = {"task": f"{menu} -> {item}", "menu": menu, "item": item,
               "step1": step1, "step2": res2, "step3": res3,
               "full_three_step_success": full3, "restored": restored,
               "task_seconds": round(time.time() - t_task, 2)}
        tasks_out.append(row)
        print(f"[{ti+1}/{len(TASKS)} {menu}->{item}] s1={step1['model_top1_text']!r}({sel1},open={menu_open},a={step1['active_ms']}ms) | "
              f"s2={res2.get('model_top1_text')!r}({res2.get('selected_correct')},dlg={dialog_opened},a={res2.get('active_ms')}ms) | "
              f"s3={res3.get('model_top1_text')!r}({res3.get('selected_correct')},closed={res3.get('dialog_closed_by_cancel')},a={res3.get('active_ms')}ms) | "
              f"restored={restored} FULL3={full3}", flush=True)
        if not restored:
            aborted = True
            break

    n_tasks = len(tasks_out)
    full = sum(1 for r in tasks_out if r["full_three_step_success"])
    rest = sum(1 for r in tasks_out if r.get("restored"))
    active_stat = stat(all_active)
    obs_stat = stat(all_obs)
    score_stat = stat(all_score)
    step_type_stats = {}
    for key, name in (("step1", "menu_open"), ("step2", "dialog_open"), ("step3", "cancel_close")):
        xs = [float(r[key]["active_ms"]) for r in tasks_out if r.get(key, {}).get("active_ms") is not None]
        step_type_stats[name] = stat(xs)
    if rest != n_tasks or full < 4:
        verdict = "fail"
    elif active_stat["median"] <= 500.0:
        verdict = "strong"
    elif active_stat["median"] <= 1000.0:
        verdict = "partial"
    else:
        verdict = "fail"
    ref_shot = 2557.5
    ref_teacher = 83953.0
    res = {
        "meta": {
            "tasks_defined": len(TASKS), "tasks_run": n_tasks, "aborted": aborted,
            "seconds": round(time.time() - t_all, 1), "pid": pid,
            "model_train_rows": n_rows, "model_train_variants": n_variants, "model_params": 7745,
            "base_pool": len(base_cands), "base_dropdown": base_dd,
            "note": "M241 optimized observer fast_obs(qg,'targeted') integrated into live 3-step loop; "
                    "dialog-scoped per-hwnd UIA step3; active_ms=obs+feature+ranker per step (excludes fixed waits/clicks)",
        },
        "summary": {
            "n_tasks": n_tasks, "full_three_step_success": full,
            "full_three_step_rate": round(full / max(n_tasks, 1), 4),
            "step1_selected": sum(1 for r in tasks_out if r["step1"]["selected_correct"]),
            "step1_menu_open": sum(1 for r in tasks_out if r["step1"]["menu_open_verified"]),
            "step2_selected": sum(1 for r in tasks_out if r["step2"].get("selected_correct")),
            "step2_dialog_opened": sum(1 for r in tasks_out if r["step2"].get("dialog_opened")),
            "step3_selected": sum(1 for r in tasks_out if r["step3"].get("selected_correct")),
            "step3_closed": sum(1 for r in tasks_out if r["step3"].get("dialog_closed_by_cancel")),
            "restored": rest, "verdict": verdict,
            "active_ms_all_steps": active_stat, "obs_ms_all_steps": obs_stat,
            "score_ms_all_steps": score_stat, "active_ms_by_step_type": step_type_stats,
            "ratio_vs_8b_screenshot": round(ref_shot / active_stat["median"], 3) if active_stat else None,
            "ratio_vs_8b_candidate_teacher": round(ref_teacher / active_stat["median"], 2) if active_stat else None,
            "strong_success_ge_4_and_active_le_500": bool(full >= 4 and rest == n_tasks and active_stat and active_stat["median"] <= 500.0),
        },
        "tasks": tasks_out,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
