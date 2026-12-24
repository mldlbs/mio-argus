"""M564: read-only design/retrospective analysis for scale-invariant generic success criterion + robust probe.
Prereg: results/paper/M564_PREREG.md. 0 train, 0 collect, 0 inference, no app launches.
"""
import json
from pathlib import Path
import numpy as np

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m564_strict_metric_redesign.json"
M562 = ROOT / "results/computer_use/m562_gimp_generic_visual_servoing_live.json"


def main():
    d = json.loads(M562.read_text(encoding="utf-8"))
    tasks = d.get("tasks", [])
    errs = [t.get("audit_final_err") for t in tasks if t.get("audit_final_err") is not None]
    n = len(tasks)
    crit = {
        "definition": "success if |c_cur - c_tgt| <= 1.0 * px_per_key_norm where px_per_key_norm = "
                      "measured_px_per_key / 392; equivalent to <=1 key, invariant to app px/key scaling",
        "stricter_optional": "<=0.5 * px_per_key_norm (<=0.5 key)",
        "no_fixed_image_tol": True,
        "no_app_oracle_in_loop": True,
    }
    probe = {
        "name": "robust multi-key probe (generic screenshot diff)",
        "protocol": [
            "direction = sign(c_tgt - c_cur); press k=5 arrow keys in that direction; capture screenshot; "
            "measure displacement d5 = |c_after - c_before| * 392 via frozen generic detector",
            "if d5 < 0.6 image px (low signal/noise), press another k=5 same direction; measure cumulative d10; "
            "px_per_key = d10/10; else px_per_key = d5/5",
            "optional consistency check: if both 5-key and 10-key displacements available, require |d10 - 2*d5| "
            "<= max(0.3*2*d5, 0.4 image px) else mark probe_unstable and retry once",
            "remaining = round((c_tgt - c_cur)*392 / px_per_key); press up to ±15 keys per round; Ctrl+S wait; "
            "recapture; repeat max 8 rounds; success by scale-invariant criterion; no headless oracle in loop",
        ],
        "budget_live": "20 GIMP holdout tasks ~8-12min live; 0 train/0 collect; kill criteria: success <10/20 or "
                       "probe_unstable >30% -> record boundary; GIMP evaluation-only (no tuning)",
    }
    # retrospective under scale-invariant key tolerance (GIMP 1 key = 1 px native)
    le_1 = sum(1 for e in errs if e <= 1.0)
    le_05 = sum(1 for e in errs if e <= 0.5)
    exact0 = sum(1 for e in errs if e == 0)
    summary = {
        "n_tasks": n,
        "audit_error_px": {"min": min(errs) if errs else None, "max": max(errs) if errs else None,
                           "median": float(np.median(errs)) if errs else None,
                           "mean": round(float(np.mean(errs)), 3) if errs else None},
        "retrospective_strict_le_1_key": {"success_n": le_1, "rate": round(le_1 / n, 4)},
        "retrospective_stricter_le_0_5_key": {"success_n": le_05, "rate": round(le_05 / n, 4)},
        "exact_zero_error_n": exact0,
        "original_m562_generic_tol_0.004": d.get("summary", {}).get("success_rate"),
        "note": "GIMP audit label (px=key) used ONLY for retrospective evaluation, not for tuning; no GIMP frames "
                "loaded/tuned; live robust-probe + scale-invariant criterion requires separate M565 prereg/run",
    }
    res = {"status": "ok", "meta": {"note": "M564 read-only scale-invariant success criterion + robust probe design "
                                            "+ retrospective M562 audit reanalysis; 0 train/0 collect/0 inference"},
           "criterion": crit, "robust_probe_protocol": probe,
           "m562_retrospective": summary, "verdict": "564-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"verdict": res["verdict"], "retrospective": summary}, ensure_ascii=False, indent=1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
