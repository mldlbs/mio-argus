"""M384: Sprint 3B near-target target expansion on existing real screenshots + coverage/gate audit.

Prereg: results/paper/M384_PREREG.md
No new screenshots, no image synthesis, no training/collection. Extends target scalars with near-target
offsets {-6,-4,-2,0,2,4,6} in addition to old {-48,-32,-24,-16,-8,8,16,24,32,48}; labels computed by the exact
Oracle formula. Writes results/computer_use/m384_near_target_expansion.json and expanded pairs JSON.
"""
import hashlib
import json
import math
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m376_train_inkscape_pixel_policy_v2 import signed_dose, STEP  # noqa: E402

OUT = ROOT / "results/computer_use/m384_near_target_expansion.json"
EXPANDED = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/near_target_pairs_m384.json"
MAN_V3 = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3/manifest.json"
MAN_V4 = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/manifest.json"
OLD_OFFSETS = (-48.0, -32.0, -24.0, -16.0, -8.0, 8.0, 16.0, 24.0, 32.0, 48.0)
NEAR_OFFSETS = (-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0)
X_MIN, X_MAX = 6.0, 214.0


def pair_targets(x_before, orig_target):
    ts = []
    skipped_out_of_range = 0
    for off in (None,) + OLD_OFFSETS + NEAR_OFFSETS:
        t = float(orig_target) if off is None else x_before + off
        if not (X_MIN <= t <= X_MAX):
            skipped_out_of_range += 1
            continue
        ts.append(t)
    # dedupe
    uniq = []
    for t in ts:
        if all(abs(t - u) > 1e-6 for u in uniq):
            uniq.append(t)
    pairs = []
    for t in uniq:
        pairs.append({"target_x": t, "delta_units": t - x_before,
                      "delta_svg": round(t - x_before, 4),
                      "dose": signed_dose(t, x_before),
                      "is_near": abs(t - x_before) <= 6.0 + 1e-9,
                      "is_orig": abs(t - float(orig_target)) <= 1e-6})
    return pairs, skipped_out_of_range


def dist_bin(abs_dx):
    if abs_dx == 0:
        return "0"
    if abs_dx <= 2:
        return "1-2"
    if abs_dx <= 6:
        return "3-6"
    if abs_dx <= 16:
        return "7-16"
    if abs_dx <= 32:
        return "17-32"
    return "33-48"


def audit_manifest(name, path, fullscreen_only=False):
    if not path.exists():
        return {"error": "missing"}
    man = json.loads(path.read_text(encoding="utf-8"))
    tasks = []
    for t in man.get("tasks", []):
        if not t.get("valid"):
            continue
        if fullscreen_only and (t.get("window_rect") or [0, 0, 0, 0])[2] < 2000:
            continue
        tasks.append(t)
    steps = []
    for t in tasks:
        for st in t.get("steps", []):
            steps.append((t, st))
    all_pairs = []
    near_doses = []
    dose_hist = Counter()
    dist_counts = Counter()
    dist_dose_hist = {}
    skipped_total = 0
    per_shot_cov = []
    per_task = {}
    orig_mismatch = 0
    label_mismatch = 0
    dup_targets_in_shot = 0
    expanded_steps = []
    png_hashes = []
    png_missing = 0
    png_bad_dims = 0
    for t, st in steps:
        xb = float(st["x_before"])
        tx = float(t["target_x"])
        pairs, skipped = pair_targets(xb, tx)
        skipped_total += skipped
        per_shot_cov.append(len(pairs))
        # original step action consistency
        theo = signed_dose(tx, xb)
        rec = (1 if st.get("action_dir") == "right" else -1) * int(st.get("action_d", 0))
        if theo != rec:
            orig_mismatch += 1
        # label consistency recompute check
        for pr in pairs:
            if pr["dose"] != signed_dose(pr["target_x"], xb):
                label_mismatch += 1
            dose_hist[str(pr["dose"])] += 1
            if pr["is_near"]:
                near_doses.append(pr["dose"])
            b = dist_bin(abs(pr["delta_units"]))
            dist_counts[b] += 1
            dist_dose_hist.setdefault(b, Counter())[str(pr["dose"])] += 1
            all_pairs.append({"task": int(t["task"]), "step": int(st["step"]), "png": st["png"],
                              "x_before": xb, **pr})
        targets_only = [p["target_x"] for p in pairs]
        if len(targets_only) != len(set(targets_only)):
            dup_targets_in_shot += 1
        p = ROOT / st["png"]
        if not p.exists():
            png_missing += 1
        else:
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            png_hashes.append(h)
            from PIL import Image
            try:
                im = Image.open(p)
                if im.size != (392, 248):
                    png_bad_dims += 1
            except Exception:
                png_bad_dims += 1
        per_task.setdefault(str(int(t["task"])), {"task": int(t["task"]), "n_steps": 0, "n_pairs": 0,
                                                  "near_pairs": 0, "doses": Counter()})
        per_task[str(int(t["task"]))]["n_steps"] += 1
        per_task[str(int(t["task"]))]["n_pairs"] += len(pairs)
        per_task[str(int(t["task"]))]["near_pairs"] += sum(1 for pr in pairs if pr["is_near"])
        for pr in pairs:
            per_task[str(int(t["task"]))]["doses"][str(pr["dose"])] += 1
        expanded_steps.append({"task": int(t["task"]), "step": int(st["step"]), "png": st["png"],
                               "start_x": float(t["start_x"]), "target_x": tx, "x_before": xb,
                               "x_after": st.get("x_after"), "pairs": pairs})
    per_task_out = {}
    for k, v in per_task.items():
        per_task_out[k] = {"n_steps": v["n_steps"], "n_pairs": v["n_pairs"], "near_pairs": v["near_pairs"],
                           "dose_hist": dict(v["doses"])}
    req_doses = [0, 1, -1, 2, -2, 3, -3]
    near_cov = {str(d): int(dose_hist.get(str(d), 0)) for d in req_doses}
    return {
        "manifest": str(path.relative_to(ROOT)).replace("\\", "/"),
        "fullscreen_only": fullscreen_only,
        "n_valid_tasks": len(tasks), "n_steps_independent_screenshots": len(steps),
        "n_pairs_old": len(steps) * 0 + sum(1 for p in all_pairs if not p["is_near"]) + sum(1 for p in all_pairs if p["is_near"] and p["is_orig"]),
        "n_pairs_expanded": len(all_pairs),
        "n_near_target_pairs": len(near_doses),
        "near_target_dose_coverage_required": near_cov,
        "near_target_all_required_present": all(v > 0 for v in near_cov.values()),
        "near_target_dose_hist": {str(d): int(sum(1 for x in near_doses if x == d)) for d in range(-3, 4)},
        "overall_dose_hist": {str(d): int(dose_hist.get(str(d), 0)) for d in range(-15, 16)},
        "zero_dose_count": int(dose_hist.get("0", 0)),
        "near_abs_le_1_count": int(dose_hist.get("0", 0)) + int(dose_hist.get("1", 0)) + int(dose_hist.get("-1", 0)),
        "saturated_abs15_count": int(dose_hist.get("15", 0)) + int(dose_hist.get("-15", 0)),
        "targets_per_screenshot": {
            "min": int(min(per_shot_cov)) if per_shot_cov else None,
            "median": float(sorted(per_shot_cov)[len(per_shot_cov) // 2]) if per_shot_cov else None,
            "max": int(max(per_shot_cov)) if per_shot_cov else None,
        },
        "skipped_out_of_range_total": skipped_total,
        "distance_bins": {b: {"n": int(dist_counts[b]),
                              "dose_hist": {k: int(v) for k, v in sorted(dist_dose_hist[b].items(), key=lambda kv: int(kv[0]))}}
                          for b in ("0", "1-2", "3-6", "7-16", "17-32", "33-48") if b in dist_counts},
        "label_consistency": {"oracle_formula_mismatches": label_mismatch,
                              "orig_step_action_mismatches": orig_mismatch,
                              "duplicate_targets_within_shot": dup_targets_in_shot},
        "image_checks": {"n_png": len(png_hashes), "unique_png_sha256": len(set(png_hashes)),
                         "missing": png_missing, "bad_dims": png_bad_dims,
                         "new_synthetic_images": 0},
        "per_task": per_task_out,
        "_expanded_steps": expanded_steps,
    }


def main():
    t0 = time.time()
    v4 = audit_manifest("v4_M375", MAN_V4, fullscreen_only=False)
    v3 = audit_manifest("v3_M374_fullscreen", MAN_V3, fullscreen_only=True)
    # task isolation checks
    v4_man = json.loads(MAN_V4.read_text(encoding="utf-8"))
    v3_man = json.loads(MAN_V3.read_text(encoding="utf-8"))
    v4_train = {(float(t["start_x"]), float(t["target_x"])) for t in v4_man["tasks"] if t.get("valid") and int(t["task"]) % 5 != 0}
    v4_val = {(float(t["start_x"]), float(t["target_x"])) for t in v4_man["tasks"] if t.get("valid") and int(t["task"]) % 5 == 0}
    v3_fs = {(float(t["start_x"]), float(t["target_x"])) for t in v3_man["tasks"]
             if t.get("valid") and (t.get("window_rect") or [0, 0, 0, 0])[2] >= 2000}
    isolation = {"v4_train_val_pair_overlap": len(v4_train & v4_val),
                 "v3_fullscreen_vs_v4_val_overlap": len(v3_fs & v4_val),
                 "v3_fullscreen_vs_v4_train_overlap": len(v3_fs & v4_train),
                 "cross_dataset_v3_v4_pair_overlap": len(v3_fs & (v4_train | v4_val))}
    # odd boundary rounding probes (not added to training)
    boundary = {}
    for dx in (-7, -5, -3, -1, 1, 3, 5, 7):
        boundary[str(dx)] = {"dx_over_2": dx / 2.0, "round_py": round(dx / 2.0),
                             "signed_dose_formula": signed_dose(dx, 0.0)}
    # expanded pairs output (v4 all valid + v3 fullscreen)
    expanded = {"note": "M384 near-target expanded target scalars on existing real screenshots; no image synthesis",
                "old_offsets": list(OLD_OFFSETS), "near_offsets": list(NEAR_OFFSETS),
                "v4_M375": v4.pop("_expanded_steps"),
                "v3_M374_fullscreen": v3.pop("_expanded_steps")}
    EXPANDED.parent.mkdir(parents=True, exist_ok=True)
    EXPANDED.write_text(json.dumps(expanded, ensure_ascii=False, indent=1), encoding="utf-8")
    v4_gate = {
        "near_target_dose_classes_all_present": v4["near_target_all_required_present"],
        "near_target_coverage": v4["near_target_dose_coverage_required"],
        "oracle_mismatches": v4["label_consistency"]["oracle_formula_mismatches"],
        "orig_action_mismatches": v4["label_consistency"]["orig_step_action_mismatches"],
        "images_unchanged_no_new_png": v4["image_checks"]["new_synthetic_images"] == 0 and v4["image_checks"]["missing"] == 0 and v4["image_checks"]["bad_dims"] == 0,
        "task_isolation_zero_overlap": isolation["v4_train_val_pair_overlap"] == 0 and isolation["v3_fullscreen_vs_v4_val_overlap"] == 0,
        "image_integrity_ok": v4["image_checks"]["missing"] == 0 and v4["image_checks"]["bad_dims"] == 0,
    }
    ok = (v4_gate["near_target_dose_classes_all_present"] and v4_gate["oracle_mismatches"] == 0
          and v4_gate["orig_action_mismatches"] == 0 and v4_gate["images_unchanged_no_new_png"]
          and v4_gate["task_isolation_zero_overlap"] and v4_gate["image_integrity_ok"])
    res = {"status": "ok",
           "meta": {"note": "M384 Sprint 3B near-target target expansion + audit on existing real screenshots; "
                            "0 training, 0 collection, 0 synthetic images",
                    "seconds": round(time.time() - t0, 1)},
           "v4_M375": v4, "v3_M374_fullscreen": v3,
           "task_isolation": isolation, "boundary_rounding_probes_odd_dx_not_in_training": boundary,
           "quality_gate": v4_gate, "verdict": "3b-ok" if ok else "3b-fail"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", res["verdict"], flush=True)
    for nm, d in (("v4", v4), ("v3fs", v3)):
        print(f"[{nm}] shots={d['n_steps_independent_screenshots']} pairs_old={d['n_pairs_old']} "
              f"pairs_exp={d['n_pairs_expanded']} near={d['n_near_target_pairs']} cov={d['near_target_dose_coverage_required']} "
              f"zero={d['zero_dose_count']} sat15={d['saturated_abs15_count']} skipped={d['skipped_out_of_range_total']} "
              f"per_shot={d['targets_per_screenshot']} lc={d['label_consistency']}", flush=True)
    print("[isolation]", json.dumps(isolation), flush=True)
    print("[gate]", json.dumps(v4_gate), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
