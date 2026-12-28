"""M683: expand real multi-app/new-state screenshot+UIA dataset (VLC menus fixed, LO dialogs,
NPP prefs, Sumatra zoom, Explorer retry, new apps Obsidian/FreeCAD) and evaluate frozen M682
native-pixel crop grounding model zero-shot on new states/apps. 0 training, 0 collection.
Prereg: results/paper/M683_PREREG.md.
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
import torch  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402
from PIL import Image  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m678_gui_ground_v2 as M678  # noqa: E402
import m679_real_dataset_expand as E9  # noqa: E402

OUT = ROOT / "results/computer_use/m683_real_dataset.json"
SCREENS = ROOT / "artifacts/computer_use/m5v/noncanvas_ground/m683_screens"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m682_crop.pt"
W, H = 2560, 1440
CW, CH = 512, 288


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


def annotate(app, state, hwnd):
    anns = []
    seen = set()
    try:
        cands, _, _ = M247.capture_uia(M.wrap(hwnd))
    except Exception:
        return anns
    for c in cands:
        t = (c.get("text") or "").strip()
        if not t or not bool(c.get("enabled", True)):
            continue
        x, y, w, hh = [int(v) for v in (c.get("rect") or [0, 0, 0, 0])]
        if w < 4 or hh < 4 or x < -2 or y < -2 or x + w > W + 2 or y + hh > H + 2:
            continue
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + hh)
        if x1 <= x0 or y1 <= y0:
            continue
        key = (t, c.get("control_type") or "", (x0, y0, x1 - x0, y1 - y0))
        if key in seen:
            continue
        seen.add(key)
        anns.append({"app": app, "state": state, "text": t,
                     "role": c.get("control_type") or c.get("cls") or "",
                     "rect": [x0, y0, x1 - x0, y1 - y0], "enabled": True})
    return anns


def add_state(states, app, name, hwnd, extra=None):
    SCREENS.mkdir(parents=True, exist_ok=True)
    path = SCREENS / f"{app}_{name}.png"
    pyautogui.screenshot().convert("RGB").save(path)
    anns = annotate(app, name, hwnd)
    rec = {"app": app, "state": name, "screenshot": str(path.relative_to(ROOT)).replace("\\", "/"),
           "n_controls": len(anns), "annotations": anns}
    if extra:
        rec.update(extra)
    states.append(rec)
    print(f"[state] {app}/{name}: controls={len(anns)}", flush=True)
    return rec


def find_new_window(pid, exclude=(), title_keys=(), timeout=5.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for h, t, c in M.hwnds_for(pid):
            if h in exclude:
                continue
            if not title_keys or any(k in (t or "") for k in title_keys):
                return h, t, c
        time.sleep(0.25)
    return None


def close_dialog_or_esc(h):
    try:
        dc, _, _ = M247.capture_uia(M.wrap(h))
        cancel = M.find_cand(dc, ["取消", "Cancel", "关闭", "Close"], {"Button"})
        if cancel:
            click_rect(cancel["rect"])
            time.sleep(0.6)
            return True
    except Exception:
        pass
    pyautogui.press("esc")
    time.sleep(0.5)
    return False


def capture_notepadpp(states):
    proc = None
    try:
        proc = subprocess.Popen([str(M.APPS["notepadpp"]), "-multiInst", "-nosession"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)
        if hwnd is None:
            return
        h = hwnd[0]
        fg = ensure_fg(h)
        if not fg:
            return
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        sc = M.find_cand(c0, ["Settings"], {"MenuItem"})
        if sc:
            click_rect(sc["rect"])
            time.sleep(0.8)
            add_state(states, "notepadpp", "menu_Settings_m683", h)
            after, _, _ = M247.capture_uia(win)
            pref = M.find_cand(after, ["Preferences", "Preferences...", "首选项"], {"MenuItem"})
            if pref:
                click_rect(pref["rect"])
                time.sleep(1.2)
                nw = find_new_window(proc.pid, exclude={h}, title_keys=("Preferences", "首选项"), timeout=4.0)
                if nw:
                    dh, dt, dc = nw
                    add_state(states, "notepadpp", "preferences_dialog", dh, {"title": dt})
                    close_dialog_or_esc(dh)
                else:
                    pyautogui.press("esc")
            else:
                pyautogui.press("esc")
    except Exception as e:
        print("[npp err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def capture_vlc_menus(states):
    proc = None
    try:
        proc = subprocess.Popen([str(M.APPS["vlc"]), "--no-video", "--no-playlist-autostart"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=20)
        if hwnd is None:
            return
        h = hwnd[0]
        fg = ensure_fg(h)
        if not fg:
            return
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        menus = ["媒体", "播放", "音频", "视频", "字幕", "视图", "帮助"]
        for ml in menus:
            mc = M.find_cand(c0, [ml], {"MenuItem"})
            if mc is None:
                continue
            click_rect(mc["rect"])
            time.sleep(0.7)
            add_state(states, "vlc", f"menu_{ml}", h)
            pyautogui.press("esc")
            time.sleep(0.35)
    except Exception as e:
        print("[vlc err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def capture_libreoffice_dialogs(states, mode="writer"):
    prof = Path(tempfile.mkdtemp(prefix=f"m683_lo_{mode}_"))
    proc = None
    try:
        uri = "file:///" + str(prof).replace("\\", "/")
        proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}",
                                 f"--{mode}", "--norestore", "--nologo"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=30)
        if hwnd is None:
            return
        h = hwnd[0]
        fg = ensure_fg(h)
        if not fg:
            return
        win = M.wrap(h)
        app = "libreoffice_writer" if mode == "writer" else "libreoffice_calc"
        c0, _, _ = M247.capture_uia(win)
        f = M.find_cand(c0, ["文件(F)", "文件", "File"], {"MenuItem"})
        if f:
            click_rect(f["rect"])
            time.sleep(0.9)
            c1, _, _ = M247.capture_uia(win)
            prop = M.find_cand(c1, ["属性", "属性(I)...", "Properties"], {"MenuItem"})
            if prop:
                click_rect(prop["rect"])
                time.sleep(1.3)
                nw = find_new_window(proc.pid, exclude={h}, title_keys=("属性", "Properties"), timeout=4.0)
                if nw:
                    dh, dt, dc = nw
                    add_state(states, app, "properties_dialog", dh, {"title": dt})
                    close_dialog_or_esc(dh)
            else:
                pyautogui.press("esc")
        if mode == "writer":
            c0, _, _ = M247.capture_uia(win)
            tm = M.find_cand(c0, ["工具(T)", "工具", "Tools"], {"MenuItem"})
            if tm:
                click_rect(tm["rect"])
                time.sleep(0.9)
                c2, _, _ = M247.capture_uia(win)
                opt = M.find_cand(c2, ["选项", "选项(O)...", "Options"], {"MenuItem"})
                if opt:
                    click_rect(opt["rect"])
                    time.sleep(1.5)
                    nw = find_new_window(proc.pid, exclude={h}, title_keys=("选项", "Options"), timeout=4.0)
                    if nw:
                        dh, dt, dc = nw
                        add_state(states, "libreoffice_writer", "options_dialog", dh, {"title": dt})
                        close_dialog_or_esc(dh)
                else:
                    pyautogui.press("esc")
    except Exception as e:
        print(f"[lo {mode} err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid, marker=str(prof))
        shutil.rmtree(prof, ignore_errors=True)


def capture_sumatra_zoom(states):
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
        if not fg:
            return
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        zoom = M.find_cand(c0, ["放大", "放大 (Ctrl + +)"], {"Button"})
        if zoom:
            click_rect(zoom["rect"])
            time.sleep(0.7)
            add_state(states, "sumatrapdf", "zoom_in", h)
    except Exception as e:
        print("[sumatra err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def capture_explorer_retry(states):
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
            ensure_fg(h_new)
            time.sleep(1.8)
            add_state(states, "explorer", "main_retry", h_new)
    except Exception as e:
        print("[explorer err]", repr(e), flush=True)
    finally:
        if h_new is not None:
            try:
                win32gui.PostMessage(h_new, win32con.WM_CLOSE, 0, 0)
            except Exception:
                pass
            time.sleep(0.8)


def capture_new_app(states, app, exe, args, title_key, class_key=None, timeout=25):
    proc = None
    prof = None
    marker = None
    try:
        if not Path(exe).exists():
            return
        before = {h for h, _, _ in M.enum_visible()}
        cmd = [str(exe)] + list(args)
        if app == "obsidian":
            prof = Path(tempfile.mkdtemp(prefix="m683_obs_"))
            marker = str(prof)
            cmd = [str(exe), f"--user-data-dir={prof}"] + list(args)
        proc = subprocess.Popen(cmd)
        hwnd = None
        t0 = time.time()
        while time.time() - t0 < timeout:
            for h, t, c in M.enum_visible():
                if h in before:
                    continue
                if title_key.lower() in (t or "").lower() and (class_key is None or class_key in c):
                    try:
                        _, wp = win32process.GetWindowThreadProcessId(h)
                        if wp in M.tree_pids(proc.pid) or (t or "").strip():
                            hwnd = (h, t, c)
                            break
                    except Exception:
                        pass
            if hwnd:
                break
            time.sleep(0.5)
        if hwnd is None:
            print(f"[newapp {app}] window_not_found", flush=True)
            return
        h, t, c = hwnd
        ensure_fg(h)
        time.sleep(1.0)
        add_state(states, app, "main", h, {"title": t, "class": c})
    except Exception as e:
        print(f"[newapp {app} err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid, marker=marker)
        if prof is not None:
            shutil.rmtree(prof, ignore_errors=True)


def norm_label(t):
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    s = s.replace("&", "").strip()
    return s


def sample_crop_origin(rng, rect, rw=CW, rh=CH):
    x, y, w, h = rect
    if w > rw - 4 or h > rh - 4 or w < 2 or h < 2:
        return None
    lo_x = max(0, (x + w) - (rw - 2))
    hi_x = min(x - 2, W - rw)
    lo_y = max(0, (y + h) - (rh - 2))
    hi_y = min(y - 2, H - rh)
    if lo_x > hi_x or lo_y > hi_y:
        lo_x = max(0, (x + w) - rw)
        hi_x = min(x, W - rw)
        lo_y = max(0, (y + h) - rh)
        hi_y = min(y, H - rh)
    if lo_x > hi_x or lo_y > hi_y:
        return None
    x0 = int(rng.randint(lo_x, hi_x + 1))
    y0 = int(rng.randint(lo_y, hi_y + 1))
    bx, by, bw, bh = x - x0, y - y0, w, h
    if bx < 0 or by < 0 or bx + bw > rw or by + bh > rh:
        return None
    return x0, y0, [float(bx), float(by), float(bw), float(bh)]


def eval_m682(states):
    ck = torch.load(str(CKPT), map_location="cpu", weights_only=False)
    vocab = ck["vocab"]
    vmap = {w: i for i, w in enumerate(vocab)}
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M678.GuiGroundV2(len(vocab)).to(dev)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    rng = np.random.RandomState(0)
    bank = []
    crops = []
    for si, sc in enumerate(states):
        im = Image.open(ROOT / sc["screenshot"]).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.BILINEAR)
        bank.append(torch.from_numpy(np.asarray(im)).permute(2, 0, 1))
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if lab not in vmap:
                continue
            for _ in range(3):
                r = sample_crop_origin(rng, a["rect"])
                if r is None:
                    continue
                x0, y0, box = r
                crops.append({"screen": si, "app": sc["app"], "state": sc["state"], "label": lab,
                              "word_idx": vmap[lab], "x0": x0, "y0": y0, "box": box,
                              "area_frac": round((box[2] * box[3]) / (CW * CH), 6)})
    rows = []
    with torch.no_grad():
        for i in range(0, len(crops), 64):
            chunk = crops[i:i + 64]
            xs = [bank[c["screen"]][:, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW] for c in chunk]
            xb = torch.stack(xs).float().div(255.0).sub(0.5).div(0.5).to(dev)
            widx = torch.tensor([c["word_idx"] for c in chunk], device=dev)
            logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), widx]
            preds = sel.view(sel.shape[0], -1).argmax(dim=1).cpu().numpy()
            for k, c in enumerate(chunk):
                row_, col_ = divmod(int(preds[k]), 128)
                px, py = (col_ + 0.5) * 4, (row_ + 0.5) * 4
                bx, by, bw, bh = c["box"]
                hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
                rows.append({**{kk: c[kk] for kk in ("app", "state", "label", "box", "area_frac")},
                             "pred_xy": [round(px, 1), round(py, 1)], "hit": hit})
    def summ(sub):
        n = len(sub)
        h = sum(1 for r in sub if r["hit"])
        return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
                "chance_area_mean": None if not sub else round(float(np.mean([r["area_frac"] for r in sub])), 6)}
    by_app = {}
    for app in sorted({r["app"] for r in rows}):
        by_app[app] = summ([r for r in rows if r["app"] == app])
    hit_labels = Counter(r["label"] for r in rows if r["hit"])
    new_apps = {"obsidian", "freecad", "explorer"}
    return {"n_matched_annotations": len({(r["screen"] if False else r["app"], r["state"], r["label"]) for r in rows}),
            "overall": summ(rows), "by_app": by_app,
            "new_apps": summ([r for r in rows if r["app"] in new_apps]),
            "seen_apps": summ([r for r in rows if r["app"] not in new_apps]),
            "hit_label_counts": dict(hit_labels.most_common(20)),
            "hits_sample": [r for r in rows if r["hit"]][:40]}


def main():
    t_all = time.time()
    SCREENS.mkdir(parents=True, exist_ok=True)
    states = []
    capture_notepadpp(states)
    capture_vlc_menus(states)
    capture_libreoffice_dialogs(states, "writer")
    capture_libreoffice_dialogs(states, "calc")
    capture_sumatra_zoom(states)
    capture_explorer_retry(states)
    capture_new_app(states, "obsidian", r"C:\Users\gf191\AppData\Local\Programs\Obsidian\Obsidian.exe",
                    [], "Obsidian", None, timeout=25)
    capture_new_app(states, "freecad", r"C:\Users\gf191\AppData\Local\Programs\FreeCAD 26.3\bin\FreeCAD.exe",
                    [], "FreeCAD", None, timeout=30)
    all_anns = [(s["app"], s["state"], a) for s in states for a in s["annotations"]]
    stats = {
        "n_screenshots": len(states), "n_annotations": len(all_anns),
        "screenshots_by_app": dict(Counter(s["app"] for s in states)),
        "annotations_by_app": dict(Counter(app for app, _, _ in all_anns)),
        "states": [[s["app"], s["state"], s["n_controls"]] for s in states],
    }
    print("[dataset]", json.dumps(stats, ensure_ascii=False), flush=True)
    ev = eval_m682(states)
    print("[m682 eval]", {k: ev[k] for k in ("overall", "by_app", "new_apps", "seen_apps", "hit_label_counts")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M683 expanded real multi-app/new-state screenshots+UIA annotations (VLC 7 menus fixed, "
                            "NPP prefs dialog, LO Writer/Calc properties/options dialogs, Sumatra zoom, Explorer retry, "
                            "new apps Obsidian/FreeCAD) + frozen M682 crop grounding model zero-shot crop eval; "
                            "0 training, 0 collection (local capture only)",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 925},
           "stats": stats, "m682_crop_zero_shot_eval": ev, "screens": states,
           "verdict": "683-ok" if len(states) >= 10 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
