"""M608: read-only health check after M607 maintenance cycle (M454-M607).

Prereg: results/paper/M608_PREREG.md. Checks QGIS canonical via bridge (read-only), leftover app processes, git sync,
state/budget consistency, key evidence files M454-M607. 0 train, 0 collect.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m608_maintenance.json"
CANON_SCALE = 318059.1985124024
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
BAD_NAMES = ["inkscape", "scribus", "blender", "gimp", "pcbnew", "freecad", "kicad"]


def main():
    t_all = time.time()
    issues = []
    # 1. QGIS canonical (read-only canvas check)
    qg = None
    try:
        sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
        from client import call
        qg = call({"op": "canvas"}, timeout=5)
    except Exception as e:
        qg = {"error": repr(e)}
    qg_ok = bool(isinstance(qg, dict) and qg.get("ok")
                 and abs(float(qg.get("scale", 0)) - CANON_SCALE) < 0.01
                 and isinstance(qg.get("extent"), list)
                 and all(abs(float(a) - float(b)) < 1e-4 for a, b in zip(qg["extent"], CANON_EXT)))
    if not qg_ok:
        issues.append("qgis_canonical_drift")
    # 2. leftover app processes
    try:
        import psutil
        leftovers = []
        for p in psutil.process_iter(["pid", "name"]):
            nm = (p.info.get("name") or "").lower()
            if any(b in nm for b in BAD_NAMES):
                leftovers.append({"pid": p.info.get("pid"), "name": p.info.get("name")})
    except Exception as e:
        leftovers = [{"error": repr(e)}]
    if leftovers:
        issues.append("leftover_app_processes")
    # 3. git sync
    def git(*args):
        try:
            r = subprocess.run(["git", *args], cwd=str(ROOT), capture_output=True, text=True, timeout=30)
            return r.stdout.strip(), r.returncode
        except Exception as e:
            return repr(e), 1
    unpushed_s, _ = git("rev-list", "--count", "origin/master..HEAD")
    status_s, _ = git("status", "--porcelain")
    try:
        unpushed = int(unpushed_s)
    except Exception:
        unpushed = -1
    dirty_lines = len([l for l in status_s.splitlines() if l.strip()])
    if unpushed != 0:
        issues.append("git_unpushed")
    # 4. state/budget consistency
    st = json.loads((ROOT / "results/paper/AUTONOMY_STATE.json").read_text(encoding="utf-8"))
    b = st.get("budget", {})
    budget_ok = bool(b.get("date") == time.strftime("%Y-%m-%d")
                     and float(b.get("train_minutes_today", 0)) <= float(b.get("train_minutes_cap", 600))
                     and b.get("collect_cap") is None)
    if not budget_ok:
        issues.append("budget_inconsistent")
    # 5. key evidence files M454-M469
    files = []
    for i in range(454, 608):
        files.append(f"results/paper/M{i}_PREREG.md")
        files.append(f"results/computer_use/M{i}_RESULTS.md")
    files += [
        "results/computer_use/m539_health_check.json",
        "results/computer_use/m526_health_check.json",
        "results/computer_use/m525_health_check.json",
        "results/computer_use/m524_health_check.json",
        "results/computer_use/m523_health_check.json",
        "results/computer_use/m522_health_check.json",
        "results/computer_use/m520_health_check.json",
        "results/computer_use/m519_health_check.json",
        "results/computer_use/m516_health_check.json",
        "results/computer_use/m514_health_check.json",
        "results/computer_use/m517_cross_category_zero_shot.json",
        "results/computer_use/m542_phase0_generic_feedback_audit.json",
        "results/computer_use/m545_phase1_scribus_collection.json",
        "results/computer_use/m545_calibration.json",
        "results/computer_use/m547_phase1_inkscape_collection.json",
        "results/computer_use/m548_joint_calibration.json",
        "results/computer_use/m549_phase1_blender_collection.json",
        "results/computer_use/m550_detector_calibration.json",
        "results/computer_use/m551_phase1_gimp_collection.json",
        "results/computer_use/m552_train_prep_dry.json",
        "results/computer_use/m553_phase1_train.json",
        "results/computer_use/m555_phase1_train_400ep.json",
        "results/computer_use/m557_qwen3vl_gimp_holdout_baseline.json",
        "results/computer_use/m544_phase1_plan_dry.json",
        "results/computer_use/m515_claim_number_audit.json",
        "results/computer_use/m512_health_check.json",
        "results/computer_use/m509_health_check.json",
        "results/computer_use/m504_health_check.json",
        "results/computer_use/m507_scribus_right_live_eval.json",
        "results/computer_use/m505_scribus_right_collection.json",
        "results/computer_use/m506_scribus_right_train.json",
        "results/computer_use/m496_health_check.json",
        "results/computer_use/m494_health_check.json",
        "results/computer_use/m498_scribus_best_live_expansion.json",
        "results/computer_use/m498_inkscape_best_live_expansion.json",
        "results/computer_use/m498_blender_best_live_expansion.json",
        "results/computer_use/m498_gimp_best_live_expansion.json",
        "results/computer_use/m500_vlm_explicit_calibration.json",
        "results/computer_use/m502_scribus_right_boundary_diagnosis.json",
        "results/computer_use/m485_health_check.json",
        "results/computer_use/m487_vlm_baseline_feasibility.json",
        "results/computer_use/m488_vlm_same_task_baseline.json",
        "results/computer_use/m490_vlm_calibrated_baseline.json",
        "results/computer_use/m492_end_to_end_cost.json",
        "results/paper/M486_CLAIM_GAP_ANALYSIS.md",
        "results/computer_use/m476_health_check.json",
        "results/computer_use/m477_blender_rot_asym_probe.json",
        "results/computer_use/m478_blender_rot_asym_collection.json",
        "results/computer_use/m479_blender_rot_asym_policy_v1.json",
        "results/computer_use/m480_blender_rot_asym_live_eval.json",
        "results/computer_use/m482_blender_rot_asym_5deg_collection.json",
        "results/computer_use/m483_blender_rot_asym_5deg_policy_v1.json",
        "results/computer_use/m470_health_check.json",
        "results/computer_use/m471_blender_transform_probe.json",
        "results/computer_use/m472_blender_rot_collection.json",
        "results/computer_use/m473_blender_rot_policy_v1.json",
        "results/computer_use/m474_blender_rot_live_eval.json",
        "results/computer_use/m454_gimp_best_live_eval.json",
        "results/computer_use/m455_scribus_best_live_eval.json",
        "results/computer_use/m456_blender_best_live_eval.json",
        "results/computer_use/m457_blender_best_live_retry.json",
        "results/computer_use/m458_inkscape_best_live_eval.json",
        "results/computer_use/m459_independent_fold_validation.json",
        "results/computer_use/m460_final_inference_cost.json",
        "results/computer_use/m463_blender_z_task_probe.json",
        "results/computer_use/m464_blender_z_collection.json",
        "results/computer_use/m465_blender_z_policy_v1.json",
        "results/computer_use/m466_blender_z_live_eval.json",
        "results/computer_use/m467_blender_xz_joint_policy.json",
        "results/computer_use/m468_blender_xz_joint_live_eval.json",
        "results/computer_use/m561_generic_visual_servoing_feasibility.json",
        "results/computer_use/m562_gimp_generic_visual_servoing_live.json",
        "results/computer_use/m564_strict_metric_redesign.json",
        "results/computer_use/m565_gimp_robust_visual_servoing_live.json",
        "results/computer_use/m568_phase2_pixel_shift_policy.json",
        "results/computer_use/m571_option_a_retrain_seed61.json",
        "results/computer_use/m574_option_a_retrain_seed62.json",
        "results/computer_use/m576_gimp_hybrid_policy_feedback_live.json",
        "results/computer_use/m578_phase1_spatial_coord_policy.json",
        "results/computer_use/m579_spatial_collapse_diagnosis.json",
        "results/computer_use/m580_phase1_spatial_v2_policy.json",
        "results/computer_use/m582_next_route_feasibility_scan.json",
        "results/computer_use/m583_inkscape_color_diverse_prep.json",
        "results/computer_use/m583_inkscape_colordiverse_collection.json",
        "results/computer_use/m585_color_diverse_retrain_pixel_policy.json",
        "results/computer_use/m587_scribus_color_diverse_prep.json",
        "results/computer_use/m587_scribus_colordiverse_collection.json",
        "results/computer_use/m589_blender_color_diverse_prep.json",
        "results/computer_use/m589_blender_colordiverse_collection.json",
        "results/computer_use/m570_seed61_collection_stats.json",
        "results/computer_use/m573_seed62_collection_stats.json",
        "results/computer_use/m607_maintenance.json",
        "results/computer_use/m606_maintenance.json",
        "results/computer_use/m605_maintenance.json",
        "results/computer_use/m604_maintenance.json",
        "results/computer_use/m603_maintenance.json",
        "results/computer_use/m602_maintenance.json",
        "results/computer_use/m601_maintenance.json",
        "results/computer_use/m600_maintenance.json",
        "results/computer_use/m599_maintenance.json",
        "results/computer_use/m598_maintenance.json",
        "results/computer_use/m597_maintenance.json",
        "results/computer_use/m596_maintenance.json",
        "results/computer_use/m595_maintenance.json",
        "results/computer_use/m594_health_check.json",
        "results/computer_use/m591_health_check.json",
        "results/computer_use/m592_blender_color_pilot_diag.json",
        "results/paper/M5_REAL_GUI_REPORT.md",
        "results/paper/GOAL_MILESTONES.md",
    ]
    missing = [f for f in files if not (ROOT / f).exists()]
    if missing:
        issues.append("missing_evidence_files")
    verdict = "608-maintenance-ok" if not issues else ("partial" if issues == ["git_unpushed"] else "issue")
    res = {"status": "ok",
           "meta": {"note": "M608 read-only health check after M607 maintenance cycle M454-M607: QGIS canonical, leftover "
                            "app processes, git sync, state/budget consistency, key evidence files M454-M607; "
                            "0 train/0 collect",
                    "seconds": round(time.time() - t_all, 1)},
           "qgis": {"ok": qg_ok, "scale": qg.get("scale") if isinstance(qg, dict) else None,
                    "extent": qg.get("extent") if isinstance(qg, dict) else None, "raw_error": qg.get("error") if isinstance(qg, dict) else None},
           "leftover_processes": leftovers,
           "git": {"unpushed": unpushed, "dirty_lines": dirty_lines},
           "state": {"version": st.get("version"), "budget": b, "budget_ok": budget_ok,
                     "next_action": st.get("next_action", {}).get("id")},
           "evidence_files": {"n_expected": len(files), "n_present": len(files) - len(missing), "missing": missing},
           "issues": issues, "verdict": verdict}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[health]", json.dumps({"verdict": verdict, "qgis_ok": qg_ok, "leftovers": leftovers, "unpushed": unpushed,
                                  "dirty_lines": dirty_lines, "budget_ok": budget_ok,
                                  "files": f"{len(files)-len(missing)}/{len(files)}", "issues": issues,
                                  "verdict": verdict}, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
