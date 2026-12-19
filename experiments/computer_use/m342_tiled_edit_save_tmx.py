"""M342: Tiled canvas pixel click edit -> Ctrl+S -> TMX XML verifier calibration.

Prereg: results/paper/M342_PREREG.md
Copies m341_probe.tmx to m342_probe.tmx, launches Tiled, detects colored map bbox from
screenshot, clicks 3 baseline gid=2 cell centers, saves, parses TMX CSV and counts changes.
Terminates only launched Tiled pids. 0 training/0 collection.
"""
import json
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from collections import deque
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import psutil  # noqa: E402
from pywinauto import Desktop  # noqa: E402

OUT = ROOT / "results/computer_use/m342_tiled_edit_save_tmx.json"
TILED = r"C:\Program Files\Tiled\tiled.exe"
ASSET_DIR = ROOT / "artifacts" / "computer_use" / "m5v"
SRC_TMX = ASSET_DIR / "m341_probe.tmx"
WORK_TMX = ASSET_DIR / "m342_probe.tmx"
QGIS_PID = 10408
N = 8


def descendants(pid):
    try:
        return set(c.pid for c in psutil.Process(pid).children(recursive=True))
    except Exception:
        return set()


def parse_tmx_grid(path):
    root = ET.parse(path).getroot()
    layer = root.find("layer")
    data_el = layer.find("data")
    if data_el.get("encoding") == "csv":
        txt = (data_el.text or "").strip()
        vals = [int(float(v)) for v in txt.replace("\n", ",").split(",") if v.strip() != ""]
        grid = [vals[i * N:(i + 1) * N] for i in range(N)]
    else:
        vals = [int(e.get("gid", 0)) for e in data_el.findall("tile")]
        grid = [vals[i * N:(i + 1) * N] for i in range(N)]
    return grid, {"width": root.get("width"), "height": root.get("height"),
                  "tilewidth": root.get("tilewidth"), "tileheight": root.get("tileheight")}


def find_window(pids, timeout=15.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            for w in Desktop(backend="uia").windows(visible_only=True):
                try:
                    if w.element_info.process_id in pids:
                        r = w.rectangle()
                        if r.width() > 300 and r.height() > 200:
                            return (w, w.element_info.process_id, w.window_text() or "",
                                    w.element_info.class_name or "",
                                    [int(r.left), int(r.top), int(r.width()), int(r.height())],
                                    round(time.time() - t0, 2))
                except Exception:
                    continue
        except Exception:
            pass
        time.sleep(0.3)
    return None, None, None, None, None, round(time.time() - t0, 2)


def largest_color_component(shot, cell=4):
    H, W = shot.shape[:2]
    r, g, b = shot[:, :, 0], shot[:, :, 1], shot[:, :, 2]
    mask = ((r > 150) & (g < 110) & (b < 110)) | ((g > 110) & (r < 90) & (b < 130))
    h, w = H // cell, W // cell
    small = mask[:h * cell, :w * cell].reshape(h, cell, w, cell).any(axis=(1, 3))
    visited = np.zeros_like(small, dtype=bool)
    best = {"area_px": 0}
    for y in range(h):
        for x in range(w):
            if not small[y, x] or visited[y, x]:
                continue
            q = deque([(y, x)])
            visited[y, x] = True
            minx = maxx = x
            miny = maxy = y
            cnt = 0
            while q:
                cy, cx = q.popleft()
                cnt += 1
                minx, maxx = min(minx, cx), max(maxx, cx)
                miny, maxy = min(miny, cy), max(maxy, cy)
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and small[ny, nx] and not visited[ny, nx]:
                        visited[ny, nx] = True
                        q.append((ny, nx))
            area_px = cnt * cell * cell
            if area_px > best["area_px"]:
                best = {"area_px": area_px, "bbox_win": [minx * cell, miny * cell,
                                                         (maxx - minx + 1) * cell, (maxy - miny + 1) * cell]}
    return best, int(mask.sum())


def main():
    t_all = time.time()
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC_TMX, WORK_TMX)
    base_grid, meta = parse_tmx_grid(SRC_TMX)
    res = {"status": "ok",
           "meta": {"note": "M342 Tiled canvas click edit -> Ctrl+S -> TMX XML verifier calibration; "
                            "project artifacts test files only; 0 training/0 collection"},
           "meta_tmx": meta, "work_tmx": str(WORK_TMX)}
    before = set(p.pid for p in psutil.process_iter())
    proc = subprocess.Popen([TILED, str(WORK_TMX)], cwd=str(Path(TILED).parent))
    new_pids = {proc.pid} | descendants(proc.pid)
    win = None
    try:
        win, pid, title, cls, rect, launch_s = find_window(new_pids, 15.0)
        if win is None:
            res.update({"verdict": "fail", "error": "no window 15s", "launch_s": launch_s})
            print("[fail] no window", flush=True)
        else:
            new_pids |= descendants(proc.pid)
            try:
                win.set_focus()
            except Exception:
                pass
            time.sleep(2.5)
            shot = np.asarray(pyautogui.screenshot(region=(rect[0], rect[1], rect[2], rect[3])).convert("RGB"),
                              dtype=np.float32)
            comp, mask_px = largest_color_component(shot)
            print("[map detect]", comp, "mask_px", mask_px, flush=True)
            res.update({"launch_s": launch_s, "pid": pid, "title": title[:80], "window_rect": rect,
                        "map_component": comp, "mask_px": mask_px})
            bbox_ok = comp.get("area_px", 0) >= 5000
            clicks = []
            if bbox_ok:
                bx, by, bw, bh = comp["bbox_win"]
                target_cells = [(1, 0), (3, 0), (0, 1)]
                for gx, gy in target_cells:
                    sx = rect[0] + bx + int((gx + 0.5) * bw / N)
                    sy = rect[1] + by + int((gy + 0.5) * bh / N)
                    pyautogui.click(sx, sy)
                    clicks.append({"cell": [gx, gy], "screen_xy": [sx, sy], "base_gid": base_grid[gy][gx]})
                    time.sleep(0.3)
                pyautogui.hotkey("ctrl", "s")
                time.sleep(1.2)
            res["clicks"] = clicks
            after_grid = None
            changed = []
            parse_ok = False
            try:
                after_grid, _ = parse_tmx_grid(WORK_TMX)
                parse_ok = True
                for y in range(N):
                    for x in range(N):
                        if after_grid[y][x] != base_grid[y][x]:
                            changed.append({"cell": [x, y], "before": base_grid[y][x], "after": after_grid[y][x]})
            except Exception as e:
                res["parse_error"] = f"{type(e).__name__}: {e}"
            res["parse_ok"] = parse_ok
            res["changed_cells_count"] = len(changed)
            res["changed_cells"] = changed[:20]
            if not bbox_ok or not parse_ok:
                verdict = "fail"
            elif len(changed) >= 1:
                verdict = "calibration-ok"
            else:
                verdict = "partial"
            res["verdict"] = verdict
            print("[changed]", len(changed), changed[:8], "verdict", verdict, flush=True)
    except Exception as e:
        res.update({"verdict": "fail", "error": f"{type(e).__name__}: {e}"})
        print("[error]", res["error"], flush=True)
    finally:
        new_pids = (new_pids | descendants(proc.pid)) if proc is not None else set()
        new_pids.discard(QGIS_PID)
        if win is not None:
            try:
                win.close()
                time.sleep(1.5)
            except Exception:
                pass
        for action in ("terminate", "kill"):
            for pid in list(new_pids):
                try:
                    p = psutil.Process(pid)
                    if p.is_running():
                        getattr(p, action)()
                except Exception:
                    pass
            time.sleep(0.5)
        remaining = [pid for pid in new_pids if psutil.pid_exists(pid)]
        res["remaining_pids"] = remaining
        res["seconds"] = round(time.time() - t_all, 1)
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[cleanup]", remaining, flush=True)
        print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
