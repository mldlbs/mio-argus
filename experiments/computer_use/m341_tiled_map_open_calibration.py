"""M341: Tiled open minimal TMX map -> window/render/UIA calibration -> safe close.

Prereg: results/paper/M341_PREREG.md
Generates artifacts/computer_use/m5v/m341_probe_tiles.png + m341_probe.tmx (8x8 grid),
launches Tiled with the TMX, waits 2.5s after focus, records window/render/UIA stats,
closes/terminates only launched Tiled pid. 0 training/0 collection.
"""
import json
import os
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import psutil  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from pywinauto import Desktop  # noqa: E402

OUT = ROOT / "results/computer_use/m341_tiled_map_open_calibration.json"
TILED = r"C:\Program Files\Tiled\tiled.exe"
ASSET_DIR = ROOT / "artifacts" / "computer_use" / "m5v"
QGIS_PID = 10408


def descendants(pid):
    try:
        return set(c.pid for c in psutil.Process(pid).children(recursive=True))
    except Exception:
        return set()


def make_probe_assets():
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    png = ASSET_DIR / "m341_probe_tiles.png"
    tmx = ASSET_DIR / "m341_probe.tmx"
    img = Image.new("RGB", (64, 32), (30, 80, 160))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 31, 31], fill=(190, 60, 50), outline=(255, 255, 255))
    d.rectangle([6, 6, 25, 25], fill=(240, 200, 80))
    d.rectangle([32, 0, 63, 31], fill=(40, 150, 80), outline=(255, 255, 255))
    d.ellipse([38, 4, 57, 23], fill=(230, 240, 250))
    img.save(png)
    rows = []
    for y in range(8):
        row = []
        for x in range(8):
            row.append("1" if (x + y) % 2 == 0 else "2")
        rows.append(",".join(row))
    csv = "\n".join(rows)
    tmx.write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<map version="1.10" tiledversion="1.12.2" orientation="orthogonal" renderorder="right-down" width="8" height="8" tilewidth="32" tileheight="32" infinite="0" nextlayerid="2" nextobjectid="1">
 <tileset firstgid="1" name="m341_probe_tiles" tilewidth="32" tileheight="32" tilecount="2" columns="2">
  <image source="m341_probe_tiles.png" width="64" height="32"/>
 </tileset>
 <layer id="1" name="ground" width="8" height="8">
  <data encoding="csv">
{csv}
</data>
 </layer>
</map>
''', encoding="utf-8")
    root = ET.parse(tmx).getroot()
    parsed = {"tag": root.tag, "width": root.get("width"), "height": root.get("height"),
              "layer": root.find("layer").get("name"), "png_exists": png.exists()}
    return str(png), str(tmx), parsed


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


def walk_named(win, max_level=2, budget=4.0):
    t0 = time.time()
    named = []
    total = 0
    stack = [(win, 0)]
    while stack and (time.time() - t0) < budget:
        node, depth = stack.pop(0)
        try:
            kids = node.children()
        except Exception:
            kids = []
        total += len(kids)
        for k in kids:
            if (time.time() - t0) > budget:
                break
            try:
                t = (k.window_text() or "").strip()
                ct = k.element_info.control_type or ""
            except Exception:
                t, ct = "", ""
            if t:
                named.append({"text": t[:40], "control_type": ct, "depth": depth + 1})
            if depth + 1 < max_level and len(named) < 80:
                stack.append((k, depth + 1))
    return len(named), named[:20], total


def main():
    t_all = time.time()
    png, tmx, parsed = make_probe_assets()
    print("[assets]", parsed, flush=True)
    res = {"status": "ok", "meta": {"note": "M341 Tiled open minimal TMX map -> render/UIA calibration -> close; "
                                              "0 training/0 collection"},
           "assets": {"tileset_png": png, "tmx": tmx, "parsed": parsed}}
    before = set(p.pid for p in psutil.process_iter())
    proc = subprocess.Popen([TILED, tmx], cwd=str(Path(TILED).parent))
    new_pids = {proc.pid} | descendants(proc.pid)
    w = None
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
            gray = shot.mean(axis=2)
            q = (shot // 8).astype(np.uint8)
            uniq = len(np.unique(q.reshape(-1, 3), axis=0))
            render = {"mean_gray": round(float(gray.mean()), 2), "std_gray": round(float(gray.std()), 2),
                      "quantized_unique_colors": int(uniq)}
            n_named, samples, total_kids = walk_named(win)
            render_ok = bool(render["std_gray"] >= 5 and uniq > 20)
            verdict = "render-ok" if render_ok else "partial"
            res.update({"launch_s": launch_s, "pid": pid, "title": title[:80], "class_name": cls[:80],
                        "rect": rect, "render": render, "uia_named_2level": n_named,
                        "uia_named_samples": samples, "uia_direct_child_total": total_kids,
                        "verdict": verdict})
            print("[render]", render, "uia_named", n_named, "title", repr(title), "rect", rect, flush=True)
            print("[verdict]", verdict, flush=True)
    except Exception as e:
        res.update({"verdict": "fail", "error": f"{type(e).__name__}: {e}"})
        print("[error]", res["error"], flush=True)
    finally:
        new_pids = (new_pids | descendants(proc.pid)) if proc is not None else set()
        new_pids.discard(QGIS_PID)
        if res.get("verdict") in ("render-ok", "partial"):
            try:
                win.close()
                time.sleep(2.0)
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
