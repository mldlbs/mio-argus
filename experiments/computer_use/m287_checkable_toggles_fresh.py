"""M287: fresh-QGIS checkable-action reversible toggle replication (3 actions x2 = 6 trials).

Prereg: results/paper/M287_PREREG.md
Uses M244 UIA-only candidate pool + M245 score/click and bridge checked-state verification;
each action toggled twice (state change + restore); QGIS pid 10408 fresh state.
Criteria: 6/6 strong, 5/6 partial, <=4 fail.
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

import m220_paraphrase_policy as M20  # noqa: E402
import m236_dialog_scoped_close as M36  # noqa: E402
import m244_checkable_temporal_toggle as M244  # noqa: E402

OUT = ROOT / "results/computer_use/m287_checkable_toggles_fresh.json"
ACTIONS = ["Show Map Tips", "Show Unplaced Labels", "Filter Browser"]
TRIALS_PER_ACTION = 2


def read_action(name):
    from client import call
    st = call({"op": "structure"}, timeout=5) or {}
    for a in st.get("actions", []):
        if (a.get("text") or "").strip() == name:
            return {"checkable": a.get("checkable"), "checked": a.get("checked"),
                    "enabled": a.get("enabled"), "rect": a.get("rect"), "toolbar": a.get("toolbar")}
    return None


def score_click_action(model, mu, sd, idf, cands, action):
    instr = f"Click the '{action}' button"
    target = M20.clean_text(action).lower()
    t0 = time.perf_counter()
    bi, li, ph = M20.score(model, mu, sd, idf, cands, instr)
    score_ms = (time.perf_counter() - t0) * 1000.0
    top = cands[bi]
    lex = cands[li]
    txt = (top.get("text") or "").strip()
    clean = M36.norm_btn_text(txt)
    r = top.get("rect") or [0, 0, 0, 0]
    cx = float(r[0]) + float(r[2]) / 2.0
    cy = float(r[1]) + float(r[3]) / 2.0
    sel = (clean == target)
    safe = (clean == target) and bool(top.get("enabled", True)) and (0 <= cx < 2560 and 0 <= cy < 1440)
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
        print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
        call({"op": "close_dialogs"}, timeout=3)
    except Exception as e:
        print("[warn] bridge", e, flush=True)
    pyautogui.press("esc")
    time.sleep(0.4)
    qg = M20.find_qgis_window()
    if qg is None:
        raise SystemExit("no QGIS window")
    M20.focus_qg(qg)
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants}", flush=True)

    trials = []
    aborted = False
    for action in ACTIONS:
        for k in range(TRIALS_PER_ACTION):
            ti = len(trials) + 1
            t_tr = time.time()
            pyautogui.press("esc")
            M20.focus_qg(qg)
            time.sleep(0.4)
            base_cands, base_obs_ms = M244.capture_uia(qg)
            base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            base_act = read_action(action)
            base_keys = M244.key_set(base_cands)
            base_val = (base_act or {}).get("checked")
            res1 = score_click_action(model, mu, sd, idf, base_cands, action)
            checked_after = None
            pd_after = None
            sym_after = []
            if res1["clicked"]:
                time.sleep(1.0)
                checked_after = read_action(action)
                after_cands, after_obs_ms = M244.capture_uia(qg)
                after_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                pd_after = M244.pix_diff(after_shot, base_shot)
                sym_after = list(base_keys - M244.key_set(after_cands)) + list(M244.key_set(after_cands) - base_keys)
            else:
                after_cands, after_obs_ms = base_cands, base_obs_ms
            after_val = (checked_after or {}).get("checked")
            state_changed = bool(base_val is not None and after_val is not None and after_val != base_val)
            res2 = {"selected_correct": False, "safe": False, "clicked": False, "model_top1_text": None}
            checked_restored = None
            pd_restore = None
            sym_restore = []
            restored = False
            if res1["clicked"]:
                res2 = score_click_action(model, mu, sd, idf, after_cands, action)
                if res2["clicked"]:
                    time.sleep(1.0)
                    checked_restored = read_action(action)
                    restored_cands, _ = M244.capture_uia(qg)
                    restored_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                    pd_restore = M244.pix_diff(restored_shot, base_shot)
                    sym_restore = list(base_keys - M244.key_set(restored_cands)) + list(M244.key_set(restored_cands) - base_keys)
                    restored_val = (checked_restored or {}).get("checked")
                    restored = bool(restored_val == base_val)
            try:
                ping = call({"op": "ping"}, timeout=3)
                ping_ok = bool(ping and ping.get("ok"))
            except Exception:
                ping_ok = False
            restored = bool(restored and ping_ok)
            full_ok = bool(
                res1["selected_correct"] and res1["safe"] and res1["clicked"] and state_changed and
                res2.get("selected_correct") and res2.get("safe") and res2.get("clicked") and restored
            )
            row = {
                "trial": ti, "action": action, "k": k + 1, "n_cands_base": len(base_cands),
                "base_obs_ms": round(base_obs_ms, 2),
                "after_obs_ms": round(after_obs_ms, 2) if res1["clicked"] else None,
                "base_action": base_act, "checked_after": checked_after,
                "checked_restored": checked_restored,
                "base_checked_bool": base_val, "after_checked_bool": after_val,
                "restored_checked_bool": None if checked_restored is None else checked_restored.get("checked"),
                "state_changed": state_changed,
                "first": res1, "restore_action": res2,
                "pixel_diff_after": None if pd_after is None else round(pd_after, 4),
                "key_symdiff_after": len(sym_after),
                "pixel_diff_restore": None if pd_restore is None else round(pd_restore, 4),
                "key_symdiff_restore": len(sym_restore),
                "restored": restored, "full_success": full_ok,
                "trial_seconds": round(time.time() - t_tr, 2),
            }
            trials.append(row)
            print(f"[{ti}/6 {action}#{k+1}] top={res1['model_top1_text']!r} cls={res1['top_class']}/{res1['top_control_type']} "
                  f"rect={res1['model_top1_rect']} sel={res1['selected_correct']} clicked={res1['clicked']} | "
                  f"checked {base_val}->{after_val} changed={state_changed} pd_after={row['pixel_diff_after']} | "
                  f"restore top={res2.get('model_top1_text')!r} checked_restored={row['restored_checked_bool']} "
                  f"restored={restored} OK={full_ok}", flush=True)
            if not restored and res1["clicked"]:
                print("[abort] checked restore failed; stopping remaining trials", flush=True)
                aborted = True
                break
        if aborted:
            break

    n = len(trials)
    succ = sum(1 for t in trials if t["full_success"])
    rest = sum(1 for t in trials if t["restored"])
    ch = sum(1 for t in trials if t["state_changed"])
    if rest != n or succ <= 4:
        verdict = "fail"
    elif succ == 6:
        verdict = "strong"
    elif succ == 5:
        verdict = "partial"
    else:
        verdict = "fail"
    by_action = {}
    for a in ACTIONS:
        rs = [t for t in trials if t["action"] == a]
        by_action[a] = {"n": len(rs), "success": sum(1 for t in rs if t["full_success"]),
                        "baselines": [t["base_checked_bool"] for t in rs]}
    res = {
        "status": "ok" if not aborted else "aborted_restore_failed",
        "meta": {
            "actions": ACTIONS, "trials_per_action": TRIALS_PER_ACTION,
            "n_trials": n, "uia_types": list(M244.TYPES), "model_params": 7745,
            "seconds": round(time.time() - t_all, 1),
            "note": "M287 fresh-QGIS replication of M245 checkable actions (pid 10408, base_pool 238/dd0); UIA-only "
                    "candidate pool; bridge structure checked state for verification; each action toggled twice "
                    "(state change + restore); 0 collection",
        },
        "summary": {
            "n": n, "full_success": succ, "state_changed": ch, "restored": rest,
            "by_action": by_action, "verdict": verdict,
            "strong_6_of_6": bool(succ == 6 and rest == n),
            "partial_5_of_6": bool(succ == 5 and rest == n),
            "fail_le_4_of_6": bool(succ <= 4 or rest != n),
        },
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
