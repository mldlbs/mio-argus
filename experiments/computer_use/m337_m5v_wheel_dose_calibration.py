"""M337: QGIS canvas wheel dose-response calibration (scroll +10 / +30) with set_extent restore.

Prereg: results/paper/M337_PREREG.md
Fresh QGIS pid10408; baseline canvas; for dose in (10, 30): wheel at canvas center -> read
canvas scale/extent + pxdiff -> set_extent restore -> verify. 0 training/0 collection.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402

OUT = ROOT / "results/computer_use/m337_m5v_wheel_dose_calibration.json"
DOSES = [10, 30]


def canvas_info(call):
    c = call({"op": "canvas"}, timeout=5)
    e = c.get("extent") if isinstance(c, dict) else None
    info = {"ok": bool(c.get("ok")), "rect": c.get("rect"), "scale": c.get("scale"), "extent": e}
    if e and len(e) == 4:
        info["center"] = [(e[0] + e[2]) / 2.0, (e[1] + e[3]) / 2.0]
        info["span"] = [e[2] - e[0], e[3] - e[1]]
    return info


def extent_diff(a, b):
    if not a or not b or len(a) != 4 or len(b) != 4:
        return None
    return max(abs(a[i] - b[i]) for i in range(4))


def canvas_crop(rect):
    shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
    if rect and len(rect) == 4:
        x, y, w, h = [int(v) for v in rect]
        x1, y1 = max(0, x), max(0, y)
        x2, y2 = min(shot.shape[1], x + w), min(shot.shape[0], y + h)
        if x2 > x1 and y2 > y1:
            return shot[y1:y2, x1:x2]
    return shot


def main():
    t_all = time.time()
    from client import call
    print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
    base = canvas_info(call)
    rect = base.get("rect")
    print("[base]", json.dumps(base, ensure_ascii=False), flush=True)
    if not rect:
        raise SystemExit("no canvas rect")
    qg = M20.find_qgis_window()
    if qg is None:
        raise SystemExit("no QGIS window")
    M20.focus_qg(qg)
    time.sleep(0.3)
    cx = rect[0] + rect[2] // 2
    cy = rect[1] + rect[3] // 2
    base_crop = canvas_crop(rect)
    bs = base.get("scale")

    results = []
    for dose in DOSES:
        # ensure baseline
        cur = canvas_info(call)
        if abs((cur.get("scale") or 0) - bs) > 1e-6 or (extent_diff(cur.get("extent"), base["extent"]) or 0) > 1e-6:
            call({"op": "set_extent", "box": base["extent"]}, timeout=5)
            time.sleep(0.6)
            cur = canvas_info(call)
        M20.focus_qg(qg)
        pyautogui.moveTo(cx, cy, duration=0.05)
        time.sleep(0.1)
        pyautogui.scroll(dose)
        time.sleep(0.7)
        after = canvas_info(call)
        crop = canvas_crop(rect)
        pd = round(float(np.abs(crop - base_crop).mean()), 4) if crop.shape == base_crop.shape else None
        factor = (after.get("scale") / bs) if (after.get("scale") and bs) else None
        if factor is not None and 0 < factor < 1:
            zoom_factor = round(1.0 / factor, 4)
            direction = "in"
        elif factor is not None:
            zoom_factor = round(factor, 4)
            direction = "out"
        else:
            zoom_factor = None
            direction = None
        r = call({"op": "set_extent", "box": base["extent"]}, timeout=5)
        time.sleep(0.6)
        restored = canvas_info(call)
        rel = abs(restored["scale"] - bs) / bs if restored.get("scale") else None
        ed = extent_diff(restored.get("extent"), base["extent"])
        restore_ok = bool(rel is not None and rel <= 0.001 and ed is not None and ed <= 0.005)
        row = {
            "dose": dose,
            "after": {**after, "pxdiff_vs_base": pd,
                      "scale_factor": round(factor, 5) if factor is not None else None,
                      "zoom_factor": zoom_factor, "zoom_direction": direction,
                      "scale_change_abs_frac": round(abs(1.0 - factor), 5) if factor is not None else None},
            "restored": {**restored, "set_extent_resp": r,
                         "scale_rel_diff": round(rel, 8) if rel is not None else None,
                         "extent_max_abs_diff": ed, "restore_ok": restore_ok},
        }
        results.append(row)
        print(f"[dose +{dose}] scale={after.get('scale')} factor={factor} zoom={zoom_factor} dir={direction} "
              f"pxdiff={pd} extent_span={after.get('span')} restore_ok={restore_ok} rel={rel} ed={ed}", flush=True)

    changes = [r["after"]["scale_change_abs_frac"] for r in results if r["after"]["scale_change_abs_frac"] is not None]
    d10, d30 = results[0], results[1]
    f10 = d10["after"]["scale_factor"]
    f30 = d30["after"]["scale_factor"]
    restores_ok = all(r["restored"]["restore_ok"] for r in results)
    usable = bool(f30 is not None and (f30 <= 0.909 or f30 >= 1.10) and restores_ok)
    # monotonic dose response: same direction and |change30| >= |change10| > 0
    monotonic = bool(
        f10 is not None and f30 is not None and
        (f10 - 1.0) * (f30 - 1.0) > 0 and
        abs(f30 - 1.0) >= abs(f10 - 1.0) and abs(f10 - 1.0) > 0
    )
    if usable:
        verdict = "usable-zoom-range"
    elif monotonic and restores_ok:
        verdict = "partial"
    else:
        verdict = "fail"

    res = {
        "status": "ok",
        "meta": {"note": "M337 QGIS canvas wheel dose-response calibration (+10/+30) with set_extent restore; "
                         "fresh QGIS pid10408; 0 training/0 collection",
                 "seconds": round(time.time() - t_all, 1), "canvas_center": [cx, cy], "doses": DOSES},
        "base": base,
        "dose_results": results,
        "checks": {"usable_zoom_30": usable, "monotonic_dose_response": monotonic,
                   "restores_ok": restores_ok},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", verdict, json.dumps(res["checks"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
