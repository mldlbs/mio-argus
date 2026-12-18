"""M323: active-step cost measurement on QGIS checkable three-action sequence (3 trials/18 steps).

Prereg: results/paper/M323_PREREG.md
Fresh QGIS pid 10408; forward [Temporal,Temporal,MapTips,MapTips,Unplaced,Unplaced] x3 trials;
per step active_ms = capture_uia_ms + score_ms (excludes poll wait/click/settle);
compare with 8B screenshot-only reference 2557.5ms. 0 collection.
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

OUT = ROOT / "results/computer_use/m323_active_step_cost_checkable_sequence.json"
SEQ = ["Temporal Controller", "Temporal Controller", "Show Map Tips", "Show Map Tips",
       "Show Unplaced Labels", "Show Unplaced Labels"]
ACTIONS = ["Temporal Controller", "Show Map Tips", "Show Unplaced Labels"]
N_TRIALS = 3
BASELINE_MS = 2557.5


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
        steps = []
        all_ok = True
        for i, action in enumerate(SEQ):
            cands, obs_ms = M244.capture_uia(qg)
            res = M245.score_click_action(model, mu, sd, idf, cands, action)
            score_ms = res["score_ms"]
            active_ms = obs_ms + score_ms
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
                          "obs_ms": round(obs_ms, 2), "score_ms": round(score_ms, 2),
                          "active_ms": round(active_ms, 2), "wait_ms": wait_ms, "step_ok": ok})
            if not ok:
                all_ok = False
                print(f"[trial {ti+1} step {i+1} {action}] FAIL ok={ok} expected={expected} got={got}", flush=True)
        try:
            ping = call({"op": "ping"}, timeout=3)
            ping_ok = bool(ping and ping.get("ok"))
        except Exception:
            ping_ok = False
        restored = bool(ping_ok and all(state.get(a) == baseline.get(a) for a in ACTIONS))
        row = {"trial": ti + 1, "baseline_checked": baseline, "final_checked": state,
               "steps": steps, "all_steps_ok": all_ok, "restored": restored,
               "trial_seconds": round(time.time() - t_tr, 2)}
        trials.append(row)
        print(f"[trial {ti+1}/3] steps_ok={all_ok} restored={restored} "
              f"active_ms={[s['active_ms'] for s in steps]} wait_ms={[s['wait_ms'] for s in steps]} "
              f"trial_seconds={row['trial_seconds']}", flush=True)
        if not restored:
            aborted = True
            break

    active = [s["active_ms"] for t in trials for s in t["steps"]]
    obs = [s["obs_ms"] for t in trials for s in t["steps"]]
    score = [s["score_ms"] for t in trials for s in t["steps"]]
    n_steps = len(active)
    all_ok = all(t["all_steps_ok"] for t in trials)
    all_restored = all(t["restored"] for t in trials)
    st = stats(active)
    ratio = round(BASELINE_MS / st["median"], 2) if st and st["median"] > 0 else None
    if len(trials) == 3 and all_ok and all_restored and ratio is not None and ratio >= 100.0:
        verdict = "strong"
    elif len(trials) == 3 and all_ok and all_restored and ratio is not None and ratio >= 80.0:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok" if not aborted else "aborted_restore_failed",
        "meta": {"note": "M323 active-step cost on QGIS checkable three-action event-polled forward sequence "
                         "[T,T,M,M,U,U] x3 trials on fresh QGIS pid10408; active_ms = capture_uia_ms + score_ms "
                         "(excludes poll wait/click/screenshot/settle); reference 8B screenshot-only 2557.5ms; "
                         "0 collection; deterministic M220 refit counts 0.5 train min",
                 "baseline_ms": BASELINE_MS, "seconds": round(time.time() - t_all, 1)},
        "summary": {
            "n_trials": len(trials), "n_steps": n_steps,
            "all_steps_ok": all_ok, "all_restored": all_restored,
            "active_ms": st, "obs_ms": stats(obs), "score_ms": stats(score),
            "ratio_vs_screenshot_2557_5ms": ratio,
            "verdict": verdict,
            "strong_100x": bool(verdict == "strong"),
            "partial_80_100x": bool(verdict == "partial"),
            "fail": bool(verdict == "fail"),
        },
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
