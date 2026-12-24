"""M550: read-only calibration of refined generic saturated-foreground detector
(ignore border-touching components) on M545 Scribus + M547 Inkscape + M549 Blender frames.
Prereg: results/paper/M550_PREREG.md. 0 train, 0 collect, 0 inference, no app launches.
"""
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m550_detector_calibration.json"
SOURCES = [
    ("scribus_v1", "results/computer_use/m545_phase1_scribus_collection.json"),
    ("inkscape_v7", "results/computer_use/m547_phase1_inkscape_collection.json"),
    ("blender_v1", "results/computer_use/m549_phase1_blender_collection.json"),
]
TOL = 0.004


def center(path, ignore_border=False):
    img = cv2.imread(str(ROOT / path))
    if img is None:
        return None
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(m, connectivity=8)
    if n <= 1:
        return None
    cands = []
    for k in range(1, n):
        area = int(stats[k, cv2.CC_STAT_AREA])
        if area < 20:
            continue
        x, y, ww, hh = [int(stats[k, i]) for i in range(4)]
        touches = bool(x <= 0 or y <= 0 or x + ww >= w or y + hh >= h)
        cands.append((k, area, touches))
    if not cands:
        return None
    if ignore_border:
        interior = [c for c in cands if not c[2]]
        pool = interior if interior else cands
    else:
        pool = cands
    k = max(pool, key=lambda c: c[1])[0]
    return float(cents[k][0] / w)


def evaluate(source, ignore_border):
    d = json.loads((ROOT / source).read_text(encoding="utf-8"))
    rows = [r for r in d["tasks"] if r.get("success")]
    fin, tpl, targets = [], [], []
    for r in rows:
        c1 = center(r["last_post_png"], ignore_border)
        c2 = center(r["target_template_png"], ignore_border)
        if c1 is not None and c2 is not None:
            fin.append(c1)
            tpl.append(c2)
            targets.append(float(r["target_x"]))
    n = len(fin)
    if n == 0:
        return {"n": 0}
    correct = sum(1 for i in range(n) if abs(fin[i] - tpl[i]) <= TOL)
    wrong_all = [(i, j) for i in range(n) for j in range(n) if i != j]
    wrong_diff = [(i, j) for i in range(n) for j in range(n)
                  if i != j and abs(targets[i] - targets[j]) > 1e-9]
    fp_all = sum(1 for i, j in wrong_all if abs(fin[i] - tpl[j]) <= TOL)
    fp_diff = sum(1 for i, j in wrong_diff if abs(fin[i] - tpl[j]) <= TOL)
    return {
        "n_checked": n, "tol": TOL,
        "correct_n": correct, "correct_rate": round(correct / n, 4),
        "wrong_all_n": len(wrong_all), "wrong_all_fp": fp_all,
        "wrong_all_fpr": round(fp_all / len(wrong_all), 4) if wrong_all else None,
        "wrong_diff_target_n": len(wrong_diff), "wrong_diff_target_fp": fp_diff,
        "wrong_diff_target_fpr": round(fp_diff / len(wrong_diff), 4) if wrong_diff else None,
        "fpr_le_5pct": bool(fp_diff / len(wrong_diff) <= 0.05) if wrong_diff else None,
        "correct_abs_diff_max": round(max(abs(fin[i] - tpl[i]) for i in range(n)), 6),
    }


def main():
    results = {"meta": {"note": "M550 read-only generic detector calibration on Scribus/Inkscape/Blender "
                                "Phase-1 frames; baseline=largest saturated CC; refined=ignore border-touching "
                                "components (fallback all); tol=0.004; GIMP holdout untouched; 0 train/0 collect"},
               "apps": {}}
    for app, source in SOURCES:
        base = evaluate(source, ignore_border=False)
        ref = evaluate(source, ignore_border=True)
        results["apps"][app] = {"source_json": source, "baseline": base, "refined": ref}
    all_ok = all(v["refined"].get("correct_n") == v["refined"].get("n_checked") == 20
                 and v["refined"].get("fpr_le_5pct") for v in results["apps"].values())
    results["refined_all_apps_pass"] = all_ok
    results["verdict"] = "550-ok" if all_ok else "550-ok-refinement-insufficient"
    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    for app in results["apps"]:
        b = results["apps"][app]["baseline"]
        r = results["apps"][app]["refined"]
        print(f"[{app}] base correct {b['correct_n']}/{b['n_checked']} diffFPR {b['wrong_diff_target_fpr']} "
              f"-> refined correct {r['correct_n']}/{r['n_checked']} diffFPR {r['wrong_diff_target_fpr']}")
    print("[all_ok]", all_ok, "[verdict]", results["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
