"""M676: non-canvas general GUI screenshot-only path - harvest multi-app screenshots with
UIA auto-labeled control boxes (safe static/menu/dialog states), build grounding dataset
manifest, and evaluate local Qwen3-VL-8B-Instruct 4-bit zero-shot click grounding baseline.
0 training. Prereg: results/paper/M676_PREREG.md.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import tkinter  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402

OUT = ROOT / "results/computer_use/m676_grounding_dataset.json"
SCREENS = ROOT / "artifacts/computer_use/m5v/noncanvas_ground/m676_screens"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672"
W, H = 2560, 1440


def screen_shot(path, quality=None):
    img = pyautogui.screenshot().convert("RGB")
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    return img.size


def annotate_windows(app, state, windows):
    anns = []
    for tag, h in windows:
        if h is None:
            continue
        try:
            cands, _, _ = M247.capture_uia(M.wrap(h))
        except Exception:
            continue
        for c in cands:
            t = (c.get("text") or "").strip()
            if not t or not bool(c.get("enabled", True)):
                continue
            r = c.get("rect") or [0, 0, 0, 0]
            x, y, w, hh = [int(v) for v in r]
            if w < 4 or hh < 4 or x < -2 or y < -2 or x + w > W + 2 or y + hh > H + 2:
                continue
            x0, y0 = max(0, x), max(0, y)
            x1, y1 = min(W, x + w), min(H, y + hh)
            if x1 <= x0 or y1 <= y0:
                continue
            anns.append({"app": app, "state": state, "window": tag, "text": t,
                         "role": c.get("control_type") or c.get("cls") or "",
                         "rect": [x0, y0, x1 - x0, y1 - y0], "enabled": True})
    seen = set()
    out = []
    for a in anns:
        k = (a["text"], a["role"], tuple(a["rect"]))
        if k in seen:
            continue
        seen.add(k)
        out.append(a)
    return out


def add_state(states, app, name, windows, extra=None):
    fname = f"{app}_{name}.png"
    path = SCREENS / fname
    size = screen_shot(path)
    anns = annotate_windows(app, name, windows)
    rec = {"app": app, "state": name, "screenshot": str(path.relative_to(ROOT)).replace("\\", "/"),
           "size": list(size), "n_controls": len(anns), "annotations": anns}
    if extra:
        rec.update(extra)
    states.append(rec)
    print(f"[state] {app}/{name}: controls={len(anns)}", flush=True)
    return rec


def clip_set(s):
    r = tkinter.Tk()
    r.withdraw()
    r.clipboard_clear()
    r.clipboard_append(s)
    r.update()
    r.destroy()


def ensure_fg(h):
    try:
        M.wrap(h).set_focus()
    except Exception:
        pass
    try:
        win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
    except Exception:
        pass
    time.sleep(0.8)
    return win32gui.GetForegroundWindow() == h


def click_rect(rect):
    x, y, w, h = rect
    pyautogui.click(x + w // 2, y + h // 2)


def collect_notepadpp(states):
    proc = None
    try:
        proc = subprocess.Popen([str(M.APPS["notepadpp"]), "-multiInst", "-nosession"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)
        if hwnd is None:
            return
        h = hwnd[0]
        fg = ensure_fg(h)
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        add_state(states, "notepadpp", "main", [("main", h)], {"foreground_ok": fg})
        if not fg:
            return
        f = M.find_cand(c0, ["File", "文件"], {"MenuItem"})
        if f:
            click_rect(f["rect"])
            time.sleep(0.8)
            c1, _, _ = M247.capture_uia(win)
            add_state(states, "notepadpp", "file_menu", [("main", h)])
            pyautogui.press("esc")
            time.sleep(0.5)
        # native Open dialog via Ctrl+O
        pyautogui.hotkey("ctrl", "o")
        dlg = None
        t0 = time.time()
        while time.time() - t0 < 6:
            for dh, dt, dc in M.enum_visible():
                if dc == "#32770" and (("Open" in (dt or "")) or ("打开" in (dt or ""))):
                    dlg = dh
                    break
            if dlg:
                break
            time.sleep(0.25)
        if dlg:
            time.sleep(0.5)
            add_state(states, "notepadpp", "open_dialog", [("dialog", dlg)])
            pyautogui.press("esc")
            time.sleep(0.6)
    except Exception as e:
        print("[npp err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)
        try:
            pyautogui.press("esc")
        except Exception:
            pass


def collect_vlc(states):
    proc = None
    try:
        proc = subprocess.Popen([str(M.APPS["vlc"]), "--no-video", "--no-playlist-autostart"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=20)
        if hwnd is None:
            return
        h = hwnd[0]
        fg = ensure_fg(h)
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        add_state(states, "vlc", "main", [("main", h)], {"foreground_ok": fg})
        if not fg:
            return
        t_c = M.find_cand(c0, ["工具", "Tools"], {"MenuItem"})
        if t_c:
            click_rect(t_c["rect"])
            time.sleep(0.8)
            wins = [("main", h)]
            for oh, ot, oc in M.hwnds_for(proc.pid):
                if oh != h and ("Popup" in (oc or "") or (ot or "").strip()):
                    wins.append(("popup", oh))
            add_state(states, "vlc", "tools_menu", wins)
            # click preferences item in popup
            pref_c = None
            for tag, hh in wins:
                try:
                    cc, _, _ = M247.capture_uia(M.wrap(hh))
                except Exception:
                    continue
                pc = M.find_cand(cc, ["偏好设置", "首选项", "Preferences"], {"MenuItem"})
                if pc:
                    pref_c = pc
                    break
            if pref_c:
                click_rect(pref_c["rect"])
                time.sleep(1.2)
                pref_h = None
                for ph, pt, pc2 in M.hwnds_for(proc.pid):
                    if ph != h and any(k in (pt or "") for k in ("首选项", "偏好设置", "Preferences")):
                        pref_h = ph
                        break
                if pref_h:
                    add_state(states, "vlc", "preferences_dialog", [("dialog", pref_h)])
                    dc, _, _ = M247.capture_uia(M.wrap(pref_h))
                    cancel = M.find_cand(dc, ["取消", "Cancel"], {"Button"})
                    if cancel:
                        click_rect(cancel["rect"])
                    else:
                        pyautogui.press("esc")
                    time.sleep(0.8)
            else:
                pyautogui.press("esc")
                time.sleep(0.4)
        # Ctrl+O native dialog
        pyautogui.hotkey("ctrl", "o")
        dlg = None
        t0 = time.time()
        while time.time() - t0 < 6:
            for dh, dt, dc in M.enum_visible():
                if dc == "#32770":
                    dlg = dh
                    break
            if dlg:
                break
            time.sleep(0.25)
        if dlg:
            time.sleep(0.5)
            add_state(states, "vlc", "open_dialog", [("dialog", dlg)])
            pyautogui.press("esc")
            time.sleep(0.6)
    except Exception as e:
        print("[vlc err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)
        try:
            pyautogui.press("esc")
        except Exception:
            pass


def collect_libreoffice(states, mode="writer"):
    proc = None
    prof = Path(tempfile.mkdtemp(prefix=f"m676_lo_{mode}_"))
    try:
        uri = "file:///" + str(prof).replace("\\", "/")
        proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}",
                                 f"--{mode}", "--norestore", "--nologo"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=30)
        if hwnd is None:
            return
        h = hwnd[0]
        fg = ensure_fg(h)
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        app = "libreoffice_writer" if mode == "writer" else "libreoffice_calc"
        add_state(states, app, "main", [("main", h)], {"foreground_ok": fg})
        if mode == "writer" and fg:
            f = M.find_cand(c0, ["文件(F)", "文件", "File"], {"MenuItem"})
            if f:
                click_rect(f["rect"])
                time.sleep(1.0)
                c1, _, _ = M247.capture_uia(win)
                add_state(states, app, "file_menu", [("main", h)])
                item = M.find_cand(c1, ["另存为", "另存为...", "Save As"], {"MenuItem"})
                if item:
                    click_rect(item["rect"])
                    time.sleep(1.8)
                    dlg = None
                    t0 = time.time()
                    while time.time() - t0 < 5:
                        for dh, dt, dc in M.enum_visible():
                            if dc == "#32770" and (("另存为" in (dt or "")) or ("Save As" in (dt or ""))):
                                dlg = dh
                                break
                        if dlg:
                            break
                        time.sleep(0.25)
                    if dlg:
                        add_state(states, app, "saveas_dialog", [("dialog", dlg)])
                        dc, _, _ = M247.capture_uia(M.wrap(dlg))
                        cancel = M.find_cand(dc, ["取消", "Cancel"], {"Button"})
                        if cancel:
                            click_rect(cancel["rect"])
                        time.sleep(0.8)
                else:
                    pyautogui.press("esc")
    except Exception as e:
        print(f"[lo {mode} err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid, marker=str(prof))
        shutil.rmtree(prof, ignore_errors=True)
        try:
            pyautogui.press("esc")
        except Exception:
            pass


def collect_sumatra(states):
    proc = None
    try:
        pdf = SCRATCH / "m673_2page.pdf"
        if not pdf.exists():
            from m673_noncanvas_office_browser import make_pdf_pages
            pdf.write_bytes(make_pdf_pages(2))
        proc = subprocess.Popen([str(M.APPS["sumatrapdf"]), str(pdf)])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SUMATRA_PDF_FRAME"}, timeout=20)
        if hwnd is None:
            return
        h = hwnd[0]
        fg = ensure_fg(h)
        add_state(states, "sumatrapdf", "main", [("main", h)], {"foreground_ok": fg})
        if fg:
            pyautogui.hotkey("ctrl", "o")
            dlg = None
            t0 = time.time()
            while time.time() - t0 < 6:
                for dh, dt, dc in M.enum_visible():
                    if dc == "#32770":
                        dlg = dh
                        break
                if dlg:
                    break
                time.sleep(0.25)
            if dlg:
                time.sleep(0.5)
                add_state(states, "sumatrapdf", "open_dialog", [("dialog", dlg)])
                pyautogui.press("esc")
                time.sleep(0.5)
    except Exception as e:
        print("[sumatra err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def collect_explorer(states):
    EXP = SCRATCH / "m675_explorer"
    h_new = None
    try:
        before = {h for h, _, c in M.enum_visible() if c == "CabinetWClass"}
        subprocess.Popen(["explorer.exe", str(EXP)])
        t0 = time.time()
        while time.time() - t0 < 15:
            for h, t, c in M.enum_visible():
                if c == "CabinetWClass" and h not in before:
                    h_new = h
                    break
            if h_new:
                break
            time.sleep(0.4)
        if h_new:
            fg = ensure_fg(h_new)
            add_state(states, "explorer", "main", [("main", h_new)], {"foreground_ok": fg})
    except Exception as e:
        print("[explorer err]", repr(e), flush=True)
    finally:
        if h_new is not None:
            try:
                win32gui.PostMessage(h_new, win32con.WM_CLOSE, 0, 0)
            except Exception:
                pass


def qwen_baseline(states, n_queries=40):
    import os
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import torch
    from PIL import Image
    from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration
    snap = str(list((Path(os.environ["USERPROFILE"]) / ".cache/huggingface/hub/models--Qwen--Qwen3-VL-8B-Instruct/snapshots").iterdir())[0])
    t0 = time.time()
    proc = AutoProcessor.from_pretrained(snap, local_files_only=True)
    qbc = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
    model = Qwen3VLForConditionalGeneration.from_pretrained(snap, local_files_only=True,
                                                           quantization_config=qbc, device_map="cuda").eval()
    load_s = round(time.time() - t0, 1)
    # build candidates: each state with >=3 annotations, sample up to 4 per state deterministic
    rng = np.random.RandomState(0)
    items = []
    for s in states:
        anns = s["annotations"]
        if len(anns) < 3:
            continue
        k = min(4, len(anns))
        idx = sorted(rng.choice(len(anns), size=k, replace=False).tolist())
        for i in idx:
            a = anns[i]
            items.append({"app": s["app"], "state": s["state"], "screenshot": s["screenshot"],
                          "text": a["text"], "role": a["role"], "rect": a["rect"]})
    if len(items) > n_queries:
        sel = sorted(rng.choice(len(items), size=n_queries, replace=False).tolist())
        items = [items[i] for i in sel]
    rows = []
    cache = {}
    QW, QH = 800, 450  # downscale input; predicted coords rescaled back to 2560x1440 for GT hit test
    sx, sy = W / QW, H / QH
    for qi, it in enumerate(items):
        rel = it["screenshot"]
        if rel not in cache:
            cache[rel] = Image.open(ROOT / rel).convert("RGB").resize((QW, QH), Image.BILINEAR)
        img = cache[rel]
        role_word = (it["role"] or "control").lower()
        prompt = (f"Click the '{it['text']}' {role_word}. The screenshot is {QW}x{QH} pixels. "
                  "Reply with only the pixel coordinates x,y.")
        messages = [{"role": "user", "content": [{"type": "image", "image": img},
                                                 {"type": "text", "text": prompt}]}]
        text = proc.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = proc(text=[text], images=[img], return_tensors="pt").to("cuda")
        t1 = time.time()
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=12, do_sample=False)
        gen = proc.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        nums = re.findall(r"-?\d+", gen)
        xy = None
        if len(nums) >= 2:
            try:
                xy = [int(nums[0]), int(nums[1])]
            except Exception:
                xy = None
        xy_orig = None if xy is None else [round(xy[0] * sx, 1), round(xy[1] * sy, 1)]
        rx, ry, rw, rh = it["rect"]
        hit = bool(xy_orig is not None and rx <= xy_orig[0] <= rx + rw and ry <= xy_orig[1] <= ry + rh)
        rows.append({**it, "prompt": prompt, "raw": gen.strip()[:80], "xy": xy, "xy_orig": xy_orig,
                     "hit": hit, "gen_seconds": round(time.time() - t1, 2)})
        if qi < 3 or (qi + 1) % 10 == 0 or qi + 1 == len(items):
            print(f"[qwen {qi+1}/{len(items)}] hit={hit} xy={xy} raw={gen.strip()[:40]!r} "
                  f"t={round(time.time()-t1,2)}s", flush=True)
    n = len(rows)
    hits = sum(1 for r in rows if r["hit"])
    per_app = {}
    for app in sorted({r["app"] for r in rows}):
        sub = [r for r in rows if r["app"] == app]
        per_app[app] = {"n": len(sub), "hit": sum(1 for r in sub if r["hit"])}
    return {
        "model": "Qwen3-VL-8B-Instruct 4-bit NF4 local cache (8B, not 10^10)",
        "load_seconds": load_s, "n": n, "hit_n": hits, "hit_rate": round(hits / max(1, n), 4),
        "input_resize": [QW, QH], "coord_scale_to_screen": [sx, sy],
        "parse_fail_n": sum(1 for r in rows if r["xy"] is None),
        "gen_seconds_median": None if not rows else round(float(np.median([r["gen_seconds"] for r in rows])), 2),
        "per_app": per_app, "rows": rows,
    }


def main():
    t_all = time.time()
    SCREENS.mkdir(parents=True, exist_ok=True)
    states = []
    collect_notepadpp(states)
    collect_vlc(states)
    collect_libreoffice(states, "writer")
    collect_libreoffice(states, "calc")
    collect_sumatra(states)
    collect_explorer(states)

    all_anns = [(s["app"], s["state"], a) for s in states for a in s["annotations"]]
    role_counter = Counter(a["role"] for _, _, a in all_anns)
    app_counter = Counter(s["app"] for s in states)
    ann_by_app = Counter(app for app, _, _ in all_anns)
    holdout_apps = {"sumatrapdf", "explorer"}
    stats = {
        "n_screenshots": len(states), "n_annotations": len(all_anns),
        "screenshots_by_app": dict(app_counter), "annotations_by_app": dict(ann_by_app),
        "roles_top": dict(role_counter.most_common(20)),
        "holdout_apps": sorted(holdout_apps),
        "train_apps": sorted({s["app"] for s in states} - holdout_apps),
        "n_holdout_annotations": sum(1 for app, _, _ in all_anns if app in holdout_apps),
    }
    print("[dataset]", json.dumps(stats, ensure_ascii=False), flush=True)
    baseline = qwen_baseline(states, 40)
    print("[qwen]", {k: baseline[k] for k in ("n", "hit_n", "hit_rate", "parse_fail_n", "gen_seconds_median")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M676 non-canvas screenshot-only grounding dataset: safe static/menu/dialog screenshots + "
                            "UIA auto-labeled control boxes across 6 non-canvas apps (Notepad++, VLC, LibreOffice "
                            "Writer/Calc, SumatraPDF, Explorer); local Qwen3-VL-8B-Instruct 4-bit zero-shot click "
                            "grounding baseline on 40 sampled instructions; 0 training",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 918},
           "stats": stats, "baseline_qwen3vl_8b_4bit": baseline,
           "screens": states,
           "verdict": "676-ok" if len(states) >= 8 and len(all_anns) >= 100 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
