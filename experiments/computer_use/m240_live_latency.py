"""M240: live QGIS environment-feedback policy active-step latency benchmark.

Prereg: results/paper/M240_PREREG.md (blocking-instrument for real-GUI cost).
30 iterations of: qgis_observation+dedupe -> menubar filter -> M20.score (features+ranker);
also full-pool scoring diagnostic. No clicks, no collection.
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
import record_chain as RC  # noqa: E402

OUT = ROOT / "results/computer_use/m240_live_latency.json"
N = 30
INSTR = "Click the 'Project' menuitem"


def pct(xs, q):
    return float(np.percentile(np.asarray(xs, dtype=np.float64), q))


def main():
    t_all = time.time()
    from client import call
    try:
        print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
        call({"op": "close_dialogs"}, timeout=3)
    except Exception as e:
        print("[warn] bridge", e, flush=True)
    pyautogui.press("esc")
    time.sleep(0.3)
    qg = M20.find_qgis_window()
    if qg is None:
        raise SystemExit("no QGIS window")
    M20.focus_qg(qg)

    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants} params=7745 ready", flush=True)

    rows = []
    for i in range(N):
        t0 = time.perf_counter()
        obs = RC.qgis_observation()
        cands_all = cb.dedupe(obs.get("affordances") or [], [2560, 1440])
        t_obs = (time.perf_counter() - t0) * 1000.0

        cands_mb = []
        for a in cands_all:
            r = a.get("rect") or [0, 0, 0, 0]
            cx = float(r[0]) + float(r[2]) / 2.0
            cy = float(r[1]) + float(r[3]) / 2.0
            if 0 <= cx < 2560 and 0 <= cy < 60:
                cands_mb.append(a)

        t1 = time.perf_counter()
        bi_m, li_m, _ = M20.score(model, mu, sd, idf, cands_mb, INSTR)
        t_mb = (time.perf_counter() - t1) * 1000.0

        t2 = time.perf_counter()
        bi_f, li_f, _ = M20.score(model, mu, sd, idf, cands_all, INSTR)
        t_full = (time.perf_counter() - t2) * 1000.0

        active = t_obs + t_mb
        rows.append({
            "iter": i + 1, "n_cands_all": len(cands_all), "n_cands_menubar": len(cands_mb),
            "obs_ms": round(t_obs, 2), "score_menubar_ms": round(t_mb, 2),
            "score_full_ms": round(t_full, 2), "active_step_ms": round(active, 2),
            "menubar_top_text": (cands_mb[bi_m].get("text") or "").strip() if cands_mb else None,
            "full_top_text": (cands_all[bi_f].get("text") or "").strip() if cands_all else None,
        })
        if (i + 1) % 5 == 0:
            print(f"[{i+1}/{N}] obs={t_obs:.1f} mb={t_mb:.1f} full={t_full:.1f} active={active:.1f}ms "
                  f"top={rows[-1]['menubar_top_text']!r}", flush=True)
        time.sleep(0.05)

    def stats(key):
        xs = [r[key] for r in rows]
        return {"median": round(pct(xs, 50), 2), "mean": round(float(np.mean(xs)), 2),
                "p25": round(pct(xs, 25), 2), "p75": round(pct(xs, 75), 2),
                "min": round(float(min(xs)), 2), "max": round(float(max(xs)), 2)}

    active_stats = stats("active_step_ms")
    obs_stats = stats("obs_ms")
    mb_stats = stats("score_menubar_ms")
    full_stats = stats("score_full_ms")
    ref_8b_shot = 2557.5
    ref_8b_cand = 83953.0
    ratios = {
        "policy_active_ms": active_stats["median"],
        "eight_b_screenshot_only_median_ms": ref_8b_shot,
        "eight_b_candidate_list_teacher_median_ms": ref_8b_cand,
        "ratio_vs_8b_screenshot": round(ref_8b_shot / active_stats["median"], 3),
        "ratio_vs_8b_candidate_teacher": round(ref_8b_cand / active_stats["median"], 2),
        "meets_1_over_100_vs_8b_screenshot": bool(ref_8b_shot / active_stats["median"] >= 100.0),
        "meets_1_over_100_vs_8b_candidate_teacher": bool(ref_8b_cand / active_stats["median"] >= 100.0),
    }
    res = {
        "status": "ok",
        "meta": {
            "n_iter": len(rows), "instruction": INSTR, "model_params": 7745,
            "sources": ["M22 qgs_observation bridge+UIA", "M220 ranker old68+fanout175 4 variants 7745 params"],
            "excludes": "fixed waits/clicks/human delay; active observation+fil recor+feature+ranker only",
            "seconds_script": round(time.time() - t_all, 1),
            "reference_8b_screenshot_ms": ref_8b_shot,
            "reference_8b_candidate_teacher_ms": ref_8b_cand,
            "note": "M20.score includes candidate normalization + 54-d feature building + MLP forward + lexical2 diagnostic; "
                    "active_step = obs_ms + score_menubar_ms (actual step1 policy path); full-pool score measured separately",
        },
        "active_step_ms": active_stats, "observation_ms": obs_stats,
        "score_menubar_ms": mb_stats, "score_full_ms": full_stats,
        "ratios": ratios,
        "rows": rows,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[active]", active_stats, flush=True)
    print("[obs]", obs_stats, "menubar_score", mb_stats, "full_score", full_stats, flush=True)
    print("[ratios]", json.dumps(ratios, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
