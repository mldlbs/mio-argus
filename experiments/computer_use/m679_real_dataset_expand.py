"""M679: expand real multi-app non-canvas screenshot+UIA annotation dataset (safe menu/dialog
exploration) and evaluate frozen M678 synthetic-only GuiGroundV2 model at 512x288 / 1024x576 /
1280x720 (domain-gap & resolution diagnosis). 0 training, 0 collection (local capture only).
Prereg: results/paper/M679_PREREG.md.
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
from PIL import Image  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m678_gui_ground_v2 as M678  # noqa: E402

OUT = ROOT / "results/computer_use/m679_real_dataset.json"
SCREENS = ROOT / "artifacts/computer_use/m5v/noncanvas_ground/m679_screens"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m678.pt"
W, H = 2560, 1440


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


def annotate_windows(app, state, windows):
    anns = []
    seen = set()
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
            x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + hh)
            if x1 <= x0 or y1 <= y0:
                continue
            key = (app, state, t, c.get("control_type") or "", (x0, y0, x1 - x0, y1 - y0))
            if key in seen:
                continue
            seen.add(key)
            anns.append({"app": app, "state": state, "window": tag, "text": t,
                         "role": c.get("control_type") or c.get("cls") or "",
                         "rect": [x0, y0, x1 - x0, y1 - y0], "enabled": True})
    return anns


def add_state(states, app, name, windows, extra=None):
    SCREENS.mkdir(parents=True, exist_ok=True)
    path = SCREENS / f"{app}_{name}.png"
    pyautogui.screenshot().convert("RGB").save(path)
    anns = annotate_windows(app, name, windows)
    rec = {"app": app, "state": name, "screenshot": str(path.relative_to(ROOT)).replace("\\", "/"),
           "n_controls": len(anns), "annotations": anns}
    if extra:
        rec.update(extra)
    states.append(rec)
    print(f"[state] {app}/{name}: controls={len(anns)}", flush=True)
    return rec


def extra_popups(proc_pid, main_h):
    wins = []
    for oh, ot, oc in M.hwnds_for(proc_pid):
        if oh != main_h and ("Popup" in (oc or "") or (ot or "").strip()):
            wins.append(("popup", oh))
    return wins


def open_menu_and_capture(states, app, name, proc, h, menu_cand, state_tag):
    win = M.wrap(h)
    click_rect(menu_cand["rect"])
    time.sleep(0.7)
    wins = [("main", h)] + extra_popups(proc.pid, h)
    add_state(states, app, state_tag, wins)
    pyautogui.press("esc")
    time.sleep(0.4)


def find_visible_dialog(predicate, timeout=6.0, exclude=()):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for dh, dt, dc in M.enum_visible():
            if dh in exclude:
                continue
            if predicate(dh, dt, dc):
                return dh, dt, dc
        time.sleep(0.25)
    return None


def capture_notepadpp(states):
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
        menus = ["File", "Edit", "Search", "View", "Encoding", "Language", "Settings", "Tools"]
        for mlabel in menus:
            mc = M.find_cand(c0, [mlabel], {"MenuItem"})
            if mc is None:
                continue
            open_menu_and_capture(states, "notepadpp", f"menu_{mlabel}", proc, h, mc, f"menu_{mlabel}")
        # Ctrl+O open dialog
        pyautogui.hotkey("ctrl", "o")
        dlg = find_visible_dialog(lambda dh, dt, dc: dc == "#32770" and ("Open" in (dt or "") or "打开" in (dt or "")))
        if dlg:
            time.sleep(0.5)
            add_state(states, "notepadpp", "open_dialog", [("dialog", dlg[0])])
            pyautogui.press("esc")
            time.sleep(0.5)
    except Exception as e:
        print("[npp err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def capture_vlc(states):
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
        menus = ["媒体(M)", "播放(L)", "音频(A)", "视频(V)", "字幕(T)", "视图(I)", "帮助(H)"]
        for ml in menus:
            mc = M.find_cand(c0, [ml], {"MenuItem"})
            if mc is None:
                continue
            base = re.sub(r"\(.*$", "", ml).strip()
            open_menu_and_capture(states, "vlc", f"menu_{base}", proc, h, mc, f"menu_{base}")
        # Tools popup + Preferences dialog
        tc = M.find_cand(c0, ["工具(S)", "工具", "Tools"], {"MenuItem"})
        if tc:
            click_rect(tc["rect"])
            time.sleep(0.8)
            wins = [("main", h)] + extra_popups(proc.pid, h)
            add_state(states, "vlc", "tools_menu", wins)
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
                pref = None
                for ph, pt, pc2 in M.hwnds_for(proc.pid):
                    if ph != h and any(k in (pt or "") for k in ("首选项", "偏好设置", "Preferences")):
                        pref = (ph, pt, pc2)
                        break
                if pref:
                    add_state(states, "vlc", "preferences_dialog", [("dialog", pref[0])])
                    dc, _, _ = M247.capture_uia(M.wrap(pref[0]))
                    cancel = M.find_cand(dc, ["取消", "Cancel"], {"Button"})
                    if cancel:
                        click_rect(cancel["rect"])
                    else:
                        pyautogui.press("esc")
                    time.sleep(0.8)
            else:
                pyautogui.press("esc")
                time.sleep(0.4)
        pyautogui.hotkey("ctrl", "o")
        dlg = find_visible_dialog(lambda dh, dt, dc: dc == "#32770")
        if dlg:
            time.sleep(0.5)
            add_state(states, "vlc", "open_dialog", [("dialog", dlg[0])])
            pyautogui.press("esc")
            time.sleep(0.5)
    except Exception as e:
        print("[vlc err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def capture_libreoffice(states, mode="writer"):
    prof = Path(tempfile.mkdtemp(prefix=f"m679_lo_{mode}_"))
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
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        app = "libreoffice_writer" if mode == "writer" else "libreoffice_calc"
        add_state(states, app, "main", [("main", h)], {"foreground_ok": fg})
        if not fg:
            return
        menus = ["文件(F)", "编辑(E)", "视图(V)", "插入(I)", "格式(O)", "工具(T)", "表格(A)", "窗口(W)"] \
            if mode == "writer" else ["文件(F)", "编辑(E)", "视图(V)", "插入(I)", "格式(O)"]
        for ml in menus:
            mc = M.find_cand(c0, [ml], {"MenuItem"})
            if mc is None:
                continue
            base = re.sub(r"\(.*$", "", ml).strip()
            open_menu_and_capture(states, app, f"menu_{base}", proc, h, mc, f"menu_{base}")
        if mode == "writer":
            f = M.find_cand(c0, ["文件(F)", "文件", "File"], {"MenuItem"})
            if f:
                click_rect(f["rect"])
                time.sleep(0.9)
                c1, _, _ = M247.capture_uia(win)
                item = M.find_cand(c1, ["另存为", "另存为...", "Save As"], {"MenuItem"})
                if item:
                    click_rect(item["rect"])
                    dlg = find_visible_dialog(
                        lambda dh, dt, dc: dc == "#32770" and ("另存为" in (dt or "") or "Save As" in (dt or "")))
                    if dlg:
                        add_state(states, "libreoffice_writer", "saveas_dialog", [("dialog", dlg[0])])
                        dc, _, _ = M247.capture_uia(M.wrap(dlg[0]))
                        cancel = M.find_cand(dc, ["取消", "Cancel"], {"Button"})
                        if cancel:
                            click_rect(cancel["rect"])
                        time.sleep(0.8)
                else:
                    pyautogui.press("esc")
        else:
            # Calc save as via Ctrl+Shift+S? use Ctrl+S
            pyautogui.hotkey("ctrl", "s")
            dlg = find_visible_dialog(
                lambda dh, dt, dc: dc == "#32770" and ("另存为" in (dt or "") or "Save As" in (dt or "")))
            if dlg:
                time.sleep(0.4)
                add_state(states, "libreoffice_calc", "saveas_dialog", [("dialog", dlg[0])])
                pyautogui.press("esc")
                time.sleep(0.7)
    except Exception as e:
        print(f"[lo {mode} err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid, marker=str(prof))
        shutil.rmtree(prof, ignore_errors=True)


def capture_sumatra(states):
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
            win = M.wrap(h)
            c0, _, _ = M247.capture_uia(win)
            nxt = M.find_cand(c0, ["下一页 (N)", "下一页", "Next Page"], {"Button"})
            if nxt:
                click_rect(nxt["rect"])
                time.sleep(0.8)
                add_state(states, "sumatrapdf", "page2", [("main", h)])
            pyautogui.hotkey("ctrl", "o")
            dlg = find_visible_dialog(lambda dh, dt, dc: dc == "#32770")
            if dlg:
                time.sleep(0.5)
                add_state(states, "sumatrapdf", "open_dialog", [("dialog", dlg[0])])
                pyautogui.press("esc")
                time.sleep(0.5)
    except Exception as e:
        print("[sumatra err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def capture_explorer(states):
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
            time.sleep(1.0)
            add_state(states, "explorer", "main", [("main", h_new)], {"foreground_ok": fg})
    except Exception as e:
        print("[explorer err]", repr(e), flush=True)
    finally:
        if h_new is not None:
            try:
                win32gui.PostMessage(h_new, win32con.WM_CLOSE, 0, 0)
            except Exception:
                pass
            time.sleep(0.8)


def match_vocab(t):
    vocab_map = {w.lower(): i for i, w in enumerate(M678.WORDS_FALLBACK)}
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s2 = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    for cand in (s, s2, s2.replace("&", "").strip()):
        k = cand.lower()
        if k in vocab_map:
            return vocab_map[k], M678.WORDS_FALLBACK[vocab_map[k]]
    return None, None


def eval_res(states, model, dev, rw, rh):
    rows = []
    for sc in states:
        img = Image.open(ROOT / sc["screenshot"]).convert("RGB").resize((rw, rh), Image.BILINEAR)
        x = M678.norm(torch.from_numpy(np.asarray(img)).permute(2, 0, 1)).unsqueeze(0).to(dev)
        with torch.no_grad():
            logits = model(x)[0]  # [V, rh/4, rw/4]
        gw, gh = rw // 4, rh // 4
        sx, sy = rw / float(W), rh / float(H)
        for a in sc["annotations"]:
            wi, wmatch = match_vocab(a["text"])
            if wi is None:
                continue
            gi = int(logits[wi].view(-1).argmax().item())
            row_, col_ = divmod(gi, gw)
            px = (col_ + 0.5) * 4
            py = (row_ + 0.5) * 4
            rx, ry, rw_, rh_ = a["rect"]
            bx, by, bw, bh = rx * sx, ry * sy, rw_ * sx, rh_ * sy
            hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
            rows.append({"app": sc["app"], "state": sc["state"], "text": a["text"], "vocab_word": wmatch,
                         "box_scaled": [round(bx, 1), round(by, 1), round(bw, 1), round(bh, 1)],
                         "pred_xy_in": [round(px, 1), round(py, 1)], "hit": hit,
                         "area_frac": round((bw * bh) / (rw * rh), 6)})
    n = len(rows)
    hits = sum(1 for r in rows if r["hit"])
    by_app = {}
    for app in sorted({r["app"] for r in rows}):
        sub = [r for r in rows if r["app"] == app]
        by_app[app] = {"n": len(sub), "hit": sum(1 for r in sub if r["hit"])}
    ho_apps = {"sumatrapdf", "explorer"}
    ho = [r for r in rows if r["app"] in ho_apps]
    tr = [r for r in rows if r["app"] not in ho_apps]
    return {"res": [rw, rh], "n_matched": n, "hit_n": hits,
            "hit_rate": round(hits / max(1, n), 4),
            "chance_area_frac_mean": None if not rows else round(float(np.mean([r["area_frac"] for r in rows])), 6),
            "by_app": by_app,
            "holdout_apps": {"n": len(ho), "hit": sum(1 for r in ho if r["hit"]),
                             "hit_rate": round(sum(1 for r in ho if r["hit"]) / max(1, len(ho)), 4)},
            "train_apps": {"n": len(tr), "hit": sum(1 for r in tr if r["hit"]),
                           "hit_rate": round(sum(1 for r in tr if r["hit"]) / max(1, len(tr)), 4)},
            "rows_sample": rows[:200]}


def main():
    t_all = time.time()
    SCREENS.mkdir(parents=True, exist_ok=True)
    states = []
    capture_notepadpp(states)
    capture_vlc(states)
    capture_libreoffice(states, "writer")
    capture_libreoffice(states, "calc")
    capture_sumatra(states)
    capture_explorer(states)
    all_anns = [(s["app"], s["state"], a) for s in states for a in s["annotations"]]
    stats = {
        "n_screenshots": len(states), "n_annotations": len(all_anns),
        "screenshots_by_app": dict(Counter(s["app"] for s in states)),
        "annotations_by_app": dict(Counter(app for app, _, _ in all_anns)),
        "roles_top": dict(Counter(a["role"] for _, _, a in all_anns).most_common(15)),
        "states": [(s["app"], s["state"], s["n_controls"]) for s in states],
        "n_vocab_matched": sum(1 for _, _, a in all_anns if match_vocab(a["text"])[0] is not None),
    }
    print("[dataset]", json.dumps({k: stats[k] for k in ("n_screenshots", "n_annotations", "screenshots_by_app",
                                                        "annotations_by_app", "n_vocab_matched")}, ensure_ascii=False), flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M678.GuiGroundV2().to(dev)
    ck = torch.load(str(CKPT), map_location="cpu", weights_only=False)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    evals = {}
    for rw, rh in [(512, 288), (1024, 576), (1280, 720)]:
        ev = eval_res(states, model, dev, rw, rh)
        evals[f"{rw}x{rh}"] = ev
        print(f"[eval {rw}x{rh}] n={ev['n_matched']} hit={ev['hit_n']} rate={ev['hit_rate']} "
              f"chance={ev['chance_area_frac_mean']} holdout={ev['holdout_apps']} by_app={ev['by_app']}", flush=True)
    res = {"status": "ok",
           "meta": {"note": "M679 expanded real multi-app screenshot+UIA annotation dataset (safe menu/dialog/page "
                            "states across Notepad++, VLC, LibreOffice Writer/Calc, SumatraPDF, Explorer) + frozen "
                            "M678 synthetic-only GuiGroundV2 evaluation at 512x288/1024x576/1280x720 (domain-gap/"
                            "resolution diagnosis); 0 training, 0 collection (local capture only)",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 921},
           "stats": stats, "eval": evals, "screens": states,
           "verdict": "679-ok" if len(states) >= 25 and len(all_anns) >= 1000 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
