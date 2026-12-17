"""M277: 3x replication of M275 combined protocol (4 new tasks x3 = 12 episodes/36 steps).

Prereg: results/paper/M277_PREREG.md
Combines M271 localized close discovery {取消,关闭} (prefer 取消, actual text used)
and M273 event-driven waits (dialog settle 100ms cap4s; close wait 100ms cap2s)
on 4 new tasks; single deterministic M220 refit; measures task_seconds stability
and 12/12 success.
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

OUT = ROOT / "results/computer_use/m277_replicate_m275_12episodes.json"
TASKS = [
    ("Project", "Snapping Options…"),
    ("Settings", "Keyboard Shortcuts…"),
    ("Processing", "History…"),
    ("Layer", "Embed Layers and Groups…"),
]
MENU_WHITELIST = M42.MENU_WHITELIST
ITEM_WHITELIST = {M20.clean_text(t[1]).lower() for t in TASKS}
SETTLE_S = M42.SETTLE_S
CLOSE_TEXTS = ("取消", "关闭")
N_REPEATS = 3


def pct(xs, q):
    return float(np.percentile(np.asarray(xs, dtype=np.float64), q))


def stat(xs):
    if not xs:
        return None
    return {"n": len(xs), "median": round(pct(xs, 50), 2), "mean": round(float(np.mean(xs)), 2),
            "p25": round(pct(xs, 25), 2), "p75": round(pct(xs, 75), 2),
            "min": round(float(min(xs)), 2), "max": round(float(max(xs)), 2)}


def fast_obs_menu(qg):
    """UIA MenuItem-only descendants WITHOUT bridge structure call, with timing breakdown."""
    t0 = time.perf_counter()
    bridge_ms = 0.0
    cand = []
    tu0 = time.perf_counter()
    descs = []
    try:
        descs = qg.descendants(control_type="MenuItem")
    except Exception:
        descs = []
    seen = set()
    for c in descs:
        try:
            ct = c.element_info.control_type
            if ct != "MenuItem":
                continue
            t = (c.window_text() or "").strip()
            r = c.rectangle()
            if not t or r.width() < 4 or r.height() < 4:
                continue
            box = [int(r.left), int(r.top), int(r.width()), int(r.height())]
            key = (t, tuple(box))
            if key in seen:
                continue
            seen.add(key)
            cand.append({"text": t, "rect": box, "cls": ct, "path": "",
                         "enabled": bool(c.is_enabled()), "kind": "uia", "control_type": ct})
        except Exception:
            continue
    uia_ms = (time.perf_counter() - tu0) * 1000.0
    cands = cb.dedupe(cand, [2560, 1440])
    total_ms = (time.perf_counter() - t0) * 1000.0
    return cands, total_ms, bridge_ms, uia_ms


def dialog_button_candidates(dialog_h):
    """M263 step3 primary observation: dialog-scoped Button-only UIA descendants."""
    import win32gui
    tw0 = time.perf_counter()
    try:
        title = win32gui.GetWindowText(dialog_h) or ""
    except Exception:
        title = ""
    try:
        w = M36.wrap_hwnd(dialog_h)
    except Exception:
        w = None
    wrap_ms = (time.perf_counter() - tw0) * 1000.0
    td0 = time.perf_counter()
    out = []
    seen = set()
    if w is not None:
        try:
            for c in w.descendants(control_type="Button"):
                try:
                    ct = c.element_info.control_type
                    if ct != "Button":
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
                    out.append({"text": text, "rect": box, "cls": "Button", "path": "",
                                "enabled": bool(c.is_enabled()), "kind": "uia",
                                "control_type": "Button", "shortcut": "", "objectName": "",
                                "_win_title": title, "_win_handle": int(dialog_h)})
                except Exception:
                    continue
        except Exception:
            pass
    desc_ms = (time.perf_counter() - td0) * 1000.0
    return out, wrap_ms, desc_ms, title


def esc_fast_menu_cleanup(qg):
    """Cleanup using 3x Esc + close_dialogs + targeted reference observation (mirrors M242)."""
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


def norm_text(s):
    return M20.clean_text(s or "").lower()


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
    all_active, all_obs, all_score, all_bridge, all_uia = [], [], [], [], []
    ref_checks = []
    aborted = False
    episodes = [(rep, ti, menu, item)
                for rep in range(N_REPEATS)
                for ti, (menu, item) in enumerate(TASKS)]
    for ep_no, (rep, ti, menu, item) in enumerate(episodes):
        t_task = time.time()
        cands_clean, dd0 = esc_fast_menu_cleanup(qg)
        M20.focus_qg(qg)
        instr1 = f"Click the '{menu}' menuitem"
        # Step1 primary observation (MenuItem-only + bridge)
        cands_all, obs1_ms, br1_ms, uia1_ms = fast_obs_menu(qg)
        c1 = M41.filter_mb(cands_all)
        # Reference targeted observation for coverage check (not used for scoring)
        ref1_all, ref1_ms = M41.fast_obs(qg, "targeted")
        ref1_mb = M41.filter_mb(ref1_all)
        t0 = time.perf_counter()
        bi1, li1, ph1 = M20.score(model, mu, sd, idf, c1, instr1)
        score1_ms = (time.perf_counter() - t0) * 1000.0
        if ref1_mb:
            rbi1, _, _ = M20.score(model, mu, sd, idf, ref1_mb, instr1)
            ref1_top = (ref1_mb[rbi1].get("text") or "").strip()
        else:
            ref1_top = None
        top1 = c1[bi1] if c1 else {}
        lex1 = c1[li1] if c1 else {}
        t1_text = (top1.get("text") or "").strip()
        t1_clean = M36.norm_btn_text(t1_text)
        r1 = top1.get("rect") or [0, 0, 0, 0]
        x1 = float(r1[0]) + float(r1[2]) / 2.0
        y1 = float(r1[1]) + float(r1[3]) / 2.0
        sel1 = (t1_clean == M36.norm_btn_text(menu))
        safe1 = (t1_text in MENU_WHITELIST or t1_clean in {m.lower() for m in MENU_WHITELIST}) and y1 <= 60
        primary_target_present1 = any(norm_text(c.get("text")) == norm_text(menu) for c in c1)
        menu_clicked = False
        menu_open = False
        dd_open = None
        cands_open = None
        obs2_ms = None
        br2_ms = None
        uia2_ms = None
        score2_ms = None
        ref2_ms = None
        if safe1:
            pyautogui.moveTo(x1, y1, duration=0.05)
            pyautogui.click(x1, y1)
            menu_clicked = True
            time.sleep(0.75)
        # Step2 primary observation (menu open): do this before reference to get clean timing
        cands_open, obs2_ms, br2_ms, uia2_ms = fast_obs_menu(qg)
        dd_open = M36.dd_count(cands_open)
        menu_open = bool(menu_clicked and dd_open > dd0)
        ref2_all, ref2_ms = M41.fast_obs(qg, "targeted")
        instr2 = f"Click the '{item}' menuitem"
        ref2_top = None
        if ref2_all:
            rbi2, _, _ = M20.score(model, mu, sd, idf, ref2_all, instr2)
            ref2_top = (ref2_all[rbi2].get("text") or "").strip()
        primary_target_present2 = any(norm_text(c.get("text")) == norm_text(item) for c in (cands_open or []))
        ref_checks.append({
            "task": f"{menu} -> {item}", "step": 1,
            "primary_n_cands": len(c1), "ref_n_cands": len(ref1_mb),
            "primary_top1": t1_text, "ref_top1": ref1_top,
            "top1_match": bool(t1_text == ref1_top),
            "primary_target_present": bool(primary_target_present1),
            "ref_obs_ms": round(ref1_ms, 2),
        })
        step1 = {"instruction": instr1, "obs_ms": round(obs1_ms, 2), "bridge_ms": round(br1_ms, 2),
                 "uia_ms": round(uia1_ms, 2), "score_ms": round(score1_ms, 2),
                 "active_ms": round(obs1_ms + score1_ms, 2),
                 "n_cands_all": len(cands_all), "n_cands_menubar": len(c1),
                 "model_top1_text": t1_text, "model_top1_rect": r1,
                 "selected_correct": sel1, "safe_menubar": safe1, "clicked": menu_clicked,
                 "lexical2_top1_text": (lex1.get("text") or "").strip(),
                 "dropdown_before": dd0, "dropdown_open": dd_open, "menu_open_verified": menu_open,
                 "primary_target_present": bool(primary_target_present1), "ref_top1": ref1_top,
                 "ref_n_menubar": len(ref1_mb), "ref_obs_ms": round(ref1_ms, 2)}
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
            ref_checks.append({
                "task": f"{menu} -> {item}", "step": 2,
                "primary_n_cands": len(cands_open), "ref_n_cands": len(ref2_all),
                "primary_top1": t2_text, "ref_top1": ref2_top,
                "top1_match": bool(t2_text == ref2_top),
                "primary_target_present": bool(primary_target_present2),
                "ref_obs_ms": round(ref2_ms, 2),
            })
            wins_before2 = M20.visible_windows()
            settle_wait_s = None
            if safe2:
                pyautogui.moveTo(x2, y2, duration=0.05)
                pyautogui.click(x2, y2)
                t_poll0 = time.perf_counter()
                new_wins = []
                while True:
                    wins_after2 = M20.visible_windows()
                    new_wins = M20.useful_new_windows(wins_before2, wins_after2)
                    if new_wins or (time.perf_counter() - t_poll0) >= 4.0:
                        break
                    time.sleep(0.1)
                settle_wait_s = round(time.perf_counter() - t_poll0, 2)
                dialog_opened = len(new_wins) > 0
                if new_wins:
                    dialog_h = max(new_wins, key=lambda hw: (hw[1].get("w", 0) or 0) * (hw[1].get("h", 0) or 0))[0]
            res2 = {"performed": True, "instruction": instr2,
                    "obs_ms": round(obs2_ms or 0.0, 2), "bridge_ms": round(br2_ms or 0.0, 2),
                    "uia_ms": round(uia2_ms or 0.0, 2),
                    "score_ms": round(score2_ms or 0.0, 2),
                    "active_ms": round((obs2_ms or 0.0) + (score2_ms or 0.0), 2),
                    "ref_obs_ms": round(ref2_ms, 2),
                    "n_cands_open": len(cands_open), "model_top1_text": t2_text,
                    "model_top1_rect": r2, "top_enabled": top2.get("enabled"),
                    "target_candidates": matches, "lexical2_top1_text": (lex2.get("text") or "").strip(),
                    "selected_correct": sel2, "safe_item": safe2, "clicked": bool(safe2),
                    "dialog_opened": dialog_opened, "wait_seconds": settle_wait_s,
                    "wait_mode": "poll_visible_windows_100ms_cap4s",
                    "primary_target_present": bool(primary_target_present2), "ref_top1": ref2_top,
                    "new_windows": [{"title": w.get("title"), "cls": w.get("cls"), "handle": h}
                                    for h, w in new_wins]}
            if dialog_opened:
                time.sleep(0.25)
                helper_new_windows = [
                    {"handle": h, "title": w.get("title"), "cls": w.get("cls"),
                     "rect": [w.get("x"), w.get("y"), w.get("w"), w.get("h")]}
                    for h, w in new_wins if h != dialog_h
                ]
                # M263 primary step3: dialog Button-only UIA query
                t0 = time.perf_counter()
                bt_cands, wrap3_ms, desc3_ms, title3 = dialog_button_candidates(dialog_h)
                obs3_ms = (time.perf_counter() - t0) * 1000.0
                dedup = cb.dedupe(bt_cands, [2560, 1440])
                if len(dedup) != len(bt_cands):
                    dedup = bt_cands
                close_norm_set = {M36.norm_btn_text(x) for x in CLOSE_TEXTS}
                close_cands = [c for c in dedup
                               if M36.norm_btn_text(c.get("text") or "") in close_norm_set
                               and bool(c.get("enabled", True))]
                chosen_close = None
                for c in close_cands:
                    if M36.norm_btn_text(c.get("text") or "") == M36.norm_btn_text("取消"):
                        chosen_close = c
                        break
                if chosen_close is None and close_cands:
                    chosen_close = close_cands[0]
                chosen_close_text = None if chosen_close is None else (chosen_close.get("text") or "").strip()
                chosen_close_norm = None if chosen_close is None else M36.norm_btn_text(chosen_close_text)
                instr3 = (f"Click the '{chosen_close_text}' button" if chosen_close_text
                          else "Click the '取消/关闭' button")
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
                    sel3 = bool(chosen_close_text is not None and t3_clean == chosen_close_norm)
                    safe3 = bool(sel3 and t3_clean in close_norm_set and bool(top3.get("enabled", True)) and
                                 (0 <= x3 < 2560 and 0 <= y3 < 1440))
                else:
                    score3_ms = (time.perf_counter() - t0) * 1000.0
                    top3 = lex3 = {}
                    t3_text = ""
                    t3_clean = ""
                    r3 = [0, 0, 0, 0]
                    x3 = y3 = 0.0
                    sel3 = False
                    safe3 = False
                # reference M36 all-desc dialog observation for coverage (not scored/not active)
                t0r = time.perf_counter()
                ref_all_cands, ref_qwins = M36.all_qgis_candidates(pid, only_hwnds={dialog_h} if dialog_h is not None else None)
                ref3_ms = (time.perf_counter() - t0r) * 1000.0
                ref_dedup = cb.dedupe(ref_all_cands, [2560, 1440])
                if len(ref_dedup) != len(ref_all_cands):
                    ref_dedup = ref_all_cands
                ref3_top = None
                if ref_dedup:
                    rbi3, _, _ = M20.score(model, mu, sd, idf, ref_dedup, instr3)
                    ref3_top = (ref_dedup[rbi3].get("text") or "").strip()
                primary_target_present3 = any(M36.norm_btn_text(c.get("text") or "") in close_norm_set for c in dedup)
                ref_checks.append({
                    "task": f"{menu} -> {item}", "step": 3,
                    "primary_n_cands": len(dedup), "ref_n_cands": len(ref_dedup),
                    "primary_top1": t3_text, "ref_top1": ref3_top,
                    "top1_match": bool(t3_text == ref3_top),
                    "primary_target_present": bool(primary_target_present3),
                    "close_text_discovered": chosen_close_text,
                    "ref_obs_ms": round(ref3_ms, 2),
                })
                close_matches = [{"text": c.get("text"), "cls": c.get("cls"), "rect": c.get("rect"),
                                  "enabled": c.get("enabled"), "win_title": c.get("_win_title")}
                                 for c in dedup if M36.norm_btn_text(c.get("text") or "") in close_norm_set]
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
                close_wait_s = None
                other_new_still_after3 = []
                if safe3:
                    pyautogui.moveTo(x3, y3, duration=0.05)
                    pyautogui.click(x3, y3)
                    clicked3 = True
                    t_poll3 = time.perf_counter()
                    while True:
                        wins_after3 = M20.visible_windows()
                        if (dialog_h is not None and dialog_h not in wins_after3) or (time.perf_counter() - t_poll3) >= 2.0:
                            break
                        time.sleep(0.1)
                    close_wait_s = round(time.perf_counter() - t_poll3, 2)
                    other_new_still_after3 = [
                        {"handle": h, "title": w.get("title"), "cls": w.get("cls")}
                        for h, w in new_wins if h != dialog_h and h in wins_after3
                    ]
                    dialog_closed = bool(dialog_h is not None and dialog_h not in wins_after3)
                res3 = {"performed": True, "instruction": instr3,
                        "obs_ms": round(obs3_ms, 2), "score_ms": round(score3_ms, 2),
                        "active_ms": round(obs3_ms + score3_ms, 2),
                        "wait_seconds": close_wait_s,
                        "wait_mode": "poll_visible_windows_100ms_cap2s",
                        "obs_kind": "dialog_button_only",
                        "wrap_ms": round(wrap3_ms, 2), "desc_ms": round(desc3_ms, 2),
                        "ref_obs_ms": round(ref3_ms, 2),
                        "n_cands_button_only": len(dedup), "n_cands_all_qgis": len(dedup),
                        "qgis_windows": [{"handle": dialog_h, "title": title3}],
                        "dialog_h": dialog_h,
                        "dialog_closed_criterion": "chosen_dialog_h_absent",
                        "helper_new_windows": helper_new_windows,
                        "other_new_windows_still_visible_after_click": other_new_still_after3,
                        "model_top1_text": t3_text, "model_top1_rect": r3,
                        "top_enabled": top3.get("enabled"),
                        "close_button_policy": "prefer_取消_else_关闭",
                        "chosen_close_text": chosen_close_text,
                        "available_close_texts": [c.get("text") for c in close_cands],
                        "target_candidates": close_matches,
                        "dialog_button_texts": buttons,
                        "lexical2_top1_text": (lex3.get("text") or "").strip(),
                        "selected_correct": sel3, "safe_cancel": safe3, "clicked": clicked3,
                        "dialog_closed_by_cancel": bool(dialog_closed), "fallback_used": False,
                        "primary_target_present": bool(primary_target_present3), "ref_top1": ref3_top}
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
        cands_clean2, dd_after = esc_fast_menu_cleanup(qg)
        M20.focus_qg(qg)
        wins_end = M20.visible_windows()
        still = [(h, w.get("title")) for h, w in new_wins if h in wins_end]
        still_before_cleanup = list(still)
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
        still_after_cleanup = list(still)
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
                if st.get("bridge_ms") is not None:
                    all_bridge.append(float(st["bridge_ms"]))
                    all_uia.append(float(st["uia_ms"]))
        row = {"task": f"{menu} -> {item}", "menu": menu, "item": item,
               "repeat": rep + 1, "episode": ep_no + 1,
               "step1": step1, "step2": res2, "step3": res3,
               "still_before_cleanup": still_before_cleanup,
               "still_after_cleanup": still_after_cleanup,
               "full_three_step_success": full3, "restored": restored,
               "task_seconds": round(time.time() - t_task, 2)}
        tasks_out.append(row)
        print(f"[ep{ep_no+1}/{len(episodes)} r{rep+1} {menu}->{item}] task_s={row['task_seconds']} s1={step1['model_top1_text']!r}({sel1},open={menu_open},a={step1['active_ms']}ms) | "
              f"s2={res2.get('model_top1_text')!r}({res2.get('selected_correct')},dlg={dialog_opened},a={res2.get('active_ms')}ms br={res2.get('bridge_ms')} uia={res2.get('uia_ms')}) | "
              f"s3={res3.get('model_top1_text')!r}({res3.get('selected_correct')},closed={res3.get('dialog_closed_by_cancel')},a={res3.get('active_ms')}ms) | "
              f"restored={restored} FULL3={full3}", flush=True)
        if not restored:
            aborted = True
            break

    n_tasks = len(tasks_out)
    expected_tasks = N_REPEATS * len(TASKS)
    expected_steps = expected_tasks * 3
    full = sum(1 for r in tasks_out if r["full_three_step_success"])
    rest = sum(1 for r in tasks_out if r.get("restored"))
    active_stat = stat(all_active)
    obs_stat = stat(all_obs)
    score_stat = stat(all_score)
    bridge_stat = stat(all_bridge)
    uia_stat = stat(all_uia)
    step_type_stats = {}
    for key, name in (("step1", "menu_open"), ("step2", "dialog_open"), ("step3", "cancel_close")):
        xs = [float(r[key]["active_ms"]) for r in tasks_out if r.get(key, {}).get("active_ms") is not None]
        step_type_stats[name] = stat(xs)
    per_repeat = []
    for rep in range(1, N_REPEATS + 1):
        rows_r = [r for r in tasks_out if r.get("repeat") == rep]
        acts, ts, settles, closes = [], [], [], []
        for r in rows_r:
            ts.append(float(r.get("task_seconds") or 0.0))
            if r.get("step2", {}).get("wait_seconds") is not None:
                settles.append(float(r["step2"].get("wait_seconds") or 0.0))
            if r.get("step3", {}).get("wait_seconds") is not None:
                closes.append(float(r["step3"].get("wait_seconds") or 0.0))
            for key in ("step1", "step2", "step3"):
                if r[key].get("active_ms") is not None:
                    acts.append(float(r[key]["active_ms"]))
        per_repeat.append({
            "repeat": rep, "n_episodes": len(rows_r),
            "full_success": sum(1 for r in rows_r if r.get("full_three_step_success")),
            "restored": sum(1 for r in rows_r if r.get("restored")),
            "n_steps": len(acts), "active_ms": stat(acts),
            "task_seconds": stat(ts),
            "settle_wait_s": stat(settles) if settles else None,
            "close_wait_s": stat(closes) if closes else None,
        })
    med = active_stat["median"] if active_stat else None
    task_sec_stat = stat([float(r["task_seconds"]) for r in tasks_out])
    settle_waits = [float(r["step2"].get("wait_seconds") or 0.0) for r in tasks_out if r.get("step2", {}).get("performed")]
    close_waits = [float(r["step3"].get("wait_seconds") or 0.0) for r in tasks_out if r.get("step3", {}).get("performed")]
    task_med = task_sec_stat["median"] if task_sec_stat else None
    if rest != n_tasks or full < expected_tasks or len(all_active) < expected_steps or task_med is None:
        verdict = "fail"
    elif task_med < 9.0:
        verdict = "strong"
    elif task_med < 10.1:
        verdict = "partial"
    else:
        verdict = "fail"
    ref_shot = 2557.5
    ref_teacher = 83953.0
    cov_top1_match = sum(1 for r in ref_checks if r.get("top1_match"))
    cov_target_present = sum(1 for r in ref_checks if r.get("primary_target_present"))
    res = {
        "meta": {
            "tasks_defined": len(TASKS), "repeats": N_REPEATS, "episodes_expected": expected_tasks,
            "tasks_run": n_tasks, "aborted": aborted,
            "seconds": round(time.time() - t_all, 1), "pid": pid,
            "model_train_rows": n_rows, "model_train_variants": n_variants, "model_params": 7745,
            "base_pool": len(base_cands), "base_dropdown": base_dd,
            "note": "M277 3x replication of M275 combined protocol (4 new tasks x3 = 12 episodes/36 steps, single "
                    "M220 refit): localized close discovery {取消,关闭} prefer 取消 actual text; event polling "
                    "(dialog settle 100ms cap4s; close 100ms cap2s); step1-2 bridge-free UIA MenuItem-only; corrected "
                    "closure dialog_h absent; helpers cleaned; reference observers not scored; verdict based on "
                    "task_seconds median",
        },
        "summary": {
            "n_tasks": n_tasks, "expected_tasks": expected_tasks, "n_steps": len(all_active),
            "full_three_step_success": full,
            "full_three_step_rate": round(full / max(expected_tasks, 1), 4),
            "full_12of12": bool(full == expected_tasks and rest == n_tasks and len(all_active) == expected_steps),
            "per_repeat": per_repeat,
            "step1_selected": sum(1 for r in tasks_out if r["step1"]["selected_correct"]),
            "step1_menu_open": sum(1 for r in tasks_out if r["step1"]["menu_open_verified"]),
            "step2_selected": sum(1 for r in tasks_out if r["step2"].get("selected_correct")),
            "step2_dialog_opened": sum(1 for r in tasks_out if r["step2"].get("dialog_opened")),
            "step3_selected": sum(1 for r in tasks_out if r["step3"].get("selected_correct")),
            "step3_closed": sum(1 for r in tasks_out if r["step3"].get("dialog_closed_by_cancel")),
            "restored": rest, "verdict": verdict,
            "active_ms_all_steps": active_stat, "obs_ms_all_steps": obs_stat,
            "score_ms_all_steps": score_stat,
            "bridge_ms_step1_2": bridge_stat, "uia_ms_step1_2": uia_stat,
            "active_ms_by_step_type": step_type_stats,
            "ratio_vs_8b_screenshot": round(ref_shot / med, 3) if med else None,
            "ratio_vs_8b_candidate_teacher": round(ref_teacher / med, 2) if med else None,
            "target_vs_m242_active_median_245_25": round(245.25 / med, 3) if med else None,
            "target_vs_m259_active_median_90_99": round(90.99 / med, 3) if med else None,
            "target_vs_m261_active_median_30_26": round(30.26 / med, 3) if med else None,
            "meets_1_over_100_vs_8b_screenshot": bool(med is not None and med <= 25.575),
            "task_seconds": task_sec_stat,
            "settle_wait_s": stat(settle_waits),
            "close_wait_s": stat(close_waits),
            "strong_12of12_task_median_lt_9_0": bool(full == expected_tasks and rest == n_tasks and len(all_active) == expected_steps and task_med is not None and task_med < 9.0),
            "partial_12of12_task_median_lt_10_1": bool(full == expected_tasks and rest == n_tasks and len(all_active) == expected_steps and task_med is not None and 9.0 <= task_med < 10.1),
            "coverage_checks": {
                "n": len(ref_checks), "top1_match_vs_targeted_ref": cov_top1_match,
                "primary_target_present": cov_target_present,
                "checks": ref_checks,
            },
        },
        "tasks": tasks_out,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
