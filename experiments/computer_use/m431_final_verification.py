"""M431: final read-only M5-V evidence verification/summary (0 train/0 collect, no GUI/network).

Prereg: results/paper/M431_PREREG.md
Checks key result/JSON/script/data manifest/checkpoint files exist, runs check_status_numbers.py, extracts
M5_V_main status/categories/total/cost and M416/M426/M428/M429 summaries, writes m431_final_verification.json.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m431_final_verification.json"

KEY_FILES = [
    "results/paper/M5_REAL_GUI_REPORT.md",
    "results/paper/GOAL_MILESTONES.md",
    "results/paper/AUTONOMY_STATE.json",
    "experiments/paper/check_status_numbers.py",
    # data manifests
    "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json",
    "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json",
    "artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json",
    "artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json",
    # checkpoints
    "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/policy_single_head_v7_m396.pt",
    "artifacts/computer_use/m5v/sprint3_scribus_v1/policy_scribus_v1_m405.pt",
    "artifacts/computer_use/m5v/sprint3_blender_v1/policy_blender_v1_m412.pt",
    "artifacts/computer_use/m5v/sprint3_gimp_v1/policy_gimp_v1_m421.pt",
    # result JSONs
    "results/computer_use/m396_single_head_v7_fullscreen_v5.json",
    "results/computer_use/m397_live_v7_explicit_fullscreen_eval.json",
    "results/computer_use/m398_live_v7_explicit_fullscreen_replication.json",
    "results/computer_use/m399_live_v7_near_target_eval.json",
    "results/computer_use/m404_scribus_v1_collection.json",
    "results/computer_use/m405_scribus_policy_v1.json",
    "results/computer_use/m406_scribus_policy_v1_live_eval.json",
    "results/computer_use/m407_scribus_policy_v1_near_target_live_eval.json",
    "results/computer_use/m408_scribus_policy_v1_mixed_offset_live_replication.json",
    "results/computer_use/m411_blender_v1_collection.json",
    "results/computer_use/m412_blender_policy_v1.json",
    "results/computer_use/m413_blender_policy_v1_live_eval.json",
    "results/computer_use/m414_blender_policy_v1_live_replication.json",
    "results/computer_use/m415_blender_policy_v1_near_target_live.json",
    "results/computer_use/m416_inference_cost.json",
    "results/computer_use/m420_gimp_v1_collection.json",
    "results/computer_use/m421_gimp_policy_v1.json",
    "results/computer_use/m422_gimp_policy_v1_live_eval.json",
    "results/computer_use/m423_gimp_policy_v1_live_replication.json",
    "results/computer_use/m424_gimp_policy_v1_near_target_live.json",
    "results/computer_use/m426_cross_category_generalization.json",
    "results/computer_use/m428_kicad_fifth_category_probe.json",
    "results/computer_use/m429_kicad_calibration_selection_dose.json",
    # key scripts
    "experiments/computer_use/m396_train_single_head_v7_fullscreen_v5.py",
    "experiments/computer_use/m397_live_v7_explicit_fullscreen_eval.py",
    "experiments/computer_use/m404_scribus_v1_collection.py",
    "experiments/computer_use/m405_train_scribus_policy_v1.py",
    "experiments/computer_use/m406_scribus_policy_v1_live_eval.py",
    "experiments/computer_use/m411_blender_v1_collection.py",
    "experiments/computer_use/m412_train_blender_policy_v1.py",
    "experiments/computer_use/m413_blender_policy_v1_live_eval.py",
    "experiments/computer_use/m416_inference_cost.py",
    "experiments/computer_use/m420_gimp_v1_collection.py",
    "experiments/computer_use/m421_train_gimp_policy_v1.py",
    "experiments/computer_use/m422_gimp_policy_v1_live_eval.py",
    "experiments/computer_use/m426_cross_category_generalization_probe.py",
    "experiments/computer_use/m428_kicad_fifth_category_probe.py",
    "experiments/computer_use/m429_kicad_task_calibration.py",
]


def main():
    t0 = time.time()
    missing = []
    present = 0
    for rel in KEY_FILES:
        if (ROOT / rel).exists():
            present += 1
        else:
            missing.append(rel)
    r = subprocess.run([sys.executable, str(ROOT / "experiments/paper/check_status_numbers.py")],
                       capture_output=True, text=True, cwd=str(ROOT))
    check_out = ((r.stdout or "") + "\n" + (r.stderr or "")).strip()
    check_ok = (r.returncode == 0)
    state = json.loads((ROOT / "results/paper/AUTONOMY_STATE.json").read_text(encoding="utf-8"))
    m5v = state["goal_metrics"]["m5_real_gui"]["M5_V_main"]
    m416 = json.loads((ROOT / "results/computer_use/m416_inference_cost.json").read_text(encoding="utf-8"))
    m426 = json.loads((ROOT / "results/computer_use/m426_cross_category_generalization.json").read_text(encoding="utf-8"))
    m428 = json.loads((ROOT / "results/computer_use/m428_kicad_fifth_category_probe.json").read_text(encoding="utf-8"))
    m429 = json.loads((ROOT / "results/computer_use/m429_kicad_calibration_selection_dose.json").read_text(encoding="utf-8"))
    live_summary = {}
    for name, path in [
        ("inkscape", ["m397_live_v7_explicit_fullscreen_eval.json", "m398_live_v7_explicit_fullscreen_replication.json", "m399_live_v7_near_target_eval.json"]),
        ("scribus", ["m406_scribus_policy_v1_live_eval.json", "m407_scribus_policy_v1_near_target_live_eval.json", "m408_scribus_policy_v1_mixed_offset_live_replication.json"]),
        ("blender", ["m413_blender_policy_v1_live_eval.json", "m414_blender_policy_v1_live_replication.json", "m415_blender_policy_v1_near_target_live.json"]),
        ("gimp", ["m422_gimp_policy_v1_live_eval.json", "m423_gimp_policy_v1_live_replication.json", "m424_gimp_policy_v1_near_target_live.json"]),
    ]:
        succ = steps = 0
        verdicts = []
        for fn in path:
            d = json.loads((ROOT / "results/computer_use" / fn).read_text(encoding="utf-8"))
            s = d["summary"]
            succ += int(s["success"])
            steps += int(s["total_steps"])
            verdicts.append(s["verdict"])
        live_summary[name] = {"success": succ, "tasks": 30, "steps": steps, "verdicts": verdicts}
    total_live = sum(v["success"] for v in live_summary.values())
    total_steps = sum(v["steps"] for v in live_summary.values())
    verdict = "verification-ok" if (not missing and check_ok) else "fail"
    res = {
        "status": "ok",
        "meta": {"note": "M431 final read-only M5-V evidence verification/summary; 0 train/0 collect; no GUI/network",
                 "seconds": round(time.time() - t0, 1)},
        "files": {"checked": len(KEY_FILES), "present": present, "missing": missing},
        "check_status_numbers": {"returncode": r.returncode, "ok": check_ok, "output": check_out[-500:]},
        "state_version": state["version"],
        "M5_V_main_status": m5v.get("status"),
        "M5_V_main_total": m5v.get("categories", {}).get("total"),
        "live_summary": live_summary,
        "live_total": {"success": total_live, "tasks": 120, "steps": total_steps},
        "m416_cost": {
            "gpu_batch1_median_ms": {k: v["batch1"]["cuda"]["median_ms"] for k, v in m416["policies"].items() if "cuda" in v["batch1"]},
            "cpu_batch1_median_ms": {k: v["batch1"]["cpu"]["median_ms"] for k, v in m416["policies"].items()},
            "condition": m416["meta"]["note"],
        },
        "m426_cross_category": m426["summary"],
        "m428_kicad_verdict": m428["verdict"],
        "m429_kicad_verdict": m429["verdict"],
        "m429_dose_detail": m429["dose_detail"],
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[files]", present, "/", len(KEY_FILES), "missing=", missing, flush=True)
    print("[check_status_numbers]", r.returncode, check_out[-200:], flush=True)
    print("[M5_V_main]", m5v.get("status"), m5v.get("categories", {}).get("total"), flush=True)
    print("[live_summary]", json.dumps(live_summary, ensure_ascii=False), flush=True)
    print("[live_total]", total_live, "/120 steps", total_steps, flush=True)
    print("[m416]", json.dumps(res["m416_cost"], ensure_ascii=False)[:300], flush=True)
    print("[m426]", json.dumps(m426["summary"], ensure_ascii=False), flush=True)
    print("[kicad]", m428["verdict"], m429["verdict"], flush=True)
    print("[verdict]", verdict, flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
