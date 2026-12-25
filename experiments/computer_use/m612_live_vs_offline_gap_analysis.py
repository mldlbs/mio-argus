"""M612: read-only live-vs-offline gap analysis for M611 live triple-TTA vs M610 offline ablation.
Reads existing JSONs only; 0 training, 0 collection, no model inference, no app launches.
Prereg: results/paper/M612_PREREG.md.
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m612_live_vs_offline_gap_analysis.json"
LIVE = ROOT / "results/computer_use/m611_gimp_learned_ensemble_live.json"
ABL = ROOT / "results/computer_use/m610_seedwise_tta_ablation.json"
W = 392


def main():
    live = json.loads(LIVE.read_text(encoding="utf-8"))
    abl = json.loads(ABL.read_text(encoding="utf-8"))
    off_rows = {int(r["task"]): r for r in abl["rows"]["triple_tta"]}
    live_rows = {int(r["task"]): r for r in live["tasks"]}
    rows = []
    for tid in sorted(live_rows):
        lr = live_rows[tid]
        orow = off_rows.get(tid)
        if lr.get("error") or lr.get("d_pred") is None or orow is None:
            rows.append({"task": tid, "error": lr.get("error"), "comparable": False})
            continue
        pkk = float(lr["px_per_key"])
        probe_dir = int(lr["probe"]["direction"]) if lr.get("probe") else 0
        probe_keys = int(lr["probe"]["probe_keys"]) if lr.get("probe") else 0
        d_true = float(orow["d_true"])
        d_off = float(orow["d_pred"])
        d_live = float(lr["d_pred"])
        expected_shift = (-1.0 if d_true > 0 else 1.0) * probe_keys * pkk / W
        expected_live_from_off = d_off + expected_shift
        residual = d_live - expected_live_from_off
        live_signed_keys = probe_dir * probe_keys + int(lr["pred_keys"])
        true_keys = float(lr["target_x"]) - float(lr["start_x"])
        off_pred_keys = float(orow["pred_keys"])
        rows.append({
            "task": tid, "comparable": True,
            "pkk": pkk, "probe_keys": probe_keys, "probe_dir": probe_dir,
            "d_true": round(d_true, 6), "d_offline": round(d_off, 6), "d_live": round(d_live, 6),
            "expected_shift_norm": round(expected_shift, 6),
            "expected_live_from_offline": round(expected_live_from_off, 6),
            "residual_norm": round(residual, 6),
            "residual_px": round(abs(residual) * W, 4),
            "residual_keys": round(abs(residual) * W / pkk, 3),
            "offline_pred_keys": round(off_pred_keys, 3),
            "live_pred_keys_after_probe": int(lr["pred_keys"]),
            "live_signed_total_keys": live_signed_keys,
            "true_keys": true_keys,
            "live_total_key_err": round(abs(live_signed_keys - true_keys), 3),
            "offline_key_err_vs_native": round(abs(off_pred_keys - true_keys), 3),
            "live_audit_err_px": lr["audit_final_err"],
            "offline_err_keys": orow["err_keys"],
            "offline_le1key": bool(orow["le1key"]),
            "live_le1key": bool(lr["success_le1key"]),
            "live_halfkey": bool(lr["success_halfkey"]),
        })
    comp = [r for r in rows if r.get("comparable")]
    off_set = {r["task"] for r in comp if r["offline_le1key"]}
    live_set = {r["task"] for r in comp if r["live_le1key"]}
    residuals = np.array([r["residual_px"] for r in comp])
    audit = np.array([r["live_audit_err_px"] for r in comp], dtype=float)
    live_key_err = np.array([r["live_total_key_err"] for r in comp], dtype=float)
    off_key_err = np.array([r["offline_key_err_vs_native"] for r in comp], dtype=float)
    corr = {}
    if len(comp) > 2:
        def c(a, b):
            if np.std(a) == 0 or np.std(b) == 0:
                return None
            return round(float(np.corrcoef(a, b)[0, 1]), 4)
        corr = {"audit_vs_live_total_key_err": c(audit, live_key_err),
                "audit_vs_offline_key_err": c(audit, off_key_err),
                "live_key_err_vs_offline_key_err": c(live_key_err, off_key_err)}
    summary = {
        "n_live": len(live_rows), "n_comparable": len(comp),
        "offline_le1_tasks": sorted(off_set), "live_le1_tasks": sorted(live_set),
        "overlap_le1_tasks": sorted(off_set & live_set),
        "offline_only_le1_tasks": sorted(off_set - live_set),
        "live_only_le1_tasks": sorted(live_set - off_set),
        "residual_px": {"median": round(float(np.median(residuals)), 4),
                        "mean": round(float(np.mean(residuals)), 4),
                        "max": round(float(np.max(residuals)), 4)},
        "residual_keys": {"median": round(float(np.median([r["residual_keys"] for r in comp])), 3),
                          "max": round(float(np.max([r["residual_keys"] for r in comp])), 3)},
        "audit_err_px": {"median": float(np.median(audit)), "mean": round(float(np.mean(audit)), 3),
                         "max": float(np.max(audit))},
        "live_total_key_err": {"median": round(float(np.median(live_key_err)), 3),
                               "mean": round(float(np.mean(live_key_err)), 3)},
        "offline_key_err_vs_native": {"median": round(float(np.median(off_key_err)), 3),
                                      "mean": round(float(np.mean(off_key_err)), 3)},
        "correlations": corr,
    }
    res = {"status": "ok",
           "meta": {"note": "M612 read-only live-vs-offline gap analysis (M611 live triple-TTA vs M610 offline "
                            "triple-TTA rows); no model inference; 0 train/0 collect",
                    "n_live_rows": len(live_rows)},
           "summary": summary, "rows": rows, "verdict": "612-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
