"""M383: Sprint 3A data engine audit - independence stats, label consistency oracle, quality gate, P0 head consistency.

Prereg: results/paper/M383_PREREG.md
Read-only offline audit of M369/M373/M374/M375 manifests + PNGs + v3/v4 policy checkpoints.
0 training, 0 collection. Writes results/computer_use/m383_data_engine_audit.json.
"""
import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

from m376_train_inkscape_pixel_policy_v2 import PixelPolicyInkscapeV2, signed_dose, STEP  # noqa: E402

OUT = ROOT / "results/computer_use/m383_data_engine_audit.json"
DATASETS = [
    ("v1_M369", ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow/manifest.json", (196, 124)),
    ("v2_M373", ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v2/manifest.json", (392, 248)),
    ("v3_M374", ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3/manifest.json", (392, 248)),
    ("v4_M375", ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/manifest.json", (392, 248)),
]
OFFSETS = (-48.0, -32.0, -24.0, -16.0, -8.0, 8.0, 16.0, 24.0, 32.0, 48.0)
X_MIN, X_MAX = 6.0, 214.0
CKPTS = {
    "v3": ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_inkscape_v3.pt",
    "v4": ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_inkscape_v4.pt",
}


def target_set(x_before, orig_target):
    ts = [float(orig_target)]
    for off in OFFSETS:
        t = x_before + off
        if X_MIN <= t <= X_MAX and abs(t - x_before) >= STEP:
            ts.append(float(t))
    out = []
    for t in ts:
        if all(abs(t - u) > 1e-6 for u in out):
            out.append(t)
    return out


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dose_hist(doses):
    hist = {str(d): 0 for d in range(-15, 16)}
    for d in doses:
        hist[str(int(d))] += 1
    n = len(doses)
    near0 = sum(1 for d in doses if abs(d) <= 1)
    sat = sum(1 for d in doses if abs(d) == 15)
    zero = sum(1 for d in doses if d == 0)
    return {"n": n, "hist": hist, "near_zero_abs_le_1": near0, "near_zero_frac": round(near0 / n, 4) if n else None,
            "zero": zero, "saturated_abs_15": sat, "saturated_frac": round(sat / n, 4) if n else None,
            "mean_abs": round(float(np.mean([abs(d) for d in doses])), 3) if n else None}


def audit_dataset(name, path, img_wh):
    if not path.exists():
        return {"error": "manifest_missing"}
    man = json.loads(path.read_text(encoding="utf-8"))
    tasks = man.get("tasks", [])
    valid = [t for t in tasks if t.get("valid")]
    invalid_ids = [int(t["task"]) for t in tasks if not t.get("valid")]
    valid_ids = [int(t["task"]) for t in valid]
    steps = []
    for t in valid:
        for st in t.get("steps", []):
            steps.append((t, st))
    hashes = []
    img_ok = 0
    img_bad = []
    dims_ok = 0
    png_missing = 0
    for t, st in steps:
        p = ROOT / st["png"]
        if not p.exists():
            png_missing += 1
            img_bad.append({"png": st["png"], "error": "missing"})
            continue
        hashes.append(sha_file(p))
        try:
            im = Image.open(p).convert("RGB")
            a = np.asarray(im, dtype=np.float32)
            std = float(a.mean(axis=2).std())
            ok = (im.size == img_wh and std > 1.0)
            if im.size == img_wh:
                dims_ok += 1
            if ok:
                img_ok += 1
            else:
                img_bad.append({"png": st["png"], "size": list(im.size), "std": round(std, 2)})
        except Exception as e:
            img_bad.append({"png": st["png"], "error": repr(e)})
    hash_counts = Counter(hashes)
    unique_hashes = len(hash_counts)
    dup_hashes = {h: c for h, c in hash_counts.items() if c > 1}
    # paired targets + dose distribution + coverage
    pairs = []
    per_shot_cov = []
    for t, st in steps:
        xb = float(st["x_before"])
        tx = float(t["target_x"])
        ts = target_set(xb, tx)
        per_shot_cov.append(len(ts))
        for tgt in ts:
            pairs.append(signed_dose(tgt, xb))
    # label consistency oracle
    label_mismatch = []
    dx_mismatch = []
    dx_exact_count = 0
    parity_odd = 0
    half_round = 0
    sat_steps = 0
    for t, st in steps:
        xb, xa = float(st["x_before"]), float(st.get("x_after")) if st.get("x_after") is not None else None
        tx = float(t["target_x"])
        if xa is not None:
            diff = tx - xb
            if abs(diff % 2.0) > 1e-9:
                parity_odd += 1
            if abs((abs(diff) / 2.0) % 1.0 - 0.5) < 1e-9:
                half_round += 1
        theo = signed_dose(tx, xb)
        rec_signed = (1 if st.get("action_dir") == "right" else -1) * int(st.get("action_d", 0))
        if theo != rec_signed:
            label_mismatch.append({"task": t["task"], "step": st["step"], "theo": theo, "rec": rec_signed,
                                   "x_before": xb, "target_x": tx})
        if abs(theo) == 15:
            sat_steps += 1
        exp_dx = rec_signed * STEP
        dxa = st.get("dx_actual")
        if dxa is not None and abs(dxa - exp_dx) <= 0.01:
            dx_exact_count += 1
        else:
            dx_mismatch.append({"task": t["task"], "step": st["step"], "expected_dx": exp_dx, "dx_actual": dxa})
    fullscreen_valid = [t for t in valid if (t.get("window_rect") or [0, 0, 0, 0])[2] >= 2000]
    fullscreen_steps = sum(len(t.get("steps", [])) for t in fullscreen_valid)
    return {
        "manifest": str(path.relative_to(ROOT)).replace("\\", "/"),
        "verdict": man.get("summary", {}).get("verdict"),
        "n_tasks": len(tasks), "n_valid_tasks": len(valid), "n_invalid_tasks": len(tasks) - len(valid),
        "invalid_task_ids": invalid_ids,
        "n_steps_valid": len(steps), "n_png_files": len(steps) - png_missing,
        "unique_png_sha256": unique_hashes, "duplicate_png_hash_groups": len(dup_hashes),
        "duplicate_png_hash_examples": [{"sha": h[:12], "count": c} for h, c in list(dup_hashes.items())[:5]],
        "n_target_paired_samples": len(pairs),
        "targets_per_screenshot": {
            "min": int(min(per_shot_cov)) if per_shot_cov else None,
            "median": float(np.median(per_shot_cov)) if per_shot_cov else None,
            "max": int(max(per_shot_cov)) if per_shot_cov else None,
        },
        "target_x_range": [min(float(t["target_x"]) for t in valid), max(float(t["target_x"]) for t in valid)] if valid else None,
        "start_x_range": [min(float(t["start_x"]) for t in valid), max(float(t["start_x"]) for t in valid)] if valid else None,
        "fullscreen_valid_tasks": len(fullscreen_valid), "fullscreen_valid_steps": fullscreen_steps,
        "image_integrity": {"expected_wh": list(img_wh), "ok": img_ok, "dims_ok": dims_ok,
                            "missing": png_missing, "bad": img_bad[:5], "bad_count": len(img_bad)},
        "label_consistency": {
            "n_steps_checked": len(steps), "theoretical_vs_recorded_mismatches": len(label_mismatch),
            "mismatch_examples": label_mismatch[:5],
            "dx_exact_count": dx_exact_count, "dx_exact_frac": round(dx_exact_count / len(steps), 4) if steps else None,
            "dx_mismatches": len(dx_mismatch), "dx_mismatch_examples": dx_mismatch[:5],
            "parity_odd_count": parity_odd, "half_round_count": half_round,
            "saturated_step_dose15_count": sat_steps,
        },
        "paired_dose_distribution": dose_hist(pairs),
    }


def eval_head_consistency(ckpt_name, ckpt_path, v4_manifest):
    if not ckpt_path.exists():
        return {"error": "ckpt_missing"}
    ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    model = PixelPolicyInkscapeV2()
    model.load_state_dict(ck["state_dict"])
    model.eval()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(dev)
    x_norm = float(ck.get("x_norm", 400.0))
    tasks = [t for t in v4_manifest["tasks"] if t.get("valid") and int(t["task"]) % 5 == 0]
    rows = []
    with torch.no_grad():
        for t in tasks:
            tx = float(t["target_x"])
            for st in t.get("steps", []):
                p = ROOT / st["png"]
                im = Image.open(p).convert("RGB").resize((392, 248))
                arr = np.asarray(im, dtype=np.float32) / 255.0
                x = torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0).to(dev)
                xb = float(st["x_before"])
                for tgt in target_set(xb, tx):
                    tf = torch.tensor([[tgt / 400.0]], dtype=torch.float32, device=dev)
                    px, pd = model(x, tf)
                    pred_x = float(px.item()) * x_norm
                    pred_d_x = signed_dose(tgt, pred_x)
                    pred_d_cls = int(pd.argmax(dim=1).item()) - 15
                    true_d = signed_dose(tgt, xb)
                    rows.append({"task": int(t["task"]), "x_before": xb, "target_x": tgt, "true_dose": true_d,
                                 "pred_x": pred_x, "pred_d_x": pred_d_x, "pred_d_cls": pred_d_cls,
                                 "abs_target_minus_pred": abs(tgt - pred_x),
                                 "abs_x_err": abs(pred_x - xb)})
    x_err = np.array([r["abs_x_err"] for r in rows])
    d_true = np.array([r["true_dose"] for r in rows])
    d_pred_x = np.array([r["pred_d_x"] for r in rows])
    d_pred_cls = np.array([r["pred_d_cls"] for r in rows])
    dead = np.array([r["abs_target_minus_pred"] <= 1.0 for r in rows])
    dead_rows = [r for r in rows if r["abs_target_minus_pred"] <= 1.0]
    nondead_rows = [r for r in rows if r["abs_target_minus_pred"] > 1.0]
    per_task = {}
    for tid in sorted(set(r["task"] for r in rows)):
        rs = [r for r in rows if r["task"] == tid]
        xe = np.array([r["abs_x_err"] for r in rs])
        dt = np.array([r["true_dose"] for r in rs])
        dp = np.array([r["pred_d_x"] for r in rs])
        per_task[str(tid)] = {"n": len(rs), "x_mae_units": round(float(xe.mean()), 3),
                              "xhead_dose_exact": round(float((dp == dt).mean()), 3),
                              "deadzone_frac": round(float(np.mean([r["abs_target_minus_pred"] <= 1.0 for r in rs])), 3)}
    return {
        "checkpoint": str(ckpt_path.relative_to(ROOT)).replace("\\", "/"),
        "n_val_samples": len(rows),
        "x_mae_units": round(float(x_err.mean()), 4),
        "xhead_dose_exact": round(float((d_pred_x == d_true).mean()), 4),
        "xhead_dose_hit1": round(float((np.abs(d_pred_x - d_true) <= 1).mean()), 4),
        "clshead_dose_exact": round(float((d_pred_cls == d_true).mean()), 4),
        "head_agreement_x_vs_cls": round(float((d_pred_x == d_pred_cls).mean()), 4),
        "deadzone_frac_pred": round(float(dead.mean()), 4),
        "deadzone": {
            "n": len(dead_rows),
            "true_dose_nonzero_but_pred_zero": sum(1 for r in dead_rows if r["true_dose"] != 0 and r["pred_d_x"] == 0),
            "x_mae_units": round(float(np.mean([r["abs_x_err"] for r in dead_rows])), 3) if dead_rows else None,
            "mean_abs_target_minus_pred": round(float(np.mean([r["abs_target_minus_pred"] for r in dead_rows])), 3) if dead_rows else None,
        },
        "nondeadzone": {
            "n": len(nondead_rows),
            "x_mae_units": round(float(np.mean([r["abs_x_err"] for r in nondead_rows])), 3) if nondead_rows else None,
            "xhead_dose_exact": round(float(np.mean([r["pred_d_x"] == r["true_dose"] for r in nondead_rows])), 4) if nondead_rows else None,
        },
        "per_task": per_task,
        "examples_deadzone_missed_action": [
            {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}
            for r in dead_rows if r["true_dose"] != 0 and r["pred_d_x"] == 0][:6],
    }


def main():
    t0 = time.time()
    audit = {"datasets": {}}
    manifests = {}
    for name, path, wh in DATASETS:
        a = audit_dataset(name, path, wh)
        audit["datasets"][name] = a
        if path.exists():
            manifests[name] = json.loads(path.read_text(encoding="utf-8"))
    # task isolation / pair overlap checks
    iso = {}
    if "v4_M375" in manifests:
        v4 = manifests["v4_M375"]
        train_pairs = set()
        val_pairs = set()
        for t in v4["tasks"]:
            if not t.get("valid"):
                continue
            pair = (float(t["start_x"]), float(t["target_x"]))
            (val_pairs if int(t["task"]) % 5 == 0 else train_pairs).add(pair)
        iso["v4_train_val_pair_overlap"] = len(train_pairs & val_pairs)
        iso["v4_train_pairs"] = len(train_pairs)
        iso["v4_val_pairs"] = len(val_pairs)
    if "v3_M374" in manifests and "v4_M375" in manifests:
        v3 = manifests["v3_M374"]
        v4 = manifests["v4_M375"]
        v3_pairs = {(float(t["start_x"]), float(t["target_x"])) for t in v3["tasks"]}
        v4_pairs = {(float(t["start_x"]), float(t["target_x"])) for t in v4["tasks"]}
        v4_val_pairs = {(float(t["start_x"]), float(t["target_x"])) for t in v4["tasks"]
                        if t.get("valid") and int(t["task"]) % 5 == 0}
        v3_fs_pairs = {(float(t["start_x"]), float(t["target_x"])) for t in v3["tasks"]
                       if t.get("valid") and (t.get("window_rect") or [0, 0, 0, 0])[2] >= 2000}
        iso["v3_v4_pair_overlap_all"] = len(v3_pairs & v4_pairs)
        iso["v3_fullscreen_train_vs_v4_val_overlap"] = len(v3_fs_pairs & v4_val_pairs)
        iso["v3_fullscreen_valid_tasks"] = len(v3_fs_pairs)
    # cross-dataset pair duplicates
    all_pair_counts = Counter()
    for name, man in manifests.items():
        for t in man["tasks"]:
            all_pair_counts[(float(t["start_x"]), float(t["target_x"]))] += 1
    iso["cross_dataset_duplicate_pairs"] = sum(1 for k, c in all_pair_counts.items() if c > 1)
    audit["task_isolation"] = iso

    # P0 head consistency on v4 holdout
    audit["head_consistency_v4_holdout"] = {}
    if "v4_M375" in manifests:
        for nm, ck in CKPTS.items():
            audit["head_consistency_v4_holdout"][nm] = eval_head_consistency(nm, ck, manifests["v4_M375"])

    # quality gate on v4 and merged pool (v3 fullscreen valid + v4 valid non-holdout train, v4 holdout val)
    def gate_for(v4_key, v3_key=None):
        v4 = audit["datasets"].get(v4_key, {})
        checks = {}
        checks["image_integrity"] = bool(v4.get("image_integrity", {}).get("bad_count", 1) == 0
                                         and v4.get("image_integrity", {}).get("missing", 1) == 0)
        lc = v4.get("label_consistency", {})
        checks["label_consistency"] = bool(lc.get("theoretical_vs_recorded_mismatches", 1) == 0)
        checks["action_truth_dx_exact"] = bool(lc.get("dx_exact_frac") == 1.0 and lc.get("dx_mismatches", 1) == 0)
        checks["task_isolation"] = bool(iso.get("v4_train_val_pair_overlap", 1) == 0
                                        and iso.get("v3_fullscreen_train_vs_v4_val_overlap", 1) == 0)
        checks["duplicate_screenshots"] = bool(v4.get("duplicate_png_hash_groups", 1) == 0)
        checks["state_transition_ready_after_screenshots"] = False  # P2 gap: manifests have only pre-action png
        core_ok = all(checks[k] for k in ("image_integrity", "label_consistency", "action_truth_dx_exact",
                                          "task_isolation"))
        return {"checks": checks, "core_gate_pass": core_ok,
                "state_transition_gate": checks["state_transition_ready_after_screenshots"]}

    audit["quality_gate"] = {
        "v4_M375": gate_for("v4_M375"),
        "merged_M382_pool": gate_for("v4_M375", "v3_M374"),
    }
    v4_ds = audit["datasets"].get("v4_M375", {})
    v4_lc = v4_ds.get("label_consistency", {})
    v4_img = v4_ds.get("image_integrity", {})
    audit_ok = bool(v4_lc.get("theoretical_vs_recorded_mismatches") == 0
                    and v4_lc.get("dx_exact_frac") == 1.0
                    and audit["quality_gate"]["v4_M375"]["checks"]["task_isolation"]
                    and v4_img.get("bad_count") == 0 and v4_img.get("missing") == 0)
    audit["verdict"] = "audit-ok" if audit_ok else "audit-fail"
    audit["meta"] = {"note": "M383 Sprint 3A read-only data engine audit; 0 training, 0 collection",
                     "seconds": round(time.time() - t0, 1)}
    OUT.write_text(json.dumps(audit, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", audit["verdict"], flush=True)
    for name in ("v1_M369", "v2_M373", "v3_M374", "v4_M375"):
        d = audit["datasets"].get(name, {})
        print(f"[{name}] tasks={d.get('n_valid_tasks')}/{d.get('n_tasks')} steps={d.get('n_steps_valid')} "
              f"unique_png={d.get('unique_png_sha256')} dup_groups={d.get('duplicate_png_hash_groups')} "
              f"pairs={d.get('n_target_paired_samples')} cov={d.get('targets_per_screenshot')} "
              f"img_bad={d.get('image_integrity',{}).get('bad_count')} "
              f"lc_mismatch={d.get('label_consistency',{}).get('theoretical_vs_recorded_mismatches')} "
              f"dx_exact={d.get('label_consistency',{}).get('dx_exact_frac')}", flush=True)
    print("[isolation]", json.dumps(iso), flush=True)
    for nm, h in audit["head_consistency_v4_holdout"].items():
        print(f"[head {nm}] x_mae={h.get('x_mae_units')} xexact={h.get('xhead_dose_exact')} "
              f"clsexact={h.get('clshead_dose_exact')} agree={h.get('head_agreement_x_vs_cls')} "
              f"deadfrac={h.get('deadzone_frac_pred')} dead={h.get('deadzone')} nondead={h.get('nondeadzone')}", flush=True)
    print("[gate]", json.dumps(audit["quality_gate"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
