"""M329: read-only API timing breakdown + composition of restricted Button+CheckBox UIA pool.

Prereg: results/paper/M329_PREREG.md
Fresh QGIS pid 10408; 10 reps; times descendants(Button), descendants(CheckBox),
window_text(), rectangle(), is_enabled(), dedupe and full restricted capture reference.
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

import candidate_bench as cb  # noqa: E402
import m220_paraphrase_policy as M20  # noqa: E402

OUT = ROOT / "results/computer_use/m329_restricted_pool_api_timing.json"
N_REPS = 10


def med(xs):
    return round(float(np.median(xs)), 2)


def restricted_capture_ref(qg):
    t0 = time.perf_counter()
    out = []
    seen = set()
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


def main():
    t_all = time.time()
    qg = M20.find_qgis_window()
    if qg is None:
        raise SystemExit("no QGIS window")
    M20.focus_qg(qg)
    time.sleep(0.3)
    reps = []
    for i in range(N_REPS):
        # enumeration
        t0 = time.perf_counter()
        elems = {}
        for ct in ("Button", "CheckBox"):
            try:
                elems[ct] = list(qg.descendants(control_type=ct))
            except Exception:
                elems[ct] = []
        enum_ms = (time.perf_counter() - t0) * 1000.0
        n_raw = {ct: len(elems[ct]) for ct in elems}
        # per-control API timings
        t_wt = t_rect = t_en = 0.0
        out = []
        seen = set()
        n_empty = n_small = n_dup = n_kept = n_enabled = 0
        for ct in ("Button", "CheckBox"):
            for c in elems[ct]:
                t1 = time.perf_counter()
                try:
                    t = (c.window_text() or "").strip()
                except Exception:
                    t = ""
                t_wt += time.perf_counter() - t1
                if not t:
                    n_empty += 1
                    continue
                t1 = time.perf_counter()
                try:
                    r = c.rectangle()
                    w, h = r.width(), r.height()
                except Exception:
                    w = h = 0
                t_rect += time.perf_counter() - t1
                if w < 4 or h < 4:
                    n_small += 1
                    continue
                box = [int(r.left), int(r.top), w, h]
                key = (t, tuple(box))
                if key in seen:
                    n_dup += 1
                    continue
                seen.add(key)
                t1 = time.perf_counter()
                try:
                    en = bool(c.is_enabled())
                except Exception:
                    en = False
                t_en += time.perf_counter() - t1
                if en:
                    n_enabled += 1
                n_kept += 1
                out.append({"text": t, "rect": box, "cls": ct, "control_type": ct,
                            "class_name": "", "path": "", "enabled": en, "kind": "uia",
                            "shortcut": "", "objectName": ""})
        t1 = time.perf_counter()
        ded = cb.dedupe(out, [2560, 1440])
        dedupe_ms = (time.perf_counter() - t1) * 1000.0
        _, ref_ms = restricted_capture_ref(qg)
        row = {
            "rep": i + 1,
            "n_raw_button": n_raw.get("Button", 0), "n_raw_checkbox": n_raw.get("CheckBox", 0),
            "enum_ms": round(enum_ms, 2),
            "window_text_ms": round(t_wt * 1000.0, 2),
            "rectangle_ms": round(t_rect * 1000.0, 2),
            "is_enabled_ms": round(t_en * 1000.0, 2),
            "dedupe_ms": round(dedupe_ms, 2),
            "ref_total_ms": round(ref_ms, 2),
            "n_kept": n_kept, "n_deduped": len(ded), "n_enabled": n_enabled,
            "n_empty": n_empty, "n_small": n_small, "n_dup": n_dup,
        }
        reps.append(row)
        print(f"[rep {i+1}/{N_REPS}] enum={row['enum_ms']} wt={row['window_text_ms']} rect={row['rectangle_ms']} "
              f"en={row['is_enabled_ms']} dedupe={row['dedupe_ms']} ref={row['ref_total_ms']} "
              f"kept={n_kept} dedup={len(ded)} enabled={n_enabled} raw={n_raw}", flush=True)

    keys = ["enum_ms", "window_text_ms", "rectangle_ms", "is_enabled_ms", "dedupe_ms", "ref_total_ms"]
    summary = {k: med([r[k] for r in reps]) for k in keys}
    per_control = summary["window_text_ms"] + summary["rectangle_ms"] + summary["is_enabled_ms"]
    enum = summary["enum_ms"]
    total_parts = enum + per_control + summary["dedupe_ms"]
    share_enum = round(enum / total_parts, 4) if total_parts else None
    share_per_control = round(per_control / total_parts, 4) if total_parts else None
    if share_enum is not None and share_enum >= 0.50:
        verdict = "enumeration-dominant"
    elif share_per_control is not None and share_per_control >= 0.50:
        verdict = "per-control-api-dominant"
    else:
        verdict = "mixed"
    comp = {
        "n_raw_button_median": int(np.median([r["n_raw_button"] for r in reps])),
        "n_raw_checkbox_median": int(np.median([r["n_raw_checkbox"] for r in reps])),
        "n_kept_median": int(np.median([r["n_kept"] for r in reps])),
        "n_deduped_median": int(np.median([r["n_deduped"] for r in reps])),
        "n_enabled_median": int(np.median([r["n_enabled"] for r in reps])),
        "n_empty_median": int(np.median([r["n_empty"] for r in reps])),
        "n_small_median": int(np.median([r["n_small"] for r in reps])),
        "n_dup_median": int(np.median([r["n_dup"] for r in reps])),
    }
    res = {
        "status": "ok",
        "meta": {"note": "M329 read-only API timing breakdown + composition of restricted Button+CheckBox UIA "
                         "pool on fresh QGIS pid10408; 10 reps; 0 training/0 collection",
                 "n_reps": N_REPS, "seconds": round(time.time() - t_all, 1)},
        "summary_ms": summary,
        "per_control_sum_ms": round(per_control, 2),
        "parts_sum_ms": round(total_parts, 2),
        "share_enum": share_enum, "share_per_control": share_per_control,
        "share_dedupe": round(summary["dedupe_ms"] / total_parts, 4) if total_parts else None,
        "potential_save_skip_is_enabled_ms": summary["is_enabled_ms"],
        "composition": comp,
        "verdict": verdict,
        "reps": reps,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary_ms]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[composition]", json.dumps(comp, ensure_ascii=False), flush=True)
    print(f"[verdict] {verdict} share_enum={share_enum} share_per_control={share_per_control} "
          f"dedupe_share={res['share_dedupe']} skip_is_enabled_save={summary['is_enabled_ms']}ms", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
