"""M325: read-only per-control-type timing breakdown of M244.capture_uia on QGIS (10 reps).

Prereg: results/paper/M325_PREREG.md
Fresh QGIS pid 10408; no clicks/input; times descendants(control_type=ct) + same filters for
each type; reports per-type median ms/count/share and whole-pool capture_uia reference.
0 training, 0 collection.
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

import m220_paraphrase_policy as M20  # noqa: E402
import m244_checkable_temporal_toggle as M244  # noqa: E402

OUT = ROOT / "results/computer_use/m325_capture_uia_per_type_timing.json"
N_REPS = 10


def median(xs):
    return round(float(np.median(xs)), 2)


def main():
    t_all = time.time()
    print("[bridge-ready]", flush=True)
    qg = M20.find_qgis_window()
    if qg is None:
        raise SystemExit("no QGIS window")
    M20.focus_qg(qg)
    time.sleep(0.3)
    reps = []
    per_type = {ct: {"ms": [], "n_raw": [], "n_kept": []} for ct in M244.TYPES}
    for r in range(N_REPS):
        row = {}
        total_types = 0.0
        for ct in M244.TYPES:
            t0 = time.perf_counter()
            try:
                elems = qg.descendants(control_type=ct)
            except Exception:
                elems = []
            raw = len(elems)
            kept = 0
            seen = set()
            for c in elems:
                try:
                    t = (c.window_text() or "").strip()
                    if not t:
                        continue
                    rc = c.rectangle()
                    if rc.width() < 4 or rc.height() < 4:
                        continue
                    box = [int(rc.left), int(rc.top), int(rc.width()), int(rc.height())]
                    key = (t, tuple(box))
                    if key in seen:
                        continue
                    seen.add(key)
                    kept += 1
                except Exception:
                    continue
            ms = (time.perf_counter() - t0) * 1000.0
            total_types += ms
            per_type[ct]["ms"].append(round(ms, 2))
            per_type[ct]["n_raw"].append(raw)
            per_type[ct]["n_kept"].append(kept)
            row[ct] = {"ms": round(ms, 2), "raw": raw, "kept": kept}
        tw0 = time.perf_counter()
        cands, whole_ms = M244.capture_uia(qg)
        whole_ms = round((time.perf_counter() - tw0) * 1000.0, 2)
        reps.append({"rep": r + 1, "per_type": row, "types_sum_ms": round(total_types, 2),
                     "whole_capture_ms": whole_ms, "whole_kept": len(cands)})
        print(f"[rep {r+1}/{N_REPS}] types_sum={total_types:.1f}ms whole={whole_ms:.1f}ms kept={len(cands)} "
              f"top={max(row.items(), key=lambda kv: kv[1]['ms'])}", flush=True)

    type_summary = {}
    for ct in M244.TYPES:
        d = per_type[ct]
        type_summary[ct] = {
            "ms_median": median(d["ms"]), "ms_min": round(min(d["ms"]), 2), "ms_max": round(max(d["ms"]), 2),
            "n_raw_last": d["n_raw"][-1], "n_kept_last": d["n_kept"][-1],
            "n_kept_median": int(np.median(d["n_kept"])),
        }
    total_by_type_med = sum(v["ms_median"] for v in type_summary.values())
    for ct, v in type_summary.items():
        v["share_of_type_med_sum"] = round(v["ms_median"] / total_by_type_med, 4) if total_by_type_med > 0 else None
    ranked = sorted(type_summary.items(), key=lambda kv: kv[1]["ms_median"], reverse=True)
    top_ct, top_v = ranked[0]
    top_share = top_v["share_of_type_med_sum"]
    two_share = top_v["share_of_type_med_sum"] + ranked[1][1]["share_of_type_med_sum"]
    if top_share is not None and top_share >= 0.50:
        verdict = "single-type-dominant"
    elif two_share >= 0.50:
        verdict = "two-type-dominant"
    else:
        verdict = "spread"
    whole_med = median([r["whole_capture_ms"] for r in reps])
    types_sum_med = median([r["types_sum_ms"] for r in reps])
    res = {
        "status": "ok",
        "meta": {"note": "M325 read-only per-control-type timing of M244.capture_uia on QGIS pid10408; 10 reps; "
                         "no clicks/input; 0 training/0 collection",
                 "n_reps": N_REPS, "seconds": round(time.time() - t_all, 1),
                 "whole_capture_ms_median": whole_med, "types_sum_ms_median": types_sum_med},
        "dominant_type": top_ct, "dominant_share": top_share,
        "top2_types": [ranked[0][0], ranked[1][0]], "top2_share": round(two_share, 4),
        "verdict": verdict,
        "types": {ct: type_summary[ct] for ct in M244.TYPES},
        "reps": reps,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[types]", json.dumps(type_summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {verdict} dominant={top_ct} share={top_share} top2={two_share:.4f} "
          f"whole_median={whole_med}ms types_sum_median={types_sum_med}ms", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
