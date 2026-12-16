"""M231: step1 menubar-zone candidate filter + re-test M230 7 new safe tasks."""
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

import m220_paraphrase_policy as M20  # noqa: E402
import record_chain as RC  # noqa: E402

OUT = ROOT / "results/computer_use/m231_menubar_filtered_tasks.json"
TASKS = [
    ("Plugins", "Manage and Install Plugins…"),
    ("Layer", "Embed Layers and Groups…"),
    ("Layer", "Georeferencer…"),
    ("Raster", "Align Rasters…"),
    ("Mesh", "Mesh Calculator…"),
    ("Processing", "Model Designer…"),
    ("Processing", "History…"),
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
    cands = M20.cb.dedupe(obs.get("affordances") or [], [2560, 1440])
    return cands, dd_count(cands)


def main():
    t_all = time.time()
    from client import call
    try:
        print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
        call({"op": "close_dialogs"}, timeout=3)
    except Exception as e:
        print("[warn] bridge", e, flush=True)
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
    M20.focus_qg(qg)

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
        # M231 interface prior: step1 menubar instruction -> only menubar-zone candidates (center in screen, y<60)
        cands0 = []
        for a in cands0_all:
            r = a.get("rect") or [0, 0, 0, 0]
            cx = float(r[0]) + float(r[2]) / 2.0
            cy = float(r[1]) + float(r[3]) / 2.0
            if 0 <= cx < 2560 and 0 <= cy < 60:
                cands0.append(a)
        if not cands0:
            print(f"[warn] empty menubar candidate pool for {menu}", flush=True)
            continue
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
            cands_open = M20.cb.dedupe(obs_open.get("affordances") or [], [2560, 1440])
            dd_open = dd_count(cands_open)
            menu_open = (dd_open > dd0)
        res2 = {"performed": False, "selected_correct": False, "safe_item": False,
                "dialog_opened": False, "new_windows": [], "lexical2_correct": False,
                "model_top1_text": None, "lexical2_top1_text": None,
                "top_enabled": None, "target_candidates": []}
        dialog_opened = False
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
                                    "enabled": c.get("enabled"), "control_type": c.get("control_type")})
            wins_before2 = M20.visible_windows()
            new_wins = []
            if safe2:
                pyautogui.moveTo(x2, y2, duration=0.05)
                pyautogui.click(x2, y2)
                time.sleep(SETTLE_S)
                wins_after2 = M20.visible_windows()
                new_wins = M20.useful_new_windows(wins_before2, wins_after2)
                dialog_opened = len(new_wins) > 0
            res2 = {
                "performed": True, "instruction": instr2, "n_cands_open": len(cands_open),
                "model_top1_text": t2_text, "model_top1_rect": r2,
                "top_enabled": top2.get("enabled"),
                "target_candidates": matches,
                "lexical2_top1_text": (lex2.get("text") or "").strip(),
                "selected_correct": sel2,
                "lexical2_correct": ((lex2.get("text") or "").strip().lower() == item.lower()),
                "safe_item": safe2, "clicked": bool(safe2), "dialog_opened": dialog_opened,
                "wait_seconds": SETTLE_S,
                "new_windows": [{"title": w.get("title"), "cls": w.get("cls"),
                                 "w": w.get("w"), "h": w.get("h")} for _, w in new_wins],
            }
            for h, w in new_wins:
                M20.close_hwnd(h)
            try:
                call({"op": "close_dialogs"}, timeout=3)
            except Exception:
                pass
            time.sleep(0.3)
            M20.focus_qg(qg)
            wins_end = M20.visible_windows()
            still = [(h, w.get("title"), w.get("cls")) for h, w in new_wins if h in wins_end]
            cands_end, dd_end = esc_until_closed(base_dd)
            try:
                ping = call({"op": "ping"}, timeout=3)
                ping_ok = bool(ping and ping.get("ok"))
            except Exception:
                ping_ok = False
            restored = (len(still) == 0) and (dd_end <= base_dd) and ping_ok
            res2["restored"] = restored
            res2["restore_leftover_windows"] = still
            res2["dropdown_after_restore"] = dd_end
        else:
            cands_end, dd_end = esc_until_closed(base_dd)
            try:
                ping = call({"op": "ping"}, timeout=3)
                ping_ok = bool(ping and ping.get("ok"))
            except Exception:
                ping_ok = False
            restored = (dd_end <= base_dd) and ping_ok
            res2["restored"] = restored
            res2["restore_leftover_windows"] = []
            res2["dropdown_after_restore"] = dd_end

        full_ok = bool(sel1 and safe1 and menu_clicked and menu_open and
                       res2.get("performed") and res2.get("selected_correct") and
                       res2.get("safe_item") and dialog_opened and res2.get("restored"))
        row = {
            "task": f"{menu} -> {item}", "menu": menu, "item": item,
            "step1_instruction": instr1,
            "step1": {
                "n_cands_all": len(cands0_all), "n_cands_menubar_filtered": len(cands0),
                "menubar_candidate_texts": [(a.get("text") or "").strip() for a in cands0],
                "model_top1_text": t1_text, "model_top1_rect": r1,
                "click_point": [round(x1, 1), round(y1, 1)],
                "selected_correct": sel1, "safe_menubar": safe1, "clicked": menu_clicked,
                "lexical2_top1_text": (lex1.get("text") or "").strip(),
                "lexical2_correct": ((lex1.get("text") or "").strip().lower() == menu.lower()),
                "dropdown_before": dd0, "dropdown_open": dd_open, "menu_open_verified": menu_open,
            },
            "step2": res2,
            "full_two_step_success": full_ok,
            "restored": res2.get("restored", False),
            "task_seconds": round(time.time() - t_task, 2),
        }
        tasks_out.append(row)
        print(f"[{ti+1}/{len(TASKS)} {menu}->{item}] s1 top={t1_text!r} sel={sel1} open={menu_open} | "
              f"s2 top={res2.get('model_top1_text')!r} sel={res2.get('selected_correct')} "
              f"enabled={res2.get('top_enabled')} cands={[(c.get('enabled'), c.get('kind'), c.get('cls')) for c in res2.get('target_candidates', [])]} "
              f"dlg={dialog_opened} wait={SETTLE_S}s new={[w.get('title') for w in res2.get('new_windows', [])]} "
              f"restored={res2.get('restored')} FULL={full_ok}", flush=True)
        if not res2.get("restored", False):
            print("[abort] restoration failed; stopping remaining tasks", flush=True)
            aborted = True
            break

    n_tasks = len(tasks_out)
    full_success = sum(1 for r in tasks_out if r["full_two_step_success"])
    step1_sel = sum(1 for r in tasks_out if r["step1"]["selected_correct"])
    step1_open = sum(1 for r in tasks_out if r["step1"]["menu_open_verified"])
    step2_sel = sum(1 for r in tasks_out if r.get("step2", {}).get("selected_correct"))
    step2_open = sum(1 for r in tasks_out if r.get("step2", {}).get("dialog_opened"))
    restored_n = sum(1 for r in tasks_out if r.get("restored"))
    if restored_n != n_tasks:
        verdict = "fail"
    elif full_success >= 6:
        verdict = "strong"
    elif full_success == 5:
        verdict = "partial"
    else:
        verdict = "fail"
    previous_failures = []
    for r in tasks_out:
        if r["item"] in ("Properties…", "Custom Projections…"):
            enabled_vals = [c.get("enabled") for c in r.get("step2", {}).get("target_candidates", [])]
            previous_failures.append({
                "item": r["item"], "selected_correct": r.get("step2", {}).get("selected_correct"),
                "top_enabled": r.get("step2", {}).get("top_enabled"),
                "target_enabled_flags": enabled_vals,
                "dialog_opened": r.get("step2", {}).get("dialog_opened"),
                "new_windows": [w.get("title") for w in r.get("step2", {}).get("new_windows", [])],
                "classification": ("lazy_dialog_resolved_with_2.5s" if r.get("step2", {}).get("dialog_opened")
                                   else ("disabled_noop_item" if (r.get("step2", {}).get("top_enabled") is False or enabled_vals == [False])
                                         else "no_window_after_2.5s")),
            })
    res = {
        "meta": {
            "tasks_defined": len(TASKS), "tasks_run": n_tasks, "aborted": aborted,
            "seconds": round(time.time() - t_all, 1),
            "model_train_rows": n_rows, "model_train_variants": n_variants,
            "model_params": 7745, "base_pool": len(base_cands), "base_dropdown": base_dd,
            "settle_seconds": SETTLE_S,
            "note": "same 7 M230 new tasks; step1 candidates filtered to menubar zone (center in screen, y<60) before "
                    "ranking; deterministic M220 ranker recipe; step2 wait 2.5s; record enabled flags; verify dialog + restore",
            "m230_reference_full_success": 4,
        },
        "summary": {
            "n_tasks": n_tasks, "full_two_step_success": full_success,
            "full_two_step_rate": round(full_success / max(n_tasks, 1), 4),
            "step1_selected_correct": step1_sel, "step1_menu_open_verified": step1_open,
            "step2_selected_correct": step2_sel, "step2_dialog_opened": step2_open,
            "restored": restored_n, "verdict": verdict,
            "strong_ge_6_of_7": bool(full_success >= 6 and restored_n == n_tasks),
            "partial_5_of_7": bool(full_success == 5 and restored_n == n_tasks),
            "fail_le_4": bool(full_success <= 4 or restored_n != n_tasks),
            "previous_failures_classified": previous_failures,
            "m229_reference_full_success": 7,
        },
        "tasks": tasks_out,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
