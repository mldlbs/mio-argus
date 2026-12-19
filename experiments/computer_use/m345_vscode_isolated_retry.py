"""M345: retry VS Code isolated Electron pixel click/type -> Ctrl+S -> scratch file verification with focus fix.

Prereg: results/paper/M345_PREREG.md
Wait 4s (if render std<5 wait 2s more), click window 35%/45%, Ctrl+1 focus editor,
Ctrl+End, type newline+M5V_OK, Ctrl+S, verify scratch file contains token. 0 training/0 collection.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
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
import win32gui  # noqa: E402
import win32process  # noqa: E402

OUT = ROOT / "results/computer_use/m345_vscode_isolated_retry.json"
QGIS_PID = 10408
ASSET_DIR = ROOT / "artifacts" / "computer_use" / "m5v"
SCRATCH = ASSET_DIR / "vscode_scratch"
NOTE = SCRATCH / "m345_note.txt"
TOKEN = "M5V_OK"


def descendants(pid):
    try:
        return set(c.pid for c in psutil.Process(pid).children(recursive=True))
    except Exception:
        return set()


def find_window(pids, timeout=20.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        found = []

        def cb(hwnd, extra):
            try:
                if not win32gui.IsWindowVisible(hwnd):
                    return True
                _, wpid = win32process.GetWindowThreadProcessId(hwnd)
                if wpid not in pids:
                    return True
                r = win32gui.GetWindowRect(hwnd)
                w, h = r[2] - r[0], r[3] - r[1]
                if w < 400 or h < 300:
                    return True
                found.append((w * h, hwnd, wpid, win32gui.GetWindowText(hwnd) or "",
                              win32gui.GetClassName(hwnd) or "",
                              [int(r[0]), int(r[1]), int(w), int(h)]))
            except Exception:
                pass
            return True

        try:
            win32gui.EnumWindows(cb, None)
        except Exception:
            found = []
        if found:
            found.sort(reverse=True)
            _, hwnd, wpid, title, cls, rect = found[0]
            return hwnd, wpid, title, cls, rect, round(time.time() - t0, 2)
        time.sleep(0.3)
    return None, None, None, None, None, round(time.time() - t0, 2)


def main():
    t_all = time.time()
    code = None
    for c in [os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
              r"C:\Program Files\Microsoft VS Code\Code.exe"]:
        if os.path.exists(c):
            code = c
            break
    res = {"status": "ok", "meta": {"note": "M345 VS Code isolated Electron pixel click/type -> Ctrl+S -> "
                                              "scratch file verifier calibration; 0 training/0 collection"},
           "exe": code, "note_path": str(NOTE)}
    if not code:
        res["verdict"] = "fail"
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[fail] Code.exe missing")
        return
    SCRATCH.mkdir(parents=True, exist_ok=True)
    baseline = "seed: M5V_BASE\n"
    NOTE.write_text(baseline, encoding="utf-8")
    tmp = Path(tempfile.gettempdir()) / "m345_vscode_profile"
    tmpext = Path(tempfile.gettempdir()) / "m345_vscode_ext"
    for d in (tmp, tmpext):
        if d.exists():
            shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen([code, "--user-data-dir", str(tmp), "--extensions-dir", str(tmpext),
                             "--new-window", str(NOTE)], cwd=str(Path(code).parent))
    new_pids = {proc.pid} | descendants(proc.pid)
    hwnd = None
    try:
        hwnd, wpid, title, cls, rect, launch_s = find_window(new_pids, 20.0)
        new_pids |= descendants(proc.pid)
        if hwnd is None:
            res.update({"verdict": "fail", "error": "no window 20s", "launch_s": launch_s})
            print("[fail] no window")
        else:
            try:
                win32gui.SetForegroundWindow(hwnd)
            except Exception:
                pass
            time.sleep(4.0)
            shot = np.asarray(pyautogui.screenshot(region=(max(0, rect[0]), max(0, rect[1]),
                                                           min(rect[2], 2560 - max(0, rect[0])),
                                                           min(rect[3], 1440 - max(0, rect[1])))).convert("RGB"),
                              dtype=np.float32)
            gray = shot.mean(axis=2)
            q = (shot // 8).astype(np.uint8)
            uniq = len(np.unique(q.reshape(-1, 3), axis=0))
            render = {"mean_gray": round(float(gray.mean()), 2), "std_gray": round(float(gray.std()), 2),
                      "quantized_unique_colors": int(uniq)}
            extra_wait = False
            if render["std_gray"] < 5:
                extra_wait = True
                time.sleep(2.0)
                shot = np.asarray(pyautogui.screenshot(region=(max(0, rect[0]), max(0, rect[1]),
                                                               min(rect[2], 2560 - max(0, rect[0])),
                                                               min(rect[3], 1440 - max(0, rect[1])))).convert("RGB"),
                                  dtype=np.float32)
                gray = shot.mean(axis=2)
                q = (shot // 8).astype(np.uint8)
                uniq = len(np.unique(q.reshape(-1, 3), axis=0))
                render = {"mean_gray": round(float(gray.mean()), 2), "std_gray": round(float(gray.std()), 2),
                          "quantized_unique_colors": int(uniq)}
            cx = rect[0] + int(rect[2] * 0.35)
            cy = rect[1] + int(rect[3] * 0.45)
            pyautogui.click(cx, cy)
            time.sleep(0.4)
            pyautogui.hotkey("ctrl", "1")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "end")
            time.sleep(0.2)
            pyautogui.write("\n" + TOKEN, interval=0.06)
            time.sleep(0.6)
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.5)
            after_txt = NOTE.read_text(encoding="utf-8", errors="replace") if NOTE.exists() else ""
            has_token = TOKEN in after_txt
            changed = after_txt != baseline
            render_ok = render["std_gray"] >= 5
            if render_ok and has_token and changed:
                verdict = "calibration-ok"
            elif render_ok:
                verdict = "partial"
            else:
                verdict = "fail"
            res.update({
                "launch_s": launch_s, "pid": wpid, "title": title[:80], "class_name": cls[:80],
                "rect": rect, "render": render, "extra_wait": extra_wait, "click_xy": [cx, cy],
                "file_before_len": len(baseline), "file_after_len": len(after_txt),
                "file_contains_token": has_token, "file_changed": changed,
                "file_after_sample": after_txt[:200],
                "checks": {"render_ok": render_ok, "file_has_token": has_token, "file_changed": changed},
                "verdict": verdict,
            })
            print("[render]", render, "[click]", [cx, cy], flush=True)
            print("[file]", {"contains": has_token, "changed": changed, "after_sample": repr(after_txt[:160])},
                  flush=True)
            print("[verdict]", verdict, flush=True)
    except Exception as e:
        res.update({"verdict": "fail", "error": f"{type(e).__name__}: {e}"})
        print("[error]", res["error"], flush=True)
    finally:
        try:
            new_pids = (new_pids | {proc.pid} | descendants(proc.pid)) - {QGIS_PID}
        except Exception:
            pass
        new_pids.discard(QGIS_PID)
        if hwnd:
            try:
                win32gui.PostMessage(hwnd, 0x0010, 0, 0)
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
        remaining = [pid for pid in new_pids if pid != QGIS_PID and psutil.pid_exists(pid)]
        res["remaining_pids"] = remaining
        res["seconds"] = round(time.time() - t_all, 1)
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[cleanup]", remaining, flush=True)
        print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
