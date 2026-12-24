"""M548: read-only joint tolerance calibration of generic screenshot success criterion on
Scribus (M545) + Inkscape (M547) Phase-1 collections. Prereg: results/paper/M548_PREREG.md.
0 train, 0 collect, 0 inference, no app launches.
"""
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m548_joint_calibration.json"
SOURCES = [
    ("scribus_v1", "results/computer_use/m545_phase1_scribus_collection.json"),
    ("inkscape_v7", "results/computer_use/m547_phase1_inkscape_collection.json"),
]
TOLS = [0.001, 0.002, 0.003, 0.004, 0.005, 0.006, 0.008, 0.01]


def center(path):
    img = cv2.imread(str(ROOT / path))
    if img is None:
        return None
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(m, connectivity=8)
    if n <= 1:
        return None
    k = int(np.argmax(stats[1:, cv2.CC_STAT_AREA])) + 1
    if int(stats[k, cv2.CC_STAT_AREA]) < 20:
        return None
    return float(cents[k][0] / img.shape[1])


def main():
    results = {}
    pooled_correct = {t: [0, 0] for t in TOLS}
    pooled_wrong = {t: [0, 0] for t in TOLS}
    for app, rel in SOURCES:
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        fin, tpl = [], []
        for r in d["tasks"]:
            if not r.get("success"):
                continue
            c1 = center(r["last_post_png"])
            c2 = center(r["target_template_png"])
            if c1 is not None and c2 is not None:
                fin.append(c1)
                tpl.append(c2)
        n = len(fin)
        dif = [abs(fin[i] - tpl[i]) for i in range(n)]
        wrong = [abs(fin[i] - tpl[j]) for i in range(n) for j in range(n) if i != j]
        table = []
        for tol in TOLS:
            ck = sum(1 for x in dif if x <= tol)
            wf = sum(1 for x in wrong if x <= tol)
            pooled_correct[tol][0] += ck
            pooled_correct[tol][1] += n
            pooled_wrong[tol][0] += wf
            pooled_wrong[tol][1] += len(wrong)
            table.append({"tol_norm_width": tol, "correct_n": ck, "correct_rate": round(ck / n, 4),
                          "wrong_fp": wf, "wrong_n": len(wrong),
                          "wrong_fpr": round(wf / len(wrong), 4),
                          "fpr_le_5pct": bool(wf / len(wrong) <= 0.05) if wrong else None})
        results[app] = {"source_json": rel, "n_checked": n,
                        "correct_abs_diff_max": round(max(dif), 6),
                        "correct_abs_diff_median": round(float(np.median(dif)), 6),
                        "threshold_table": table}
    pooled_table = []
    for tol in TOLS:
        ck, cn = pooled_correct[tol]
        wf, wn = pooled_wrong[tol]
        pooled_table.append({"tol_norm_width": tol, "correct_n": ck, "correct_n_total": cn,
                             "correct_rate": round(ck / cn, 4), "wrong_fp": wf, "wrong_n": wn,
                             "wrong_fpr": round(wf / wn, 4), "fpr_le_5pct": bool(wf / wn <= 0.05) if wn else None})
    chosen = None
    for row in pooled_table:
        if row["correct_n"] == row["correct_n_total"] and row["fpr_le_5pct"]:
            # require per-app correctness 20/20 and per-app FPR <=5%
            per_app_ok = True
            for app in results:
                r = [x for x in results[app]["threshold_table"] if x["tol_norm_width"] == row["tol_norm_width"]][0]
                if r["correct_n"] != results[app]["n_checked"] or not r["fpr_le_5pct"]:
                    per_app_ok = False
            if per_app_ok:
                chosen = row["tol_norm_width"]
                break
    res = {"status": "ok",
           "meta": {"note": "M548 read-only joint tolerance calibration on M545 Scribus + M547 Inkscape Phase-1 "
                            "frames (generic saturated-foreground detector); GIMP holdout untouched; 0 train/0 "
                            "collect/0 inference"},
           "apps": results, "pooled": pooled_table,
           "chosen_shared_tol": chosen,
           "verdict": "548-ok" if chosen is not None else "548-no-tolerance-meets-criteria"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[chosen]", chosen)
    for app in results:
        row = [x for x in results[app]["threshold_table"] if x["tol_norm_width"] == (chosen or 0.004)][0]
        print(f"[{app}] at tol {row['tol_norm_width']}: correct {row['correct_n']}/{results[app]['n_checked']} "
              f"wrong_fpr {row['wrong_fpr']}")
    print("[verdict]", res["verdict"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
