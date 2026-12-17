"""M241: optimize live QGIS observation latency using cached main-window UIA wrapper
and targeted control-type queries; verify candidate/top1 consistency and recompute active step.
Prereg: results/paper/M241_PREREG.md (blocking-instrument; 0 collection, 0 clicks).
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

OUT = ROOT / "results/computer_use/m241_optimized_observation.json"
TYPES = ("MenuItem", "TreeItem", "Button", "TabItem", "Edit", "ListItem")
INSTR = "Click the 'Project' menuitem"


def pct(xs, q):
    return float(np.percentile(np.asarray(xs, dtype=np.float64), q))


def bridge_struct():
    from client import call
    st = call({"op": "structure"}, timeout=5) or {}
    actions = st.get("actions") or []
    widgets = st.get("widgets") or []
    seen = set()
    cand = []
    for a in actions:
        t = (a.get("text") or "").strip()
        r = a.get("rect")
        if not t or not r or not a.get("enabled", True):
            continue
        key = (t, tuple(r))
        if key in seen:
            continue
        seen.add(key)
        cand.append({"text": t, "rect": r, "cls": "QAction", "path": "",
                     "enabled": True, "kind": "action", "shortcut": a.get("shortcut") or ""})
    for w in widgets:
        t = (w.get("text") or "").strip()
        r = w.get("rect")
        if not t or not r or not w.get("enabled", True):
            continue
        key = (t, tuple(r))
        if key in seen:
            continue
        seen.add(key)
        cand.append({"text": t, "rect": r, "cls": w.get("class", ""),
                     "path": w.get("path", ""), "enabled": True, "kind": "widget",
                     "objectName": w.get("objectName", "")})
    return cand


def fast_obs(qg, mode):
    t0 = time.perf_counter()
    cand = bridge_struct()
    seen = {(c["text"], tuple(c["rect"])) for c in cand}
    if mode == "cached_all":
        descs = qg.descendants()
    elif mode == "targeted":
        descs = []
        for ct in TYPES:
            try:
                descs.extend(qg.descendants(control_type=ct))
            except Exception:
                pass
    else:
        raise ValueError(mode)
    for c in descs:
        try:
            ct = c.element_info.control_type
            if ct not in TYPES:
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
    cands = cb.dedupe(cand, [2560, 1440])
    return cands, (time.perf_counter() - t0) * 1000.0


def filter_mb(cands):
    out = []
    for a in cands:
        r = a.get("rect") or [0, 0, 0, 0]
        cx = float(r[0]) + float(r[2]) / 2.0
        cy = float(r[1]) + float(r[3]) / 2.0
        if 0 <= cx < 2560 and 0 <= cy < 60:
            out.append(a)
    return out


def keyset(cands):
    return {(a.get("text") or "", tuple(a.get("rect") or [])) for a in cands}


def stats(xs):
    return {"median": round(pct(xs, 50), 2), "mean": round(float(np.mean(xs)), 2),
            "p25": round(pct(xs, 25), 2), "p75": round(pct(xs, 75), 2),
            "min": round(float(min(xs)), 2), "max": round(float(max(xs)), 2)}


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
    print(f"[model] ready rows={n_rows} variants={n_variants}", flush=True)

    # baseline current observation (10 iterations)
    base_ms, base_last = [], None
    for i in range(10):
        t0 = time.perf_counter()
        obs = RC.qgis_observation()
        cands = cb.dedupe(obs.get("affordances") or [], [2560, 1440])
        base_ms.append((time.perf_counter() - t0) * 1000.0)
        base_last = cands
        time.sleep(0.03)
    print(f"[baseline] median={np.median(base_ms):.1f}ms n={len(base_last)}", flush=True)
    base_keys = keyset(base_last)

    variants = {}
    for mode in ("cached_all", "targeted"):
        ms, last = [], None
        for i in range(20):
            cands, dt = fast_obs(qg, mode)
            ms.append(dt)
            last = cands
            time.sleep(0.03)
        inter = len(base_keys & keyset(last))
        union = len(base_keys | keyset(last))
        mb = filter_mb(last)
        bi, li, ph = M20.score(model, mu, sd, idf, mb, INSTR)
        top = (mb[bi].get("text") or "").strip() if mb else None
        variants[mode] = {
            "obs_ms": stats(ms), "n_cands_last": len(last), "n_menubar_last": len(mb),
            "candidate_keys_base": len(base_keys), "candidate_keys_opt": len(keyset(last)),
            "key_intersection": inter, "key_union": union, "key_jaccard": round(inter / max(union, 1), 4),
            "keys_equal": bool(base_keys == keyset(last)),
            "menubar_top_text": top, "top1_correct": (top == "Project"),
        }
        print(f"[{mode}] median={np.median(ms):.1f}ms n={len(last)} mb={len(mb)} keys_equal={base_keys == keyset(last)} "
              f"jac={variants[mode]['key_jaccard']} top={top!r}", flush=True)

    # choose best by median obs_ms
    best_mode = min(variants, key=lambda m: variants[m]["obs_ms"]["median"])
    best = variants[best_mode]
    # measure optimized menubar scoring median 10 times on latest pool snapshot (need re-observe once best)
    cands_best, dt_best = fast_obs(qg, best_mode)
    mb = filter_mb(cands_best)
    score_ms = []
    top_text = None
    for _ in range(10):
        t0 = time.perf_counter()
        bi, li, ph = M20.score(model, mu, sd, idf, mb, INSTR)
        score_ms.append((time.perf_counter() - t0) * 1000.0)
        top_text = (mb[bi].get("text") or "").strip() if mb else None
    score_stat = stats(score_ms)
    opt_obs_med = best["obs_ms"]["median"]
    active_med = round(opt_obs_med + score_stat["median"], 2)
    base_active_med = round(float(np.median(base_ms)) + score_stat["median"], 2)
    ref_shot = 2557.5
    ref_teacher = 83953.0
    consistency_ok = bool(best["top1_correct"] and best["key_jaccard"] >= 0.98)
    if not consistency_ok:
        verdict = "fail"
    elif opt_obs_med <= 500.0:
        verdict = "strong"
    elif opt_obs_med <= 1000.0:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok",
        "meta": {
            "n_baseline_iter": 10, "n_opt_iter": 20, "types": list(TYPES), "instruction": INSTR,
            "model_params": 7745, "current_baseline_obs_ms": stats(base_ms),
            "reference_8b_screenshot_ms": ref_shot, "reference_8b_candidate_teacher_ms": ref_teacher,
            "best_mode": best_mode, "seconds": round(time.time() - t_all, 1),
            "honesty": "optimized observation still full live UIA+bridge read; no clicks; candidate consistency reported",
        },
        "variants": variants,
        "best": {
            "mode": best_mode, "obs_ms": best["obs_ms"],
            "menubar_score_ms": score_stat, "active_step_ms": active_med,
            "current_active_ms_same_session": base_active_med,
            "menubar_top_text": top_text, "consistency_ok": consistency_ok,
            "ratio_vs_8b_screenshot": round(ref_shot / active_med, 3),
            "ratio_vs_8b_candidate_teacher": round(ref_teacher / active_med, 2),
            "meets_1_over_100_vs_8b_screenshot": bool(ref_shot / active_med >= 100.0),
            "meets_1_over_100_vs_candidate_teacher": bool(ref_teacher / active_med >= 100.0),
        },
        "verdict_best_obs": verdict,
        "strong_le_500ms": bool(consistency_ok and opt_obs_med <= 500.0),
        "partial_500_1000ms": bool(consistency_ok and 500.0 < opt_obs_med <= 1000.0),
        "fail_gt_1000_or_inconsistent": bool((not consistency_ok) or opt_obs_med > 1000.0),
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[variants]", {k: {"obs": v["obs_ms"], "keys_equal": v["keys_equal"], "jac": v["key_jaccard"], "top": v["menubar_top_text"]} for k, v in variants.items()}, flush=True)
    print("[best]", json.dumps(res["best"], ensure_ascii=False), flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
