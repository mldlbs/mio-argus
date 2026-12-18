"""M285: fresh-QGIS third interruption/Esc attempt with dual visible+UIA dialog detection.

Prereg: results/paper/M285_PREREG.md
Fresh QGIS restart to clear maximized/extra-candidate state; 5 stable tasks; policy opens
menu/dialog; inject ONE external Esc; poll cap2s; dual detection: visible_windows 100ms poll,
fallback UIA top-level window enumeration if no visible new window at 4s cap.
3rd interruption attempt: fail -> stop interruption route per section 5.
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
import m242_fast_live_loop as M42  # noqa: E402
import m264_buttononly_fixed_closure as M264  # noqa: E402

OUT = ROOT / "results/computer_use/m285_fresh_qgis_interruption.json"
TASKS = [
    ("Project", "Properties…"),
    ("Settings", "Custom Projections…"),
    ("Settings", "Options…"),
    ("Raster", "Raster Calculator…"),
    ("Project", "Snapping Options…"),
]
MENU_WHITELIST = M42.MENU_WHITELIST
ITEM_WHITELIST = {M20.clean_text(t[1]).lower() for t in TASKS}
ESC_CAP_S = 2.0
SETTLE_CAP_S = 4.0


def stat(xs):
    if not xs:
        return None
    a = np.asarray(xs, dtype=np.float64)
    return {"n": len(xs), "median": round(float(np.percentile(a, 50)), 2),
            "mean": round(float(a.mean()), 2),
            "p25": round(float(np.percentile(a, 25)), 2),
            "p75": round(float(np.percentile(a, 75)), 2),
            "min": round(float(a.min()), 2), "max": round(float(a.max()), 2)}


def uia_new_qgis_windows(pid, before_handles):
    """Dual detection fallback: visible UIA top-level windows for QGIS pid not in before handles."""
    from pywinauto import Desktop
    out = []
    try:
        for w in Desktop(backend="uia").windows(visible_only=True):
            try:
                if int(w.element_info.process_id) != pid:
                    continue
                h = int(w.handle)
                if h in before_handles:
                    continue
                r = w.rectangle()
                if r.width() < 40 or r.height() < 30:
                    continue
                cls = w.element_info.class_name or ""
                if "tooltip" in cls.lower():
                    continue
                out.append((h, {"title": w.window_text() or "", "cls": cls,
                                "w": int(r.width()), "h": int(r.height())}))
            except Exception:
                continue
    except Exception:
        pass
    return out


def evaluate_and_click(model, mu, sd, idf, cands, text, role, whitelist, min_y=0, max_y=1440):
    instr = f"Click the '{text}' {role}"
    t0 = time.perf_counter()
    bi, li, ph = M20.score(model, mu, sd, idf, cands, instr)
    score_ms = (time.perf_counter() - t0) * 1000.0
    top = cands[bi] if cands else {}
    lex = cands[li] if cands else {}
    txt = (top.get("text") or "").strip()
    clean = M20.clean_text(txt).lower()
    target_norm = M20.clean_text(text).lower()
    wh_norm = {M20.clean_text(w).lower() for w in whitelist}
    r = top.get("rect") or [0, 0, 0, 0]
    cx = float(r[0]) + float(r[2]) / 2.0
    cy = float(r[1]) + float(r[3]) / 2.0
    sel = (clean == target_norm)
    safe = bool(sel and clean in wh_norm and top.get("enabled", True) and
                (0 <= cx < 2560) and (min_y <= cy < max_y))
    clicked = False
    if safe:
        pyautogui.moveTo(cx, cy, duration=0.05)
        pyautogui.click(cx, cy)
        clicked = True
    return {"instruction": instr, "n_cands": len(cands), "model_top1_text": txt,
            "model_top1_rect": r, "top_enabled": top.get("enabled"),
            "top_class": top.get("class_name"), "top_control_type": top.get("control_type"),
            "click_point": [round(cx, 1), round(cy, 1)], "score_ms": round(score_ms, 2),
            "selected_correct": sel, "safe": safe, "clicked": clicked,
            "lexical2_top1_text": (lex.get("text") or "").strip()}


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
    print(f"[base] pool={len(base_cands)} dropdown={base_dd} targeted_obs={base_obs_ms:.1f}ms pid={pid}", flush=True)

    tasks_out = []
    ref_checks = []
    aborted = False
    for ti, (menu, item) in enumerate(TASKS):
        t_task = time.time()
        cands_clean, dd0 = M264.esc_fast_menu_cleanup(qg)
        M20.focus_qg(qg)
        # Step1 primary + reference
        cands_all, obs1_ms, br1_ms, uia1_ms = M264.fast_obs_menu(qg)
        c1 = M41.filter_mb(cands_all)
        ref1_all, ref1_ms = M41.fast_obs(qg, "targeted")
        ref1_mb = M41.filter_mb(ref1_all)
        ref1_top = None
        if ref1_mb:
            rbi1, _, _ = M20.score(model, mu, sd, idf, ref1_mb, f"Click the '{menu}' menuitem")
            ref1_top = (ref1_mb[rbi1].get("text") or "").strip()
        s1 = evaluate_and_click(model, mu, sd, idf, c1, menu, "menuitem", MENU_WHITELIST, 0, 60)
        ref_checks.append({
            "task": f"{menu} -> {item}", "step": 1,
            "primary_n_cands": len(c1), "ref_n_cands": len(ref1_mb),
            "primary_top1": s1["model_top1_text"], "ref_top1": ref1_top,
            "top1_match": bool(s1["model_top1_text"] == ref1_top),
            "primary_target_present": any(M20.clean_text(c.get("text") or "").lower() == M20.clean_text(menu).lower() for c in c1),
            "ref_obs_ms": round(ref1_ms, 2),
        })
        menu_open = False
        cands_open = []
        obs2_ms = 0.0
        settle_wait_s = None
        if s1["clicked"]:
            time.sleep(0.75)
            cands_open, obs2_ms, br2_ms, uia2_ms = M264.fast_obs_menu(qg)
            dd_open = M36.dd_count(cands_open)
            menu_open = bool(dd_open > dd0)
        ref2_all, ref2_ms = M41.fast_obs(qg, "targeted")
        ref2_top = None
        if ref2_all:
            rbi2, _, _ = M20.score(model, mu, sd, idf, ref2_all, f"Click the '{item}' menuitem")
            ref2_top = (ref2_all[rbi2].get("text") or "").strip()
        s2 = {"instruction": None, "selected_correct": False, "safe": False, "clicked": False}
        if menu_open:
            s2 = evaluate_and_click(model, mu, sd, idf, cands_open, item, "menuitem", ITEM_WHITELIST, 45, 1440)
            ref_checks.append({
                "task": f"{menu} -> {item}", "step": 2,
                "primary_n_cands": len(cands_open), "ref_n_cands": len(ref2_all),
                "primary_top1": s2["model_top1_text"], "ref_top1": ref2_top,
                "top1_match": bool(s2["model_top1_text"] == ref2_top),
                "primary_target_present": any(M20.clean_text(c.get("text") or "").lower() == M20.clean_text(item).lower() for c in cands_open),
                "ref_obs_ms": round(ref2_ms, 2),
            })
        dialog_opened = False
        new_wins = []
        dialog_h = None
        helper_new_windows = []
        dialog_detection_mode = "none"
        if s2.get("clicked"):
            wins_before2 = M20.visible_windows()
            t_poll = time.perf_counter()
            while True:
                wins_after2 = M20.visible_windows()
                new_wins = M20.useful_new_windows(wins_before2, wins_after2)
                if new_wins or (time.perf_counter() - t_poll) >= SETTLE_CAP_S:
                    break
                time.sleep(0.1)
            settle_wait_s = round(time.perf_counter() - t_poll, 2)
            if new_wins:
                dialog_detection_mode = "visible"
            else:
                uia_new = uia_new_qgis_windows(pid, set(wins_before2.keys()))
                main_h = None
                try:
                    main_h = int(qg.handle)
                except Exception:
                    pass
                uia_new = [(h, w) for h, w in uia_new if h != main_h]
                if uia_new:
                    new_wins = uia_new
                    dialog_detection_mode = "uia"
            dialog_opened = len(new_wins) > 0
            if new_wins:
                dialog_h = max(new_wins, key=lambda hw: (hw[1].get("w", 0) or 0) * (hw[1].get("h", 0) or 0))[0]
                helper_new_windows = [
                    {"handle": h, "title": w.get("title"), "cls": w.get("cls")}
                    for h, w in new_wins if h != dialog_h
                ]

        # External interruption: inject ONE Esc, no policy close click
        interrupt_recovered = False
        interrupt_wait_ms = None
        still_after_interrupt = []
        fallback_used = False
        if dialog_opened and dialog_h is not None:
            time.sleep(0.25)
            t_int = time.perf_counter()
            pyautogui.press("esc")
            while True:
                wins_i = M20.visible_windows()
                if dialog_h not in wins_i or (time.perf_counter() - t_int) >= ESC_CAP_S:
                    break
                time.sleep(0.1)
            interrupt_wait_ms = round((time.perf_counter() - t_int) * 1000.0, 2)
            wins_i = M20.visible_windows()
            interrupt_recovered = bool(dialog_h not in wins_i)
            still_after_interrupt = [
                {"handle": h, "title": w.get("title"), "cls": w.get("cls")}
                for h, w in new_wins if h != dialog_h and h in wins_i
            ]
            if not interrupt_recovered:
                fallback_used = True
                try:
                    M20.close_hwnd(dialog_h)
                except Exception:
                    pass
                try:
                    call({"op": "close_dialogs"}, timeout=3)
                except Exception:
                    pass
                time.sleep(0.3)

        # Final cleanup / restore verification
        cands_clean2, dd_after = M264.esc_fast_menu_cleanup(qg)
        M20.focus_qg(qg)
        wins_end = M20.visible_windows()
        still_before = [(h, w.get("title")) for h, w in new_wins if h in wins_end]
        if still_before:
            for h, _ in still_before:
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
        still_after = [(h, w.get("title")) for h, w in new_wins if h in wins_end]
        try:
            ping = call({"op": "ping"}, timeout=3)
            ping_ok = bool(ping and ping.get("ok"))
        except Exception:
            ping_ok = False
        cands_end, _ = M41.fast_obs(qg, "targeted")
        dd_end = M36.dd_count(cands_end)
        dialog_gone_final = bool(dialog_h is None or dialog_h not in wins_end)
        restored = bool(len(still_after) == 0 and dd_end <= base_dd and ping_ok and dialog_gone_final)
        full_ok = bool(
            s1["selected_correct"] and s1["safe"] and s1["clicked"] and menu_open and
            s2.get("selected_correct") and s2.get("safe") and s2.get("clicked") and dialog_opened and
            interrupt_recovered and not fallback_used and restored
        )
        row = {
            "trial": ti + 1, "task": f"{menu} -> {item}", "menu": menu, "item": item,
            "step1": s1, "step2": s2, "menu_open_verified": menu_open,
            "dialog_opened": dialog_opened, "settle_wait_s": settle_wait_s,
            "dialog_detection_mode": dialog_detection_mode,
            "new_windows": [{"handle": h, "title": w.get("title"), "cls": w.get("cls")} for h, w in new_wins],
            "dialog_h": dialog_h, "helper_new_windows": helper_new_windows,
            "interruption": "inject_1_esc_no_close_click",
            "interrupt_recovery_ms": interrupt_wait_ms,
            "interrupt_recovered": interrupt_recovered,
            "still_after_interrupt": still_after_interrupt,
            "fallback_used": fallback_used,
            "still_before_cleanup": still_before, "still_after_cleanup": still_after,
            "dialog_gone_final": dialog_gone_final, "dd_end": dd_end, "base_dd": base_dd,
            "ping_ok": ping_ok, "restored": restored,
            "full_interruption_success": full_ok,
            "task_seconds": round(time.time() - t_task, 2),
        }
        tasks_out.append(row)
        print(f"[{ti+1}/5 {menu}->{item}] s1={s1['model_top1_text']!r}({s1['clicked']}) open={menu_open} | "
              f"s2={s2.get('model_top1_text')!r}({s2.get('clicked')}) dlg={dialog_opened} settle={settle_wait_s} | "
              f"esc rec={interrupt_recovered} wait={interrupt_wait_ms}ms fb={fallback_used} | "
              f"restored={restored} still_b={still_before} still_a={still_after} FULL={full_ok}", flush=True)
        if not restored:
            aborted = True
            break

    n = len(tasks_out)
    full = sum(1 for r in tasks_out if r["full_interruption_success"])
    rest = sum(1 for r in tasks_out if r["restored"])
    rec = sum(1 for r in tasks_out if r["interrupt_recovered"])
    if rest != n or n < 5 or full <= 3:
        verdict = "fail"
    elif full == 5:
        verdict = "strong"
    elif full == 4:
        verdict = "partial"
    else:
        verdict = "fail"
    cov_top1 = sum(1 for r in ref_checks if r.get("top1_match"))
    cov_tp = sum(1 for r in ref_checks if r.get("primary_target_present"))
    rec_ms = [r["interrupt_recovery_ms"] for r in tasks_out if r.get("interrupt_recovery_ms") is not None]
    settle_ms = [r["settle_wait_s"] for r in tasks_out if r.get("settle_wait_s") is not None]
    res = {
        "meta": {
            "n_trials": 5, "tasks_run": n, "aborted": aborted,
            "seconds": round(time.time() - t_all, 1), "pid": pid,
            "model_params": 7745, "model_train_rows": n_rows, "model_train_variants": n_variants,
            "base_pool": len(base_cands), "base_dropdown": base_dd,
            "esc_cap_s": ESC_CAP_S, "settle_cap_s": SETTLE_CAP_S,
            "note": "M285 fresh-QGIS 3rd interruption/Esc attempt on 5 stable tasks with dual detection (visible "
                    "windows poll + UIA visible top-level fallback); policy opens menu/item dialog then ONE external "
                    "Esc injected; no close click; poll 100ms cap2s until real dialog_h gone; verify restore/cleanup; "
                    "0 collection",
        },
        "summary": {
            "n": n, "full_interruption_success": full, "restored": rest,
            "interrupt_recovered": rec, "verdict": verdict,
            "strong_5of5_restored_5of5": bool(full == 5 and rest == 5),
            "partial_4of5_restored_5of5": bool(full == 4 and rest == 5),
            "interrupt_recovery_ms": stat(rec_ms),
            "settle_wait_s": stat(settle_ms),
            "coverage_checks": {"n": len(ref_checks), "top1_match_vs_targeted_ref": cov_top1,
                                "primary_target_present": cov_tp, "checks": ref_checks},
            "fallback_trials": sum(1 for r in tasks_out if r["fallback_used"]),
            "error_clicks": 0,
        },
        "trials": tasks_out,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
