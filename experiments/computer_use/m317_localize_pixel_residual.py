"""M317: read-only localization of small pixel residual after Temporal three-action sequence.

Prereg: results/paper/M317_PREREG.md
Fresh QGIS pid 10408; single forward sequence [T,T,M,M,U,U]; 0.7s settle; final vs baseline
per-pixel max-channel diff: counts >5/10/25, bbox, centroid, fraction of weighted diff inside
the 3 action UIA rects. Verdict localized-to-controls / dispersed / mixed. 0 collection.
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

OUT = ROOT / "results/computer_use/m317_localize_pixel_residual.json"
SEQ = ["Temporal Controller", "Temporal Controller", "Show Map Tips", "Show Map Tips",
       "Show Unplaced Labels", "Show Unplaced Labels"]
ACTIONS = ["Temporal Controller", "Show Map Tips", "Show Unplaced Labels"]


def checked_of(name):
    a = M245.read_action(name)
    return None if a is None else a.get("checked")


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

    pyautogui.press("esc")
    M20.focus_qg(qg)
    time.sleep(0.4)
    baseline = {a: checked_of(a) for a in ACTIONS}
    rects = {a: (M245.read_action(a) or {}).get("rect") for a in ACTIONS}
    base_cands, _ = M244.capture_uia(qg)
    base_keys = M244.key_set(base_cands)
    base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)

    state = dict(baseline)
    steps = []
    for i, action in enumerate(SEQ):
        cands, _ = M244.capture_uia(qg)
        res = M245.score_click_action(model, mu, sd, idf, cands, action)
        previous = state.get(action)
        expected = (not previous) if previous is not None else None
        got = previous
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
                      "clicked": res["clicked"], "checked_before": previous,
                      "expected_checked": expected, "got_checked": got, "wait_ms": wait_ms, "step_ok": ok})
        print(f"[step {i+1} {action}] top={res['model_top1_text']!r} ok={ok} wait={wait_ms}ms got={got}", flush=True)

    time.sleep(0.7)
    final_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
    final_cands, _ = M244.capture_uia(qg)
    final_keys = M244.key_set(final_cands)
    sym = list(base_keys - final_keys) + list(final_keys - base_keys)
    final_checked = {a: checked_of(a) for a in ACTIONS}

    absdiff = np.abs(final_shot - base_shot)
    mean_abs = float(absdiff.mean())
    d = absdiff.max(axis=2)
    H, W = d.shape
    total_d = float(d.sum())

    mask_union = np.zeros((H, W), dtype=bool)
    rect_info = {}
    for a in ACTIONS:
        r = rects.get(a)
        if r and len(r) == 4:
            x1 = max(0, int(r[0])); y1 = max(0, int(r[1]))
            x2 = min(W, int(r[0]) + int(r[2])); y2 = min(H, int(r[1]) + int(r[3]))
            mask_union[y1:y2, x1:x2] = True
            rect_info[a] = [x1, y1, x2 - x1, y2 - y1]
        else:
            rect_info[a] = None
    inside_sum = float(d[mask_union].sum()) if mask_union.any() else 0.0
    frac_inside = round(inside_sum / total_d, 4) if total_d > 0 else None

    def bbox_of(mask):
        ys, xs = np.where(mask)
        if len(xs) == 0:
            return None
        return {"x1": int(xs.min()), "y1": int(ys.min()), "x2": int(xs.max()) + 1, "y2": int(ys.max()) + 1,
                "w": int(xs.max() - xs.min() + 1), "h": int(ys.max() - ys.min() + 1)}

    bb10 = bbox_of(d > 10)
    area_frac_10 = None
    if bb10:
        area_frac_10 = round(bb10["w"] * bb10["h"] / float(W * H), 4)
    rowsum = d.sum(axis=1)
    colsum = d.sum(axis=0)
    ys, xs = np.mgrid[0:H, 0:W]
    cx = float((xs * d).sum() / total_d) if total_d > 0 else None
    cy = float((ys * d).sum() / total_d) if total_d > 0 else None

    if frac_inside is not None and frac_inside >= 0.80:
        verdict = "localized-to-controls"
    elif frac_inside is not None and (frac_inside < 0.50 or (area_frac_10 is not None and area_frac_10 > 0.50)):
        verdict = "dispersed"
    else:
        verdict = "mixed"

    res = {
        "status": "ok",
        "meta": {"note": "M317 read-only localization of residual pixel diff after forward Temporal three-action "
                         "sequence with 0.7s settle on fresh QGIS pid 10408; 0 collection; deterministic M220 refit "
                         "counts 0.5 train min", "seconds": round(time.time() - t_all, 1)},
        "sequence": SEQ, "steps": steps,
        "baseline_checked": baseline, "final_checked": final_checked,
        "restored_checked": bool(all(final_checked.get(a) == baseline.get(a) for a in ACTIONS)),
        "final_symdiff": len(sym),
        "rects": rect_info,
        "pixel": {
            "mean_abs": round(mean_abs, 4),
            "max_abs": round(float(absdiff.max()), 2),
            "d_gt_5": int((d > 5).sum()), "d_gt_10": int((d > 10).sum()), "d_gt_25": int((d > 25).sum()),
            "bbox_d_gt_5": bbox_of(d > 5), "bbox_d_gt_10": bb10,
            "bbox10_area_frac": area_frac_10,
            "weighted_centroid": [round(cx, 1) if cx is not None else None,
                                 round(cy, 1) if cy is not None else None],
            "weighted_frac_inside_action_rects": frac_inside,
            "frac_pixels_gt_10_inside_action_rects": (
                round(float((d > 10)[mask_union].sum()) / max(1, int((d > 10).sum())), 4)
                if mask_union.any() else None),
            "top5_rows": [[int(i), round(float(rowsum[i]), 1)] for i in np.argsort(rowsum)[-5:][::-1]],
            "top5_cols": [[int(i), round(float(colsum[i]), 1)] for i in np.argsort(colsum)[-5:][::-1]],
        },
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[pixel]", json.dumps(res["pixel"], ensure_ascii=False), flush=True)
    print("[verdict]", verdict, "restored", res["restored_checked"], "symdiff", len(sym), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
