"""M336: calibrate QGIS canvas pixel actions (wheel zoom / drag pan) -> bridge canvas verifier.

Prereg: results/paper/M336_PREREG.md
Fresh QGIS pid10408; baseline canvas scale/extent; wheel +2 at canvas center; read canvas;
set_extent restore; drag +100px; read canvas; set_extent restore. 0 training/0 collection.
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

OUT = ROOT / "results/computer_use/m336_m5v_canvas_calibration.json"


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


def canvas_shot(rect):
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
    print("[base]", json.dumps(base, ensure_ascii=False), flush=True)
    rect = base.get("rect")
    if not rect or len(rect) != 4:
        print("[fail] no canvas rect")
        return
    qg = M20.find_qgis_window()
    if qg is None:
        print("[fail] no QGIS window")
        return
    M20.focus_qg(qg)
    time.sleep(0.3)
    cx = rect[0] + rect[2] // 2
    cy = rect[1] + rect[3] // 2
    base_crop = canvas_shot(rect)

    # wheel zoom
    pyautogui.moveTo(cx, cy, duration=0.05)
    time.sleep(0.1)
    pyautogui.scroll(2)
    time.sleep(0.6)
    after_wheel = canvas_info(call)
    wheel_crop = canvas_shot(rect)
    wheel_pd = round(float(np.abs(wheel_crop - base_crop).mean()), 4) if wheel_crop.shape == base_crop.shape else None
    print("[after_wheel]", json.dumps(after_wheel, ensure_ascii=False), "pxdiff", wheel_pd, flush=True)

    # restore baseline via set_extent
    r1 = call({"op": "set_extent", "box": base["extent"]}, timeout=5)
    time.sleep(0.6)
    restored1 = canvas_info(call)
    print("[restored1]", json.dumps(restored1, ensure_ascii=False), "set_extent_resp", r1, flush=True)

    # drag pan +100 px
    pyautogui.moveTo(cx, cy, duration=0.05)
    pyautogui.mouseDown()
    pyautogui.moveTo(cx + 100, cy, duration=0.25)
    pyautogui.mouseUp()
    time.sleep(0.6)
    after_drag = canvas_info(call)
    drag_crop = canvas_shot(rect)
    drag_pd = round(float(np.abs(drag_crop - base_crop).mean()), 4) if drag_crop.shape == base_crop.shape else None
    print("[after_drag]", json.dumps(after_drag, ensure_ascii=False), "pxdiff", drag_pd, flush=True)

    r2 = call({"op": "set_extent", "box": base["extent"]}, timeout=5)
    time.sleep(0.6)
    restored2 = canvas_info(call)
    print("[restored2]", json.dumps(restored2, ensure_ascii=False), "set_extent_resp", r2, flush=True)

    bs = base.get("scale")
    factor = (after_wheel.get("scale") / bs) if (bs and after_wheel.get("scale")) else None
    if factor is not None and 0 < factor < 1:
        zoom_factor = round(1.0 / factor, 4)  # wheel in -> scale decreases
        zoom_direction = "in"
    elif factor is not None:
        zoom_factor = round(factor, 4)
        zoom_direction = "out"
    else:
        zoom_factor = None
        zoom_direction = None

    wheel_scale_changed = bool(factor is not None and (factor >= 1.10 or factor <= 0.9091))
    wheel_extent_changed = bool(extent_diff(base["extent"], after_wheel.get("extent")) not in (None, 0.0) and
                                extent_diff(base["extent"], after_wheel.get("extent")) > 1e-4)

    drag_scale_ok = None
    drag_shift_frac = None
    if base.get("center") and after_drag.get("center") and base.get("span") and after_drag.get("scale") and bs:
        dx = after_drag["center"][0] - base["center"][0]
        dy = after_drag["center"][1] - base["center"][1]
        drag_shift_frac = round(max(abs(dx) / base["span"][0] if base["span"][0] else 0,
                                    abs(dy) / base["span"][1] if base["span"][1] else 0), 4)
        drag_scale_ok = bool(abs(after_drag["scale"] - bs) / bs <= 0.01)
    drag_shifted = bool(drag_shift_frac is not None and drag_shift_frac >= 0.01)

    def restore_ok(r):
        if not r.get("scale") or not bs:
            return False
        rel = abs(r["scale"] - bs) / bs
        ed = extent_diff(r.get("extent"), base["extent"])
        return bool(rel <= 0.001 and ed is not None and ed <= 0.005)

    rest1_ok = restore_ok(restored1)
    rest2_ok = restore_ok(restored2)

    if wheel_scale_changed and wheel_extent_changed and drag_shifted and drag_scale_ok and rest1_ok and rest2_ok:
        verdict = "calibration-ok"
    elif (wheel_scale_changed or drag_shifted) and (rest1_ok or rest2_ok):
        verdict = "partial"
    else:
        verdict = "fail"

    res = {
        "status": "ok",
        "meta": {"note": "M336 M5-V canvas action calibration: wheel +2 at canvas center, drag +100px, "
                         "bridge set_extent restore between; fresh QGIS pid10408; 0 training/0 collection",
                 "seconds": round(time.time() - t_all, 1),
                 "canvas_center": [cx, cy], "drag_px": 100},
        "base": base,
        "after_wheel": {**after_wheel, "pxdiff_vs_base": wheel_pd,
                         "scale_factor": round(factor, 4) if factor is not None else None,
                         "zoom_factor": zoom_factor, "zoom_direction": zoom_direction},
        "restored1": {**restored1, "set_extent_resp": r1,
                      "extent_max_abs_diff": extent_diff(restored1.get("extent"), base["extent"]),
                      "restore_ok": rest1_ok},
        "after_drag": {**after_drag, "pxdiff_vs_base": drag_pd,
                       "center_shift_frac_of_span": drag_shift_frac,
                       "scale_rel_diff": round(abs(after_drag["scale"] - bs) / bs, 5) if (after_drag.get("scale") and bs) else None,
                       "scale_within_1pct": drag_scale_ok},
        "restored2": {**restored2, "set_extent_resp": r2,
                      "extent_max_abs_diff": extent_diff(restored2.get("extent"), base["extent"]),
                      "restore_ok": rest2_ok},
        "checks": {"wheel_scale_changed": wheel_scale_changed, "wheel_extent_changed": wheel_extent_changed,
                   "drag_shifted": drag_shifted, "drag_scale_within_1pct": drag_scale_ok,
                   "restore1_ok": rest1_ok, "restore2_ok": rest2_ok},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", verdict, json.dumps(res["checks"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
