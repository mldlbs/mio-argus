"""M650: build and verify expanded training-domain sample manifest
(old 387 samples + seed63 three-app collections excluding Blender task11).
No training, no collection, no GIMP data. Prereg: results/paper/M650_PREREG.md.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m574_option_a_retrain_seed62 as m574  # noqa: E402

OUT = ROOT / "results/computer_use/m650_expanded_dataset_check.json"
MANIFEST = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/expanded_seed63_manifest.json"

NEW_SOURCES = [
    {"app": "scribus_v1", "step": 1.0, "json": "results/computer_use/m646_scribus_seed63_collection.json"},
    {"app": "inkscape_v7", "step": 2.0, "json": "results/computer_use/m647_inkscape_seed63_collection.json"},
    {"app": "blender_v1", "step": 1.0, "json": "results/computer_use/m648_blender_seed63_collection.json"},
]


def displacement_bucket(keys):
    a = abs(float(keys))
    if a <= 5:
        return "le5"
    if a <= 12:
        return "6_12"
    return "gt12"


def dist_summary(samples):
    counts = {"le5": 0, "6_12": 0, "gt12": 0}
    for s in samples:
        keys = (float(s["target_x"]) - float(s["x_cur"])) / float(s["step"])
        counts[displacement_bucket(keys)] += 1
    return counts


def main():
    t0 = time.time()
    old_samples, old_per_app = m574.build_combined_samples()
    assert len(old_samples) == 387, len(old_samples)
    assert not any("gimp" in json.dumps(s).lower() for s in old_samples)

    new_samples = []
    new_per_app = {}
    skipped_rows = []
    for src in NEW_SOURCES:
        app = src["app"]
        step = float(src["step"])
        jrel = src["json"]
        assert "gimp" not in jrel.lower()
        data = json.loads((ROOT / jrel).read_text(encoding="utf-8"))
        cnt_pre = cnt_post = 0
        n_rows = n_skipped = 0
        for r in data.get("tasks", []):
            n_rows += 1
            if not r.get("success") or not r.get("target_template_png"):
                skipped_rows.append({"app": app, "task": r.get("task"), "reason": "not_success_or_no_target_template"})
                n_skipped += 1
                continue
            if r.get("target_template") and r.get("target_template", {}).get("ok") is False:
                skipped_rows.append({"app": app, "task": r.get("task"), "reason": "target_template_not_ok"})
                n_skipped += 1
                continue
            if not str(r.get("pre_png", "")).startswith("artifacts/") or app not in str(r.get("pre_png", "")):
                skipped_rows.append({"app": app, "task": r.get("task"), "reason": "app_path_mismatch"})
                n_skipped += 1
                continue
            assert "gimp" not in json.dumps(r).lower(), "GIMP reference in training task"
            c_tpl = m574.generic_center(r["target_template_png"])
            if c_tpl is None:
                skipped_rows.append({"app": app, "task": r.get("task"), "reason": "target_center_none"})
                n_skipped += 1
                continue
            target_x = float(r["target_x"])
            c_cur = m574.generic_center(r["pre_png"])
            if c_cur is None:
                skipped_rows.append({"app": app, "task": r.get("task"), "reason": "pre_center_none"})
                n_skipped += 1
                continue
            x_cur = float(r["start_x"])
            new_samples.append({
                "app": app, "source_json": jrel, "task": int(r["task"]), "frame_kind": "pre",
                "current_png": r["pre_png"], "target_png": r["target_template_png"],
                "x_cur": x_cur, "target_x": target_x, "step": step,
                "dose_y": m574.clamp_dose((target_x - x_cur) / step) / float(m574.MAX_DOSE),
                "d_norm": c_tpl - c_cur, "c_cur": c_cur, "c_tgt": c_tpl,
            })
            cnt_pre += 1
            for s in r.get("steps", []):
                xa = s.get("x_after")
                if not s.get("post_png") or xa is None:
                    continue
                c_post = m574.generic_center(s["post_png"])
                if c_post is None:
                    continue
                new_samples.append({
                    "app": app, "source_json": jrel, "task": int(r["task"]),
                    "frame_kind": f"post{s.get('step')}",
                    "current_png": s["post_png"], "target_png": r["target_template_png"],
                    "x_cur": float(xa), "target_x": target_x, "step": step,
                    "dose_y": m574.clamp_dose((target_x - float(xa)) / step) / float(m574.MAX_DOSE),
                    "d_norm": c_tpl - c_post, "c_cur": c_post, "c_tgt": c_tpl,
                })
                cnt_post += 1
        new_per_app[app] = {"n_pre": cnt_pre, "n_post": cnt_post, "n_total": cnt_pre + cnt_post,
                            "rows": n_rows, "skipped_rows": n_skipped}

    all_samples = old_samples + new_samples
    # checks
    missing_files = [s["current_png"] for s in all_samples
                     if not (ROOT / s["current_png"]).exists()] + [s["target_png"] for s in all_samples
                     if not (ROOT / s["target_png"]).exists()]
    keys = [(s["source_json"], s["task"], s["frame_kind"]) for s in all_samples]
    dup_keys = len(keys) - len(set(keys))
    no_gimp = not any("gimp" in json.dumps(s).lower() for s in all_samples)
    old_counts = {a: {"n": sum(1 for s in old_samples if s["app"] == a)} for a in old_per_app}
    new_counts = {a: {"n": sum(1 for s in new_samples if s["app"] == a)} for a in new_per_app}
    checks = {
        "no_gimp_anywhere": bool(no_gimp),
        "missing_files_n": len(missing_files),
        "missing_files_sample": missing_files[:5],
        "duplicate_sample_keys": dup_keys,
        "old_n": len(old_samples),
        "new_n": len(new_samples),
        "total_n": len(all_samples),
        "new_per_app": new_per_app,
        "old_per_app_counts": {a: old_counts[a]["n"] for a in old_counts},
        "new_per_app_counts": {a: new_counts[a]["n"] for a in new_counts},
        "old_displacement_dist": dist_summary(old_samples),
        "new_displacement_dist": dist_summary(new_samples),
        "all_displacement_dist": dist_summary(all_samples),
        "skipped_rows": skipped_rows,
    }
    ok = (no_gimp and not missing_files and dup_keys == 0 and len(all_samples) > len(old_samples)
          and all(v["n"] > 0 for v in new_counts.values()))
    manifest = {
        "meta": {"note": "M650 expanded training-domain manifest: old 387 samples (seed60/61/62 three apps) + "
                         "seed63 three-app collections excluding non-success/missing-target_template rows; "
                         "hard assert no gimp; no GIMP data",
                 "source_old": "m574 build_combined_samples (SOURCES seed60/61/62)",
                 "source_new": NEW_SOURCES,
                 "n_old": len(old_samples), "n_new": len(new_samples), "n_total": len(all_samples),
                 "checks": checks},
        "samples": all_samples,
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    res = {"status": "ok",
           "meta": {"note": "M650 expanded dataset build check (0 train/0 collect)",
                    "elapsed_seconds": round(time.time() - t0, 2),
                    "manifest": str(MANIFEST.relative_to(ROOT)).replace("\\", "/")},
           "checks": checks,
           "verdict": "650-ok" if ok else "fail"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[checks]", json.dumps(checks, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["elapsed_seconds"], flush=True)


if __name__ == "__main__":
    main()
