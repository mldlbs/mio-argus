"""M334: M5-T1 phase-1 baseline - 4 checkable actions, 8-step forward/reverse sequences (2 seq x3=6 trials/48 steps).

Prereg: results/paper/M334_PREREG.md
Fresh QGIS pid 10408; forward [T,T,M,M,U,U,F,F] and reverse [F,F,U,U,M,M,T,T] over
Temporal Controller / Show Map Tips / Show Unplaced Labels / Filter Browser; 3 trials each;
100ms checked poll cap2s; UIA-only candidate pool; baseline restoration required.
Criteria: strong 6/6 (48/48 steps, restored 6/6, recovery 0), partial 5/6, fail <=4/6.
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
import m244_checkable_temporal_toggle as M244  # noqa: E402
import m245_checkable_actions as M245  # noqa: E402

OUT = ROOT / "results/computer_use/m334_m5_t1_4action_8step_baseline.json"
SEQS = [
    ["Temporal Controller", "Temporal Controller", "Show Map Tips", "Show Map Tips",
     "Show Unplaced Labels", "Show Unplaced Labels", "Filter Browser", "Filter Browser"],
    ["Filter Browser", "Filter Browser", "Show Unplaced Labels", "Show Unplaced Labels",
     "Show Map Tips", "Show Map Tips", "Temporal Controller", "Temporal Controller"],
]
TRIALS_PER_SEQ = 3


def checked_of(name):
    a = M245.read_action(name)
    return None if a is None else a.get("checked")


def stats(xs):
    if not xs:
        return None
    a = np.asarray(xs, dtype=np.float64)
    return {"n": len(xs), "median": round(float(np.percentile(a, 50)), 2),
            "mean": round(float(a.mean()), 2),
            "min": round(float(a.min()), 2), "max": round(float(a.max()), 2)}


def restricted_cache_build_ms(qg):
    t0 = time.perf_counter()
    seen = set()
    out = []
    for ct in ("Button", "CheckBox"):
        try:
            elems = qg.descendants(control_type=ct)
        except Exception:
            elems = []
        for c in elems:
            try:
                t = (c.window_text() or "").strip()
                if not t:
                    continue
                r = c.rectangle()
                if r.width() < 4 or r.height() < 4:
                    continue
                key = (t, int(r.left), int(r.top), int(r.width()), int(r.height()))
                if key in seen:
                    continue
                seen.add(key)
                out.append(key)
            except Exception:
                continue
    return round((time.perf_counter() - t0) * 1000.0, 2), len(out)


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
    for si, seq in enumerate(SEQS):
        uniq = []
        for a in seq:
            if a not in uniq:
                uniq.append(a)
        for k in range(TRIALS_PER_SEQ):
            if aborted:
                break
            t_tr = time.time()
            ti = len(trials) + 1
            pyautogui.press("esc")
            M20.focus_qg(qg)
            time.sleep(0.4)
            baseline = {a: checked_of(a) for a in uniq}
            state = dict(baseline)
            base_cands, base_obs_ms = M244.capture_uia(qg)
            base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            base_keys = M244.key_set(base_cands)
            prev_shot = base_shot
            steps = []
            all_steps_ok = True
            for si_step, action in enumerate(seq):
                cands, obs_ms = M244.capture_uia(qg)
                res = M245.score_click_action(model, mu, sd, idf, cands, action)
                expected = (not state[action]) if state.get(action) is not None else None
                got = state.get(action)
                wait_ms = None
                if res["clicked"]:
                    t_poll = time.perf_counter()
                    while True:
                        got = checked_of(action)
                        if (expected is not None and got == expected) or (time.perf_counter() - t_poll) >= 2.0:
                            break
                        time.sleep(0.1)
                    wait_ms = round((time.perf_counter() - t_poll) * 1000.0, 2)
                cur_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                pd_step = M244.pix_diff(cur_shot, prev_shot)
                prev_shot = cur_shot
                step_ok = bool(res["selected_correct"] and res["safe"] and res["clicked"] and
                               expected is not None and got == expected)
                steps.append({
                    "step": si_step + 1, "action": action, "instruction": f"Click the '{action}' button",
                    "obs_ms": round(obs_ms, 2), "score_ms": res["score_ms"],
                    "model_top1_text": res["model_top1_text"], "model_top1_rect": res["model_top1_rect"],
                    "top_enabled": res["top_enabled"], "top_class": res["top_class"],
                    "top_control_type": res["top_control_type"],
                    "selected_correct": res["selected_correct"], "safe": res["safe"], "clicked": res["clicked"],
                    "checked_before": state.get(action), "expected_checked": expected, "got_checked": got,
                    "wait_ms": wait_ms, "wait_mode": "poll_checked_100ms_cap2s",
                    "pixel_diff_step": round(pd_step, 4), "step_ok": step_ok,
                })
                state[action] = got
                if got is not None:
                    print(f"  [trial {ti} step {si_step+1} {action}] top={res['model_top1_text']!r} "
                          f"sel={res['selected_correct']} clicked={res['clicked']} checked {steps[-1]['checked_before']}->{got} "
                          f"expected={expected} wait={wait_ms}ms pd={pd_step:.4f} ok={step_ok}", flush=True)
                if not step_ok:
                    all_steps_ok = False
                    break
            # restore any mismatched touched action (max 1 recovery click per action)
            recovery_used = False
            recovery_log = []
            for a in uniq:
                if state.get(a) == baseline.get(a):
                    continue
                recovery_used = True
                cands, _ = M244.capture_uia(qg)
                rec = M245.score_click_action(model, mu, sd, idf, cands, a)
                if rec["clicked"]:
                    time.sleep(1.0)
                got = checked_of(a)
                state[a] = got
                recovery_log.append({"action": a, "target_baseline": baseline.get(a), "got": got,
                                     "clicked": rec["clicked"], "top": rec["model_top1_text"]})
            final_cands, final_obs_ms = M244.capture_uia(qg)
            final_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            pd_final = M244.pix_diff(final_shot, base_shot)
            sym_final = list(base_keys - M244.key_set(final_cands)) + list(M244.key_set(final_cands) - base_keys)
            try:
                ping = call({"op": "ping"}, timeout=3)
                ping_ok = bool(ping and ping.get("ok"))
            except Exception:
                ping_ok = False
            baseline_restored = all(state.get(a) == baseline.get(a) for a in uniq)
            restored = bool(baseline_restored and ping_ok)
            full_ok = bool(all_steps_ok and len(steps) == len(seq) and restored and not recovery_used)
            cache_ms, cache_n = restricted_cache_build_ms(qg)
            row = {
                "trial": ti, "seq_index": si + 1, "trial_in_seq": k + 1, "sequence": seq,
                "baseline_checked": baseline, "final_checked": state,
                "steps": steps, "recovery_used": recovery_used, "recovery_log": recovery_log,
                "restricted_cache_build_ms": cache_ms,
                "restricted_cache_n_cands": cache_n,
                "final_pixel_diff_vs_base": round(pd_final, 4),
                "final_key_symdiff_vs_base": len(sym_final),
                "base_obs_ms": round(base_obs_ms, 2), "final_obs_ms": round(final_obs_ms, 2),
                "restored": restored, "full_success": full_ok,
                "trial_seconds": round(time.time() - t_tr, 2),
            }
            trials.append(row)
            print(f"[trial {ti}/6 seq{si+1}.{k+1}] steps_ok={all_steps_ok} len={len(steps)}/{len(seq)} "
                  f"baseline={baseline} final={state} rec={recovery_used} pd_final={pd_final:.4f} "
                  f"keysdiff_final={len(sym_final)} restored={restored} FULL={full_ok}", flush=True)
            if not restored:
                print("[abort] baseline restoration failed; stopping all remaining trials", flush=True)
                aborted = True
                break

    n = len(trials)
    succ = sum(1 for t in trials if t["full_success"])
    rest = sum(1 for t in trials if t["restored"])
    if rest != n or succ <= 4:
        verdict = "fail"
    elif succ == 6:
        verdict = "strong"
    elif succ == 5:
        verdict = "partial"
    else:
        verdict = "fail"
    by_seq = {}
    for i in range(len(SEQS)):
        rs = [t for t in trials if t["seq_index"] == i + 1]
        by_seq[f"seq{i+1}"] = {"n": len(rs), "success": sum(1 for t in rs if t["full_success"])}
    res = {
        "status": "ok" if not aborted else "aborted_restore_failed",
        "meta": {
            "sequences": SEQS, "trials_per_seq": TRIALS_PER_SEQ, "n_trials": n,
            "uia_types": list(M244.TYPES), "model_params": 7745,
            "seconds": round(time.time() - t_all, 1),
            "note": "M334 M5-T1 phase-1 baseline: 4 checkable actions (Temporal/MapTips/Unplaced/Filter) 8-step "
                    "forward [T,T,M,M,U,U,F,F] and reverse [F,F,U,U,M,M,T,T] x3 trials each=6 trials/48 steps on "
                    "fresh QGIS pid10408/base_pool238/dd0; 100ms checked poll cap2s after each click; UIA-only "
                    "candidate pool; bridge checked per step; max 1 recovery click/action if mismatch; baseline "
                    "restoration required; 0 collection",
        },
        "summary": {
            "n": n, "full_success": succ, "restored": rest, "by_sequence": by_seq,
            "verdict": verdict,
            "trial_seconds": stats([float(t["trial_seconds"]) for t in trials]),
            "step_wait_ms": stats([float(st["wait_ms"]) for t in trials for st in t["steps"] if st.get("wait_ms") is not None]),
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
