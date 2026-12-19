"""M359: 2nd multi-extent wide-view collection session (8 new centers x5 zooms = 40 PNGs).

Prereg: results/paper/M359_PREREG.md
Refuses to run if collection budget full. Uses bridge set_extent + canvas; saves PNGs to
artifacts/computer_use/m5v/sprint_multi_extent2/ + manifest. 0 training, 1 collection session.
"""
import json
import math
import shutil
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

OUT = ROOT / "results/computer_use/m359_multi_extent_data_collection2.json"
DATA_DIR = ROOT / "artifacts/computer_use/m5v/sprint_multi_extent2"
STATE = ROOT / "results/paper/AUTONOMY_STATE.json"
CE = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
BASE_SCALE = 318059.1985124024
HALF_DX, HALF_DY = 1.33946, 0.84933
EXTENTS = [
    {"id": "E5_115.3_40.8_b1.00", "center": [115.3, 40.8], "base": 1.00},
    {"id": "E6_116.4_39.3_b1.10", "center": [116.4, 39.3], "base": 1.10},
    {"id": "E7_117.4_40.8_b1.20", "center": [117.4, 40.8], "base": 1.20},
    {"id": "E8_118.2_39.6_b1.30", "center": [118.2, 39.6], "base": 1.30},
    {"id": "E9_115.0_39.6_b1.15", "center": [115.0, 39.6], "base": 1.15},
    {"id": "E10_117.8_40.5_b1.25", "center": [117.8, 40.5], "base": 1.25},
    {"id": "E11_116.0_41.2_b1.05", "center": [116.0, 41.2], "base": 1.05},
    {"id": "E12_116.8_39.0_b1.35", "center": [116.8, 39.0], "base": 1.35},
]
ZOOMS = [0.75, 0.82, 0.88, 0.94, 1.00]


def budget_allows():
    s = json.loads(STATE.read_text(encoding="utf-8"))
    b = s.get("budget", {})
    today = time.strftime("%Y-%m-%d")
    if b.get("date") != today:
        return True, f"new budget day: {b.get('date')} -> {today}"
    used = int(b.get("collect_sessions_today", 0))
    cap = int(b.get("collect_cap", 2))
    if used >= cap:
        return False, f"collection cap full today ({used}/{cap})"
    return True, f"collection allowed ({used}/{cap})"


def canvas_info(call):
    c = call({"op": "canvas"}, timeout=5)
    return {"ok": bool(c.get("ok")), "rect": c.get("rect"), "scale": c.get("scale"),
            "extent": c.get("extent")}


def extent_diff(a, b):
    if not a or not b or len(a) != 4 or len(b) != 4:
        return 1e9
    return max(abs(a[i] - b[i]) for i in range(4))


def main():
    t_all = time.time()
    ok, msg = budget_allows()
    print(f"[budget] {msg}", flush=True)
    if not ok:
        res = {"status": "deferred_budget_cap", "message": msg,
               "meta": {"note": "M357 collection deferred: daily collection cap reached; no live action taken",
                        "seconds": round(time.time() - t_all, 2)}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[out] {OUT}")
        return

    from client import call
    print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
    call({"op": "close_dialogs"}, timeout=5)
    qg = M20.find_qgis_window()
    if qg is not None:
        try:
            qg.set_focus()
        except Exception:
            pass
    canvas = canvas_info(call)
    rect = canvas["rect"]
    cx = rect[0] + rect[2] // 2
    cy = rect[1] + rect[3] // 2
    if DATA_DIR.exists():
        shutil.rmtree(DATA_DIR, ignore_errors=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    rows = []
    restores_ok = 0
    extents_restored = 0
    for ei, ext in enumerate(EXTENTS):
        cx_lon, cy_lat = ext["center"]
        for zi, z in enumerate(ZOOMS):
            abs_factor = ext["base"] * z
            hdx = HALF_DX * ext["base"] * z
            hdy = HALF_DY * ext["base"] * z
            box = [cx_lon - hdx, cy_lat - hdy, cx_lon + hdx, cy_lat + hdy]
            expected_scale = BASE_SCALE * abs_factor
            call({"op": "set_extent", "box": box}, timeout=5)
            time.sleep(0.38)
            cur = canvas_info(call)
            actual = cur["scale"]
            rel_scale_err = abs(actual - expected_scale) / expected_scale
            img_path = DATA_DIR / f"{ext['id']}_z{zi+1}_{z:.2f}.png"
            shot = pyautogui.screenshot(region=(rect[0], rect[1], rect[2], rect[3])).convert("RGB")
            shot.save(img_path)
            arr = np.asarray(shot, dtype=np.float32)
            gray = arr.mean(axis=2)
            q = (arr // 8).astype(np.uint8)
            uniq = len(np.unique(q.reshape(-1, 3), axis=0))
            row = {"task": len(rows) + 1, "extent_id": ext["id"], "center": ext["center"],
                   "base_factor": ext["base"], "zoom": z, "abs_factor": round(abs_factor, 4),
                   "box": [round(v, 6) for v in box],
                   "expected_scale": round(expected_scale, 3),
                   "actual_scale": round(actual, 3),
                   "scale_rel_err": round(rel_scale_err, 6),
                   "log_scale": round(math.log(actual / BASE_SCALE), 5),
                   "png": str(img_path.relative_to(ROOT)).replace("\\", "/"),
                   "mean_gray": round(float(gray.mean()), 2), "std_gray": round(float(gray.std()), 2),
                   "quantized_unique_colors": int(uniq),
                   "valid": bool(gray.std() >= 5)}
            rows.append(row)
            print(f"[{row['task']}/40 {ext['id']} z={z:.2f}] abs_factor={abs_factor:.3f} "
                  f"actual={actual:.1f} exp={expected_scale:.1f} rel_err={rel_scale_err:.4f} "
                  f"std={row['std_gray']} cols={uniq} valid={row['valid']}", flush=True)
        # restore canonical after each extent
        call({"op": "set_extent", "box": CE}, timeout=5)
        time.sleep(0.32)
        rest = canvas_info(call)
        rel = abs(rest["scale"] - BASE_SCALE) / BASE_SCALE
        ed = extent_diff(rest["extent"], CE)
        ok_r = bool(rel <= 1e-4 and ed <= 1e-4)
        restores_ok += int(ok_r)
        extents_restored += int(ok_r)
        print(f"[restore after {ext['id']}] ok={ok_r} rel={rel:.8f} ed={ed:.8f}", flush=True)
        if not ok_r:
            print("[abort] restore failed", flush=True)
            break

    n = len(rows)
    valid = sum(1 for r in rows if r["valid"])
    if extents_restored != len(EXTENTS) or valid < 28:
        verdict = "fail"
    elif valid >= 36 and extents_restored == len(EXTENTS):
        verdict = "collected-ok"
    else:
        verdict = "partial"
    res = {
        "status": "ok" if extents_restored == len(EXTENTS) else "aborted_restore_failed",
        "meta": {"note": "M359 2nd real multi-extent wide-view data collection on QGIS pid7508; 8 new extents x5 "
                         "zooms=40 canvas PNGs; 0 training; 1 collection session (2/2 today)",
                 "seconds": round(time.time() - t_all, 1), "base_scale": BASE_SCALE, "canon": CE,
                 "extents": EXTENTS, "zooms": ZOOMS, "rect": rect,
                 "collection_session": 1, "training": 0},
        "summary": {"n": n, "valid": valid, "extents_restored": extents_restored,
                    "verdict": verdict, "collected_ok": bool(verdict == "collected-ok")},
        "tasks": rows,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (DATA_DIR / "manifest.json").write_text(json.dumps({
        "extents": EXTENTS, "zooms": ZOOMS, "base_scale": BASE_SCALE, "canon_extent": CE,
        "tasks": rows, "summary": res["summary"],
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
