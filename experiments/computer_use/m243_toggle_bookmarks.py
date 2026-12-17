"""M243: reversible state-changing live task - toggle Show Spatial Bookmarks panel.

Prereg: results/paper/M243_PREREG.md
5 trials: baseline screenshot/candidates -> score Click the 'Show Spatial Bookmarks' button ->
click, verify state change (pixel diff / candidate key symdiff) -> click same button -> verify restore.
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
import m241_optimize_observer as M41  # noqa: E402

OUT = ROOT / "results/computer_use/m243_toggle_bookmarks.json"
N_TRIALS = 5
INSTR = "Click the 'Show Spatial Bookmarks' button"
TARGET_CLEAN = "show spatial bookmarks"
PIX_DIFF_CHANGE = 0.2
PIX_DIFF_RESTORE = 0.2
KEY_RESTORE_MAX = 2


def key_set(cands):
    return {( (a.get("text") or "").strip(), tuple(a.get("rect") or []) ) for a in cands}


def capture(qg):
    cands, obs_ms = M41.fast_obs(qg, "targeted")
    shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
    return cands, shot, key_set(cands), obs_ms


def pix_diff(a, b):
    if a.shape != b.shape:
        return 999.0
    return float(np.abs(a - b).mean())


def score_click(model, mu, sd, idf, cands, tag):
    t0 = time.perf_counter()
    bi, li, ph = M20.score(model, mu, sd, idf, cands, INSTR)
    score_ms = (time.perf_counter() - t0) * 1000.0
    top = cands[bi]
    lex = cands[li]
    txt = (top.get("text") or "").strip()
    clean = M36.norm_btn_text(txt)
    r = top.get("rect") or [0, 0, 0, 0]
    cx = float(r[0]) + float(r[2]) / 2.0
    cy = float(r[1]) + float(r[3]) / 2.0
    sel = (clean == TARGET_CLEAN)
    safe = (clean == TARGET_CLEAN) and (0 <= cx < 2560 and 0 <= cy < 1440)
    clicked = False
    if safe:
        pyautogui.moveTo(cx, cy, duration=0.05)
        pyautogui.click(cx, cy)
        clicked = True
    return {"tag": tag, "instruction": INSTR, "n_cands": len(cands),
            "model_top1_text": txt, "model_top1_rect": r, "top_enabled": top.get("enabled"),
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
    for ti in range(N_TRIALS):
        t_tr = time.time()
        M36.esc_until_closed(0)
        M20.focus_qg(qg)
        time.sleep(0.4)
        base_cands, base_shot, base_keys, base_obs_ms = capture(qg)
        res1 = score_click(model, mu, sd, idf, base_cands, "first")
        if res1["clicked"]:
            time.sleep(1.0)
        after_cands, after_shot, after_keys, after_obs_ms = capture(qg)
        pd_after = pix_diff(after_shot, base_shot)
        sym_after = sorted(list(base_keys - after_keys)) + sorted(list(after_keys - base_keys))
        state_changed = bool(pd_after > PIX_DIFF_CHANGE or len(sym_after) > 0)
        changed_texts = [str(x[0]) for x in sym_after][:30]

        res2 = {"tag": "restore", "instruction": INSTR, "selected_correct": False, "safe": False,
                "clicked": False, "model_top1_text": None}
        restored = False
        recovery_used = False
        pd_restore = None
        sym_restore = []
        restored_cands = restored_shot = restored_keys = None
        restored_obs_ms = None
        if res1["clicked"]:
            res2 = score_click(model, mu, sd, idf, after_cands, "restore")
            if res2["clicked"]:
                time.sleep(1.0)
            restored_cands, restored_shot, restored_keys, restored_obs_ms = capture(qg)
            pd_restore = pix_diff(restored_shot, base_shot)
            sym_restore = sorted(list(base_keys - restored_keys)) + sorted(list(restored_keys - base_keys))
            restored = bool(pd_restore < PIX_DIFF_RESTORE and len(sym_restore) <= KEY_RESTORE_MAX)
            if not restored:
                # one recovery click fallback (pre-registered max 1)
                rec = score_click(model, mu, sd, idf, restored_cands, "recovery")
                recovery_used = True
                if rec["clicked"]:
                    time.sleep(1.0)
                restored_cands, restored_shot, restored_keys, restored_obs_ms = capture(qg)
                pd_restore = pix_diff(restored_shot, base_shot)
                sym_restore = sorted(list(base_keys - restored_keys)) + sorted(list(restored_keys - base_keys))
                restored = bool(pd_restore < PIX_DIFF_RESTORE and len(sym_restore) <= KEY_RESTORE_MAX)
                res2["recovery"] = rec
        else:
            # no first click -> no state change; baseline unchanged
            restored = True
            restored_cands, restored_shot, restored_keys = after_cands, after_shot, after_keys
            pd_restore = pd_after
            sym_restore = sym_after

        full_ok = bool(
            res1["selected_correct"] and res1["safe"] and res1["clicked"] and
            state_changed and
            res2.get("selected_correct") and res2.get("safe") and res2.get("clicked") and
            restored and not recovery_used
        )
        row = {
            "trial": ti + 1, "n_cands_base": len(base_cands),
            "base_obs_ms": round(base_obs_ms, 2), "after_obs_ms": round(after_obs_ms, 2),
            "restore_obs_ms": None if restored_obs_ms is None else round(restored_obs_ms, 2),
            "first": res1, "restore_action": res2,
            "pixel_diff_after": round(pd_after, 4),
            "key_symdiff_after_count": len(sym_after),
            "key_symdiff_after_sample": changed_texts,
            "bookmarks_related_changed": any("bookmark" in t.lower() for t in changed_texts),
            "state_changed": state_changed,
            "pixel_diff_restore": round(pd_restore, 4) if pd_restore is not None else None,
            "key_symdiff_restore_count": len(sym_restore),
            "key_symdiff_restore_sample": [str(x[0]) for x in sym_restore][:30],
            "restored": restored, "recovery_used": recovery_used,
            "full_success": full_ok, "trial_seconds": round(time.time() - t_tr, 2),
        }
        trials.append(row)
        print(f"[{ti+1}/{N_TRIALS}] top={res1['model_top1_text']!r} sel={res1['selected_correct']} "
              f"pd_after={pd_after:.4f} keysdiff={len(sym_after)} changed={state_changed} "
              f"bm_rel={row['bookmarks_related_changed']} | restore top={res2.get('model_top1_text')!r} "
              f"pd_restore={row['pixel_diff_restore']} keysdiff_restore={len(sym_restore)} "
              f"restored={restored} rec={recovery_used} OK={full_ok}", flush=True)
        if not restored:
            print("[abort] restoration failed; stopping remaining trials", flush=True)
            aborted = True
            break

    n = len(trials)
    succ = sum(1 for t in trials if t["full_success"])
    changed = sum(1 for t in trials if t["state_changed"])
    restored_n = sum(1 for t in trials if t["restored"])
    if restored_n != n or succ <= 2:
        verdict = "fail"
    elif succ >= 4:
        verdict = "strong"
    elif succ == 3:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok" if not aborted else "aborted_restore_failed",
        "meta": {
            "n_trials": n, "instruction": INSTR, "pixel_diff_change_threshold": PIX_DIFF_CHANGE,
            "pixel_diff_restore_threshold": PIX_DIFF_RESTORE, "key_restore_max": KEY_RESTORE_MAX,
            "model_params": 7745, "seconds": round(time.time() - t_all, 1),
            "note": "toggle Show Spatial Bookmarks via optimized observer; verify pixel/key state change and restoration",
        },
        "summary": {
            "n": n, "full_success": succ, "state_changed": changed, "restored": restored_n,
            "verdict": verdict, "strong_ge_4": bool(succ >= 4 and restored_n == n),
            "partial_3": bool(succ == 3 and restored_n == n),
            "fail_le_2": bool(succ <= 2 or restored_n != n),
        },
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
