"""M340: retry Pinta canvas drag draw -> pixel diff -> Ctrl+Z undo calibration with timing fix.

Prereg: results/paper/M340_PREREG.md
Same as M339 but focus -> wait 2.5s -> verify baseline render std>=5 (else re-focus +1.5s,
max 2 attempts); draw wait 0.8s; undo wait 0.8s. 0 training/0 collection.
"""
import json
import os
import subprocess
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
import psutil  # noqa: E402
from pywinauto import Desktop  # noqa: E402

OUT = ROOT / "results/computer_use/m340_pinta_canvas_calibration_retry.json"
PINTA = os.path.expandvars(r"%LOCALAPPDATA%\Programs\Pinta\bin\Pinta.exe")
QGIS_PID = 10408


def descendants(pid):
    try:
        return set(c.pid for c in psutil.Process(pid).children(recursive=True))
    except Exception:
        return set()


def find_window(pids, timeout=15.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            for w in Desktop(backend="uia").windows(visible_only=True):
                try:
                    if w.element_info.process_id in pids:
                        r = w.rectangle()
                        if r.width() > 300 and r.height() > 200:
                            title = w.window_text() or ""
                            if "Pinta" in title or "pinta" in (w.element_info.class_name or "").lower() or title:
                                return w, w.element_info.process_id, title, w.element_info.class_name or "", [
                                    int(r.left), int(r.top), int(r.width()), int(r.height())], round(time.time() - t0, 2)
                except Exception:
                    continue
        except Exception:
            pass
        time.sleep(0.3)
    return None, None, None, None, None, round(time.time() - t0, 2)


def grab(rect):
    x, y, w, h = rect
    return np.asarray(pyautogui.screenshot(region=(x, y, w, h)).convert("RGB"), dtype=np.float32)


def diff_stats(a, b):
    d = np.abs(a - b).max(axis=2)
    return {"mean_abs": round(float(np.abs(a - b).mean()), 4),
            "changed_gt30": int((d > 30).sum()),
            "changed_gt10": int((d > 10).sum()),
            "max_diff": round(float(d.max()), 1)}


def main():
    t_all = time.time()
    res = {"status": "ok", "meta": {"note": "M340 Pinta empty-document canvas drag draw + pixel diff + Ctrl+Z "
                                              "undo calibration retry with 2.5s settle/render check; "
                                              "0 training/0 collection", "exe": PINTA}}
    if not os.path.exists(PINTA):
        res.update({"verdict": "fail", "error": "pinta exe missing"})
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[fail] pinta exe missing")
        return
    before = set(p.pid for p in psutil.process_iter())
    proc = subprocess.Popen([PINTA], cwd=str(Path(PINTA).parent))
    new_pids = {proc.pid} | descendants(proc.pid)
    try:
        win, pid, title, cls, rect, launch_s = find_window(new_pids, 15.0)
        if win is None:
            res.update({"verdict": "fail", "error": "no window 15s", "launch_s": launch_s})
        else:
            new_pids |= descendants(proc.pid)
            try:
                win.set_focus()
            except Exception:
                pass
            time.sleep(2.5)
            base = grab(rect)
            bk = 0
            while bk < 2 and float(base.mean(axis=2).std()) < 5.0:
                bk += 1
                try:
                    win.set_focus()
                except Exception:
                    pass
                time.sleep(1.5)
                base = grab(rect)
            gray = base.mean(axis=2)
            q = (base // 8).astype(np.uint8)
            uniq = len(np.unique(q.reshape(-1, 3), axis=0))
            render = {"mean_gray": round(float(gray.mean()), 2), "std_gray": round(float(gray.std()), 2),
                      "quantized_unique_colors": int(uniq), "rect": rect}
            cx = rect[0] + rect[2] // 2
            cy = rect[1] + rect[3] // 2
            x0, x1 = cx - 90, cx + 90
            pyautogui.moveTo(x0, cy, duration=0.05)
            time.sleep(0.1)
            pyautogui.mouseDown()
            pyautogui.moveTo(x1, cy, duration=0.3)
            pyautogui.mouseUp()
            time.sleep(0.8)
            after = grab(rect)
            draw_diff = diff_stats(after, base)
            pyautogui.hotkey("ctrl", "z")
            time.sleep(0.8)
            undo = grab(rect)
            undo_diff = diff_stats(undo, base)
            undo_vs_after = diff_stats(undo, after)
            # interior center strip stats
            strip = (slice(max(0, rect[3] // 2 - 60), min(rect[3], rect[3] // 2 + 60)), slice(0, rect[2]))
            def strip_diff(a, b):
                return {"mean_abs": round(float(np.abs(a[strip] - b[strip]).mean()), 4),
                        "changed_gt30": int((np.abs(a[strip] - b[strip]).max(axis=2) > 30).sum())}
            ok_render = render["std_gray"] >= 5
            draw_ok = draw_diff["changed_gt30"] > 100
            undo_ok = undo_diff["changed_gt30"] <= 20 or (draw_diff["changed_gt30"] > 0 and undo_diff["changed_gt30"] <= 0.05 * draw_diff["changed_gt30"])
            if ok_render and draw_ok and undo_ok:
                verdict = "calibration-ok"
            elif ok_render and draw_ok:
                verdict = "partial"
            else:
                verdict = "fail"
            res.update({
                "launch_s": launch_s, "pid": pid, "title": title, "class_name": cls,
                "baseline_retries": bk,
                "render": render,
                "stroke": {"from": [x0, cy], "to": [x1, cy]},
                "draw_diff": draw_diff, "undo_diff_vs_base": undo_diff,
                "undo_diff_vs_after": undo_vs_after,
                "strip_draw_diff": strip_diff(after, base),
                "strip_undo_diff": strip_diff(undo, base),
                "checks": {"render_ok": ok_render, "draw_changed_gt100": draw_ok, "undo_restored": undo_ok},
                "verdict": verdict,
            })
            print("[render]", render, flush=True)
            print("[draw_diff]", draw_diff, flush=True)
            print("[undo_diff]", undo_diff, flush=True)
            print("[verdict]", verdict, res["checks"], flush=True)
    except Exception as e:
        res.update({"verdict": "fail", "error": f"{type(e).__name__}: {e}"})
        print("[error]", res["error"], flush=True)
    finally:
        new_pids = (new_pids | descendants(proc.pid)) if proc is not None else set()
        new_pids.discard(QGIS_PID)
        for action in ("terminate", "kill"):
            for pid in list(new_pids):
                try:
                    p = psutil.Process(pid)
                    if p.is_running():
                        getattr(p, action)()
                except Exception:
                    pass
            time.sleep(0.6)
        remaining = [pid for pid in new_pids if psutil.pid_exists(pid)]
        res["remaining_pids"] = remaining
        res["seconds"] = round(time.time() - t_all, 1)
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[cleanup] remaining", remaining, flush=True)
        print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
