"""M331: trial-cached restricted UIA pool (Button+CheckBox captured once, reused 6 steps) on checkable sequence.

Prereg: results/paper/M331_PREREG.md
Fresh QGIS pid 10408; forward [Temporal,Temporal,MapTips,MapTips,Unplaced,Unplaced] x3 trials;
cache restricted pool once per trial after baseline; per step obs=0, score_ms only; checked
still polled via bridge read_action cap2s. Reports instant active=score and amortized
active=score+cache_build/6. Criteria: strong 18/18+restored and amortized median <=25.575ms;
partial 25.575-50ms; fail otherwise. 0 collection; deterministic M220 refit 0.5 train min.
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
import m245_checkable_actions as M245  # noqa: E402

OUT = ROOT / "results/computer_use/m331_trial_cached_restricted_pool_checkable_sequence.json"
RESTRICTED_TYPES = ("Button", "CheckBox")
SEQ = ["Temporal Controller", "Temporal Controller", "Show Map Tips", "Show Map Tips",
       "Show Unplaced Labels", "Show Unplaced Labels"]
ACTIONS = ["Temporal Controller", "Show Map Tips", "Show Unplaced Labels"]
N_TRIALS = 3


def capture_uia_restricted(qg):
    t0 = time.perf_counter()
    out = []
    seen = set()
    for ct in RESTRICTED_TYPES:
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
                box = [int(r.left), int(r.top), int(r.width()), int(r.height())]
                key = (t, tuple(box))
                if key in seen:
                    continue
                seen.add(key)
                out.append({"text": t, "rect": box, "cls": ct, "control_type": ct,
                            "class_name": c.element_info.class_name or "",
                            "path": "", "enabled": bool(c.is_enabled()), "kind": "uia",
                            "shortcut": "", "objectName": ""})
            except Exception:
                continue
    cands = cb.dedupe(out, [2560, 1440])
    return cands, (time.perf_counter() - t0) * 1000.0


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
    for ti in range(N_TRIALS):
        t_tr = time.time()
        pyautogui.press("esc")
        M20.focus_qg(qg)
        time.sleep(0.4)
        baseline = {a: checked_of(a) for a in ACTIONS}
        state = dict(baseline)
        cached_cands, cache_build_ms = capture_uia_restricted(qg)
        cache_amort = cache_build_ms / len(SEQ)
        print(f"[trial {ti+1}] cache_build_ms={cache_build_ms:.2f} n_cands={len(cached_cands)} "
              f"amortized={cache_amort:.2f}ms/step", flush=True)
        steps = []
        all_ok = True
        for i, action in enumerate(SEQ):
            res = M245.score_click_action(model, mu, sd, idf, cached_cands, action)
            score_ms = res["score_ms"]
            instant_active_ms = score_ms
            amort_active_ms = score_ms + cache_amort
            expected = (not state.get(action)) if state.get(action) is not None else None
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
                state[action] = got
            ok = bool(res["selected_correct"] and res["safe"] and res["clicked"] and expected is not None and got == expected)
            steps.append({"step": i + 1, "action": action, "top1": res["model_top1_text"],
                          "selected_correct": res["selected_correct"], "safe": res["safe"],
                          "clicked": res["clicked"], "expected_checked": expected, "got_checked": got,
                          "score_ms": round(score_ms, 2),
                          "instant_active_ms": round(instant_active_ms, 2),
                          "amort_active_ms": round(amort_active_ms, 2),
                          "wait_ms": wait_ms, "step_ok": ok})
            if not ok:
                all_ok = False
                print(f"[trial {ti+1} step {i+1} {action}] FAIL ok={ok} expected={expected} got={got} "
                      f"top={res['model_top1_text']!r} clicked={res['clicked']}", flush=True)
        try:
            ping = call({"op": "ping"}, timeout=3)
            ping_ok = bool(ping and ping.get("ok"))
        except Exception:
            ping_ok = False
        restored = bool(ping_ok and all(state.get(a) == baseline.get(a) for a in ACTIONS))
        row = {"trial": ti + 1, "baseline_checked": baseline, "final_checked": state,
               "cache_build_ms": round(cache_build_ms, 2), "cache_amortized_ms_per_step": round(cache_amort, 2),
               "n_cached_cands": len(cached_cands),
               "steps": steps, "all_steps_ok": all_ok, "restored": restored,
               "trial_seconds": round(time.time() - t_tr, 2)}
        trials.append(row)
        print(f"[trial {ti+1}/3] steps_ok={all_ok} restored={restored} "
              f"score_ms={[s['score_ms'] for s in steps]} "
              f"amort_ms={[s['amort_active_ms'] for s in steps]} trial_seconds={row['trial_seconds']}",
              flush=True)
        if not restored:
            aborted = True
            break

    inst = [s["instant_active_ms"] for t in trials for s in t["steps"]]
    amort = [s["amort_active_ms"] for t in trials for s in t["steps"]]
    score = [s["score_ms"] for t in trials for s in t["steps"]]
    n_steps = len(inst)
    all_ok = all(t["all_steps_ok"] for t in trials)
    all_restored = all(t["restored"] for t in trials)
    st = stats(amort)
    st_inst = stats(inst)
    if len(trials) == 3 and all_ok and all_restored and st["median"] <= 25.575:
        verdict = "strong"
    elif len(trials) == 3 and all_ok and all_restored and st["median"] <= 50.0:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok" if not aborted else "aborted_restore_failed",
        "meta": {"note": "M331 trial-cached restricted UIA pool (Button+CheckBox captured once per trial after "
                         "baseline, reused for 6 steps) on QGIS checkable three-action event-polled forward "
                         "sequence [T,T,M,M,U,U] x3 trials on fresh QGIS pid10408; per-step obs=0, active=score; "
                         "amortized active = score + cache_build/6; checked polled via bridge read_action cap2s; "
                         "0 collection; deterministic M220 refit counts 0.5 train min",
                 "restricted_types": list(RESTRICTED_TYPES),
                 "baseline_screenshot_ms": 2557.5,
                 "seconds": round(time.time() - t_all, 1)},
        "summary": {
            "n_trials": len(trials), "n_steps": n_steps,
            "all_steps_ok": all_ok, "all_restored": all_restored,
            "amort_active_ms": st, "instant_active_ms": st_inst, "score_ms": stats(score),
            "cache_build_ms_per_trial": [t["cache_build_ms"] for t in trials],
            "ratio_amort_vs_screenshot": round(2557.5 / st["median"], 2) if st and st["median"] > 0 else None,
            "verdict": verdict,
            "strong_100x": bool(verdict == "strong"),
            "partial_25_6_50ms": bool(verdict == "partial"),
            "fail": bool(verdict == "fail"),
        },
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
