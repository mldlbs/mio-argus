"""M311: read-only diagnostic of Temporal Controller panel-close pixel residual (blocking-instrument).

Prereg: results/paper/M311_PREREG.md
Fresh QGIS pid 10408; 2 open/close cycles; capture pd vs baseline at +0.05/0.2/0.5/1.0/2.0s
after checked returns False; verdict animation-timing vs persistent-residual.
0 collection; deterministic M220 refit ~30s (0.5 train min).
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

OUT = ROOT / "results/computer_use/m311_diagnose_temporal_panel_close.json"
ACTIONS = ["Temporal Controller", "Show Map Tips", "Show Unplaced Labels"]
N_CYCLES = 2
DELAYS = [0.05, 0.2, 0.5, 1.0, 2.0]


def checked_of(name):
    a = M245.read_action(name)
    return None if a is None else a.get("checked")


def shot():
    return np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)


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

    cycles = []
    for ci in range(N_CYCLES):
        t_c = time.time()
        pyautogui.press("esc")
        M20.focus_qg(qg)
        time.sleep(0.4)
        baseline = {a: checked_of(a) for a in ACTIONS}
        base_cands, _ = M244.capture_uia(qg)
        base_keys = M244.key_set(base_cands)
        base_shot = shot()

        # open
        cands, _ = M244.capture_uia(qg)
        r_open = M245.score_click_action(model, mu, sd, idf, cands, "Temporal Controller")
        t_poll = time.perf_counter()
        got_open = checked_of("Temporal Controller")
        while got_open is not True and (time.perf_counter() - t_poll) < 2.0:
            time.sleep(0.1)
            got_open = checked_of("Temporal Controller")
        wait_open_ms = round((time.perf_counter() - t_poll) * 1000.0, 2)
        time.sleep(0.5)
        open_shot = shot()
        pd_open = M244.pix_diff(open_shot, base_shot)

        # close
        cands, _ = M244.capture_uia(qg)
        r_close = M245.score_click_action(model, mu, sd, idf, cands, "Temporal Controller")
        t_poll = time.perf_counter()
        got_close = checked_of("Temporal Controller")
        while got_close is not False and (time.perf_counter() - t_poll) < 2.0:
            time.sleep(0.1)
            got_close = checked_of("Temporal Controller")
        wait_close_ms = round((time.perf_counter() - t_poll) * 1000.0, 2)
        t_closed = time.perf_counter()

        curve = []
        for d in DELAYS:
            target = t_closed + d
            while time.perf_counter() < target:
                time.sleep(0.005)
            s = shot()
            curve.append({
                "delay_s": d,
                "pd_vs_base": round(M244.pix_diff(s, base_shot), 4),
                "pd_vs_open": round(M244.pix_diff(s, open_shot), 4),
                "elapsed_s": round(time.perf_counter() - t_closed, 3),
                "checked_temporal": checked_of("Temporal Controller"),
            })
        final_cands, _ = M244.capture_uia(qg)
        final_keys = M244.key_set(final_cands)
        sym = list(base_keys - final_keys) + list(final_keys - base_keys)
        final_checked = {a: checked_of(a) for a in ACTIONS}
        row = {
            "cycle": ci + 1,
            "baseline_checked": baseline,
            "open": {"top1": r_open["model_top1_text"], "selected_correct": r_open["selected_correct"],
                     "safe": r_open["safe"], "clicked": r_open["clicked"],
                     "got_checked": got_open, "wait_ms": wait_open_ms, "pd_vs_base": round(float(pd_open), 4)},
            "close": {"top1": r_close["model_top1_text"], "selected_correct": r_close["selected_correct"],
                      "safe": r_close["safe"], "clicked": r_close["clicked"],
                      "got_checked": got_close, "wait_ms": wait_close_ms},
            "curve": curve,
            "final_checked": final_checked,
            "merged_restored": bool(got_open is True and got_close is False
                                    and all(final_checked.get(a) == baseline.get(a) for a in ACTIONS)),
            "final_key_symdiff": len(sym),
            "cycle_seconds": round(time.time() - t_c, 2),
        }
        cycles.append(row)
        print(f"[cycle {ci+1}] open={got_open} wait={wait_open_ms}ms pd_open={pd_open:.4f} "
              f"close={got_close} wait={wait_close_ms}ms final={final_checked} sym={len(sym)} restored={row['merged_restored']}", flush=True)
        for pt in curve:
            print(f"   +{pt['delay_s']}s pd_base={pt['pd_vs_base']} pd_open={pt['pd_vs_open']} checked={pt['checked_temporal']}", flush=True)

    # verdict per cycle using 2.0s point
    verdicts = []
    for c in cycles:
        p2 = [pt for pt in c["curve"] if pt["delay_s"] == 2.0][0]
        p005 = [pt for pt in c["curve"] if pt["delay_s"] == 0.05][0]
        if p2["pd_vs_base"] <= 0.05 and (p005["pd_vs_base"] >= 5 * max(p2["pd_vs_base"], 1e-6) or p2["pd_vs_base"] <= 0.01):
            verdicts.append("animation-timing")
        elif p2["pd_vs_base"] > 0.05:
            verdicts.append("persistent-residual")
        else:
            verdicts.append("mixed-uncertain")
    verdict = "animation-timing" if all(v == "animation-timing" for v in verdicts) else (
        "persistent-residual" if any(v == "persistent-residual" for v in verdicts) else "mixed-uncertain")
    res = {
        "status": "ok",
        "meta": {
            "note": "M311 read-only diagnostic: Temporal panel open/close pixel residual timing on fresh QGIS pid 10408; "
                    "0 collection; deterministic M220 refit counts 0.5 train min; blocking-instrument for M309 pixel caveat",
            "n_cycles": N_CYCLES, "delays_s": DELAYS, "seconds": round(time.time() - t_all, 1),
        },
        "verdict": verdict, "verdicts_by_cycle": verdicts,
        "cycles": cycles,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", verdict, "| per-cycle", verdicts, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
