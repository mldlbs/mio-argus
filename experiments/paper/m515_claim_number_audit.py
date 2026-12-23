"""M515: read-only claim-number audit against existing result JSONs and checkpoint metadata.
Prereg: results/paper/M515_PREREG.md. 0 train, 0 collect, no inference, no app launches.
"""
import json
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
CU = ROOT / "results/computer_use"
OUT = CU / "m515_claim_number_audit.json"


def load(name):
    return json.loads((CU / name).read_text(encoding="utf-8"))


def add(checks, name, expected, actual, tol=None):
    if tol is not None and isinstance(actual, (int, float)):
        ok = abs(float(actual) - float(expected)) <= tol
    else:
        ok = actual == expected
    checks.append({"check": name, "expected": expected, "actual": actual, "pass": bool(ok)})


def main():
    checks = []

    # live best 10/10 (M454-458)
    for name in ("m454_gimp_best_live_eval.json", "m455_scribus_best_live_eval.json",
                 "m457_blender_best_live_retry.json", "m458_inkscape_best_live_eval.json"):
        d = load(name)
        add(checks, f"{name} n", 10, d["summary"]["n"])
        add(checks, f"{name} success", 10, d["summary"]["success"])

    # M498 four cats total 78/80
    tot_n = tot_s = 0
    for cat in ("gimp", "inkscape", "blender", "scribus"):
        d = load(f"m498_{cat}_best_live_expansion.json")
        tot_n += d["summary"]["n"]
        tot_s += d["summary"]["success"]
    add(checks, "m498 total n", 80, tot_n)
    add(checks, "m498 total success", 78, tot_s)
    d = load("m498_scribus_best_live_expansion.json")
    add(checks, "m498 scribus success", 18, d["summary"]["success"])

    # M507 live re-eval 20/20, 30 steps
    d = load("m507_scribus_right_live_eval.json")
    add(checks, "m507 success", 20, d["summary"]["success"])
    add(checks, "m507 n", 20, d["summary"]["n"])
    add(checks, "m507 total_steps", 30, d["summary"]["total_steps"])
    add(checks, "m507 verdict", "strong", d["summary"]["verdict"])

    # VLM baselines
    d = load("m488_vlm_same_task_baseline.json")
    add(checks, "m488 exact", 0.0625, d["summary"]["overall"]["dose_exact"], 1e-9)
    add(checks, "m488 hit1", 0.125, d["summary"]["overall"]["dose_hit1"], 1e-9)
    add(checks, "m488 mae", 13.0, d["summary"]["overall"]["mae_keys"], 1e-6)
    d = load("m490_vlm_calibrated_baseline.json")
    add(checks, "m490 exact", 0.0625, d["summary"]["overall"]["dose_exact"], 1e-9)
    add(checks, "m490 mae", 14.5625, d["summary"]["overall"]["mae_keys"], 1e-6)
    d = load("m500_vlm_explicit_calibration.json")
    add(checks, "m500 exact", 0.0625, d["summary"]["overall"]["dose_exact"], 1e-9)
    add(checks, "m500 hit1", 0.1875, d["summary"]["overall"]["dose_hit1"], 1e-9)
    add(checks, "m500 mae", 12.375, d["summary"]["overall"]["mae_keys"], 1e-6)

    # M460 forward GPU medians 0.3794-0.4853
    m460 = load("m460_final_inference_cost.json")
    med = {k: v.get("batch1", {}).get("cuda", {}).get("median_ms")
           for k, v in m460.get("policies", {}).items()}
    vals = [v for v in med.values() if v is not None]
    add(checks, "m460 gpu median min ~0.3794", 0.3794, round(min(vals), 4), 0.0001)
    add(checks, "m460 gpu median max ~0.4853", 0.4853, round(max(vals), 4), 0.0001)
    params460 = {k: v.get("params") for k, v in m460.get("policies", {}).items()}
    add(checks, "m460 params all 127009", True, all(p == 127009 for p in params460.values()))

    # M492 end-to-end per-task 12.92-41.85
    m492 = load("m492_end_to_end_cost.json")
    per = m492["summary"]["best_ckpt_per_task_s"]
    add(checks, "m492 per-task min ~12.92", 12.92, round(min(per.values()), 2), 0.01)
    add(checks, "m492 per-task max ~41.85", 41.85, round(max(per.values()), 2), 0.01)

    # M506 Scratch fix training comparison
    m506 = load("m506_scribus_right_train.json")
    add(checks, "m506 right gt203 new exact", 1.0, m506["summary"]["right_gt203_new_model"]["dose_exact"], 1e-9)
    add(checks, "m506 right gt203 old exact ~0.2667", 0.2667, m506["summary"]["right_gt203_old_model"]["dose_exact"], 0.0001)
    add(checks, "m506 old x_mae ~6.601", 6.601, m506["summary"]["right_gt203_old_model"]["x_mae"], 0.01)
    add(checks, "m506 new x_mae ~0.022", 0.022, m506["summary"]["right_gt203_new_model"]["x_mae"], 0.01)
    add(checks, "m506 orig holdout exact", 1.0, m506["summary"]["orig_holdout_expanded_pairs"]["dose_exact"], 1e-9)

    # M505 right collection 15/15, 22 steps, 15 steps >203
    m505 = load("m505_scribus_right_collection.json")
    add(checks, "m505 n_valid", 15, m505["summary"]["n_valid"])
    add(checks, "m505 n_steps", 22, m505["summary"]["n_steps"])
    xs = [st["x_before"] for t in m505["tasks"] for st in t["steps"]]
    add(checks, "m505 steps >203", 15, sum(1 for x in xs if x > 203))

    # checkpoint param count 127009
    try:
        import torch
        for ck in ("artifacts/computer_use/m5v/sprint_m437_ablation/inkscape_v7_dense_wd01_bestlr_bs32_m451.pt",
                   "artifacts/computer_use/m5v/sprint_m437_ablation/scribus_v1_dense_wd01_bestlr_bs64_m451.pt",
                   "artifacts/computer_use/m5v/sprint_m437_ablation/blender_v1_dense_wd01_m447.pt",
                   "artifacts/computer_use/m5v/sprint_m437_ablation/gimp_v1_dense_wd01_bestlr_s2_m450.pt",
                   "artifacts/computer_use/m5v/sprint4_scribus_right_v1/policy_scribus_right_v1_m506.pt"):
            d = torch.load(ROOT / ck, map_location="cpu", weights_only=False)
            n = sum(int(v.numel()) for v in d["state_dict"].values())
            add(checks, f"params {Path(ck).name}", 127009, n)
            add(checks, f"params meta {Path(ck).name}", 127009, d.get("params"))
    except Exception as e:
        checks.append({"check": "torch checkpoint param count", "pass": False, "error": repr(e)})

    # report contains key numbers
    rep = (ROOT / "results/paper/M5_REAL_GUI_REPORT.md").read_text(encoding="utf-8")
    for s in ("127,009", "120/120", "0.0625", "12.375", "12.92", "41.85", "6.601", "0.267"):
        add(checks, f"report contains {s}", True, s in rep)

    failed = [c for c in checks if not c["pass"]]
    res = {"status": "ok", "meta": {"note": "M515 read-only claim-number audit of report claims vs result JSONs "
                                              "and checkpoint metadata; 0 train/0 collect/0 inference"},
           "n_checks": len(checks), "n_pass": len(checks) - len(failed),
           "failed": failed, "checks": checks,
           "verdict": "515-audit-ok" if not failed else "515-audit-mismatch"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[audit]", json.dumps({"n_checks": len(checks), "n_pass": len(checks) - len(failed),
                                 "failed": failed, "verdict": res["verdict"]}, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
