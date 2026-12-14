"""Audit every captured Tk-grid dataset for the two geometry defects (M59/M73): widgets outside the canvas, and overlap.

    python experiments/computer_use/audit_dataset_geometry.py

Anything it flags was captured before the jitter clamp existed, so its numbers should be treated as suspect.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "artifacts/computer_use_inloop"
CANVAS_W, CANVAS_H, BOX_W, BOX_H = 980, 440, 120, 48


def main():
    rows = []
    for demo in sorted(BASE.glob("*/demo.json")):
        try:
            data = json.loads(demo.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, list) or not data:
            continue
        recs = [r for r in data if isinstance(r, dict) and isinstance(r.get("meta"), dict) and "rect" in r["meta"]]
        if len(recs) < 0.9 * len(data):
            continue
        by_shot = {}
        for r in recs:
            by_shot.setdefault(r["screenshot"], []).append(r)
        worst_y = worst_x = 0
        overlaps = 0
        for shot, rs in by_shot.items():
            tops = [r["meta"]["rect"][1] for r in rs]
            bots = [r["meta"]["rect"][1] + r["meta"]["rect"][3] for r in rs]
            lefts = [r["meta"]["rect"][0] for r in rs]
            rights = [r["meta"]["rect"][0] + r["meta"]["rect"][2] for r in rs]
            worst_y = max(worst_y, max(bots) - min(tops))
            worst_x = max(worst_x, max(rights) - min(lefts))
            pts = [(r["params"]["x"], r["params"]["y"]) for r in rs if "params" in r]
            for i in range(len(pts)):
                for j in range(i + 1, len(pts)):
                    if abs(pts[i][0] - pts[j][0]) < BOX_W and abs(pts[i][1] - pts[j][1]) < BOX_H:
                        overlaps += 1
        if worst_y > 800 or worst_x > 1400:      # another skin (column) or another app: out of scope
            continue
        rows.append((demo.parent.name, len(by_shot), worst_y, worst_x, overlaps))

    print(f"{'dataset':<22}{'layouts':>8}{'span_y':>8}{'span_x':>8}{'overlap':>9}  verdict")
    bad = 0
    for name, n, sy, sx, ov in sorted(rows, key=lambda r: -r[2]):
        ok = sy <= CANVAS_H and sx <= CANVAS_W and ov == 0
        bad += 0 if ok else 1
        print(f"{name:<22}{n:>8}{sy:>8}{sx:>8}{ov:>9}  {'OK' if ok else 'FAIL'}")
    print(f"\n{len(rows)} Tk-grid datasets scanned, {bad} with a geometry defect")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
