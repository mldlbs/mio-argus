"""M335: read-only feasibility probe for M5-V real canvas-drawn task + mechanical verifier.

Prereg: results/paper/M335_PREREG.md
Fresh QGIS pid10408; reads bridge canvas/truth/structure, UIA overlap with canvas rect,
screenshot canvas region color stats, and tile geometry. No clicks/input/writes. 0 train/0 collect.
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
import m244_checkable_temporal_toggle as M244  # noqa: E402

OUT = ROOT / "results/computer_use/m335_m5v_real_canvas_feasibility.json"


def overlap_frac(rect, canvas):
    # rect/canvas: [x, y, w, h]
    ax1, ay1, aw, ah = rect
    bx1, by1, bw, bh = canvas
    ax2, ay2 = ax1 + aw, ay1 + ah
    bx2, by2 = bx1 + bw, by1 + bh
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
    area = aw * ah
    return (iw * ih / area) if area > 0 else 0.0


def main():
    t_all = time.time()
    from client import call
    print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
    canvas = call({"op": "canvas"}, timeout=5)
    truth = call({"op": "truth"}, timeout=5)
    structure = call({"op": "structure"}, timeout=5)
    print("[canvas]", json.dumps(canvas, ensure_ascii=False), flush=True)
    tt = (truth or {}).get("truth", {})
    print("[truth keys]", list(tt.keys()), flush=True)

    canvas_rect = canvas.get("rect")
    # UIA overlap
    qg = M20.find_qgis_window()
    uia_in_canvas = []
    uia_total = 0
    if qg is not None and canvas_rect:
        cands, _ = M244.capture_uia(qg)
        uia_total = len(cands)
        for a in cands:
            r = a.get("rect")
            if not r or len(r) != 4:
                continue
            ov = overlap_frac(r, canvas_rect)
            cx = r[0] + r[2] / 2.0
            cy = r[1] + r[3] / 2.0
            inside_center = (canvas_rect[0] <= cx <= canvas_rect[0] + canvas_rect[2] and
                             canvas_rect[1] <= cy <= canvas_rect[1] + canvas_rect[3])
            if ov > 0.5 or inside_center:
                uia_in_canvas.append({"text": a.get("text"), "control_type": a.get("control_type"),
                                      "rect": r, "overlap_frac": round(ov, 3),
                                      "center_inside_canvas": bool(inside_center)})
    print(f"[uia] total={uia_total} in_canvas={len(uia_in_canvas)}", flush=True)

    # screenshot canvas region read-only
    shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
    H, W = shot.shape[:2]
    pix = None
    if canvas_rect and len(canvas_rect) == 4:
        x, y, w, h = [int(v) for v in canvas_rect]
        x1, y1 = max(0, x), max(0, y)
        x2, y2 = min(W, x + w), min(H, y + h)
        if x2 - x1 > 10 and y2 - y1 > 10:
            crop = shot[y1:y2, x1:x2]
            gray = crop.mean(axis=2)
            # approximate unique colors by quantizing to 5-bit per channel
            q = (crop // 8).astype(np.uint8)
            uniq = len(np.unique(q.reshape(-1, 3), axis=0))
            # most common color share (background proxy)
            vals, counts = np.unique(q.reshape(-1, 3), axis=0, return_counts=True)
            top_share = float(counts.max() / counts.sum())
            pix = {
                "crop_rect": [x1, y1, x2 - x1, y2 - y1],
                "mean_gray": round(float(gray.mean()), 2),
                "std_gray": round(float(gray.std()), 2),
                "quantized_unique_colors": int(uniq),
                "top_color_share": round(top_share, 4),
                "non_top_color_frac": round(1.0 - top_share, 4),
            }
            # non-uniform = std>=5 and non_top>1%
    print("[pixels]", json.dumps(pix, ensure_ascii=False), flush=True)

    # tile geometry
    tiles = {}
    if canvas_rect and len(canvas_rect) == 4:
        w, h = int(canvas_rect[2]), int(canvas_rect[3])
        for name, (nx, ny) in {"2x2": (2, 2), "3x2": (3, 2), "4x3": (4, 3)}.items():
            tw, th = w / nx, h / ny
            tiles[name] = {"cols": nx, "rows": ny, "tile_w": round(tw, 1), "tile_h": round(th, 1),
                           "tile_area_frac_of_canvas": round((tw * th) / (w * h), 4),
                           "tile_area_frac_of_screen": round((tw * th) / (W * H), 4),
                           "tile_scale_vs_canvas_w": round(tw / w, 3)}
        canvas_info = {"rect": canvas_rect, "scale": canvas.get("scale"),
                       "extent": canvas.get("extent"), "class": canvas.get("class")}
    else:
        canvas_info = {"rect": canvas_rect}

    verifier_fields = {
        "canvas_op": [k for k in ("rect", "scale", "extent", "class") if k in canvas],
        "truth_ops": [k for k in ("scale", "extent", "tool", "layers") if k in tt],
        "truth_layer_fields": sorted(tt["layers"][0].keys()) if tt.get("layers") else [],
        "truth_layers_brief": [{k: l.get(k) for k in ("name", "visible", "features", "selected")}
                               for l in tt.get("layers", [])],
        "bridge_has_set_extent": True,
        "bridge_ops_read": ["canvas", "truth", "structure", "windows", "shot", "set_extent", "act", "layer_tree_click", "reset"],
    }

    non_uniform = bool(pix and pix["std_gray"] >= 5 and pix["non_top_color_frac"] > 0.01)
    canvas_valid = bool(canvas_rect and canvas_rect[2] >= 500 and canvas_rect[3] >= 500)
    low_uia = len(uia_in_canvas) <= 2
    has_verifier = bool(verifier_fields["canvas_op"] and ("extent" in verifier_fields["canvas_op"] or "scale" in verifier_fields["canvas_op"]))
    if canvas_valid and non_uniform and low_uia and has_verifier:
        verdict = "go-canvas-task-feasible"
    elif canvas_valid and (non_uniform or low_uia) and (has_verifier or verifier_fields["truth_layer_fields"]):
        verdict = "mixed"
    else:
        verdict = "no-go"

    res = {
        "status": "ok",
        "meta": {"note": "M335 blocking-instrument read-only feasibility probe for M5-V real canvas-drawn task "
                         "+ mechanical verifier on fresh QGIS pid10408; no clicks/input/writes; 0 training/0 "
                         "collection",
                 "seconds": round(time.time() - t_all, 1)},
        "canvas": canvas_info,
        "truth_keys": list(tt.keys()),
        "verifier": verifier_fields,
        "uia_total_candidates": uia_total,
        "uia_in_canvas_count": len(uia_in_canvas),
        "uia_in_canvas_samples": uia_in_canvas[:10],
        "pixels": pix,
        "tiles": tiles,
        "screen": [W, H],
        "criteria": {"canvas_valid": canvas_valid, "non_uniform_rendered": non_uniform,
                     "low_uia_in_canvas": low_uia, "has_mechanical_verifier": has_verifier},
        "verdict": verdict,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", verdict, json.dumps(res["criteria"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
