"""M764: Notepad++ round-2 fresh targeted data capture (docs 5-8) for recipe v2 eval.

Collection-only (0 training / 0 live): own Notepad++ (-multiInst -nosession) with
4 new own temp ASCII text files (m764_doc05-08); captures 2560x1440 screenshots
and UIA GT annotations across main / menu-open / Replace dialog (Ctrl+H; no
Replace All click; focus_editor + Search menu fallback) / Find dialog (Ctrl+F) /
Preferences dialog (no settings save). Own process/temp cleanup, non-own window
snapshot guard; existing user Notepad++ process abort check. Compatible with
m761_npp_vocab.json V_NPP=80 (old vocab80/old 7 checkpoints/M758 route untouched).
Prereg: results/paper/M764_PREREG.md
Output: results/computer_use/m764_npp_dataset.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m764_npp_capture/
"""
import hashlib
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402

OUT = ROOT / "results/computer_use/m764_npp_dataset.json"
VOCAB_REF = ROOT / "results/computer_use/m761_npp_vocab.json"
CAPTURE = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m764_npp_capture"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m764_scratch"
W0, H0 = 2560, 1440
APP = "notepadpp"
DOC_IDS = [5, 6, 7, 8]
MENU_LABELS = [("File", "menu_File"), ("Edit", "menu_Edit"), ("Search", "menu_Search"),
               ("View", "menu_View"), ("Settings", "menu_Settings"), ("Tools", "menu_Tools")]
KEY_LABELS_REQUESTED = ["File", "Edit", "Search", "View", "Settings", "Tools",
                        "Replace All", "Replace", "Find Next", "Close",
                        "Find what:", "Replace with:", "Preferences",
                        "Window", "Macro", "Run", "Plugins", "Encoding", "Language"]
REQUIRED_KEY_LABELS = ["File", "Edit", "Search", "View", "Settings", "Tools",
                       "Replace All", "Find Next", "Replace", "Close", "Find what:", "Replace with:"]
REPLACE_ALL_RECT = [1419, 660, 137, 23]


def visible_windows():
    out = {}

    def cb(h, _):
        try:
            if win32gui.IsWindowVisible(h):
                t = (win32gui.GetWindowText(h) or "").strip()
                c = win32gui.GetClassName(h) or ""
                _, pid = win32process.GetWindowThreadProcessId(h)
                out[h] = {"title": t, "class": c, "pid": pid}
        except Exception:
            pass
        return True

    win32gui.EnumWindows(cb, None)
    return out


def ensure_fg_retry(h, tries=3, sleep_s=0.5):
    for i in range(tries):
        try:
            if M703.ensure_fg(h):
                return True, i + 1
        except Exception:
            pass
        time.sleep(sleep_s)
    return False, tries


def client_rect(h):
    l, t, r, b = win32gui.GetClientRect(h)
    ox, oy = win32gui.ClientToScreen(h, (0, 0))
    return [ox + l + 2, oy + t + 2, ox + r - 2, oy + b - 2]


def own_visible_hwnds(pid, main_h):
    hs = [main_h]
    for oh, ot, oc in M.hwnds_for(pid):
        if oh != main_h and oh not in hs and win32gui.IsWindowVisible(oh):
            hs.append(oh)
    return hs


def annotate_hwnds(state, hwnds):
    anns, seen = [], set()
    for h in hwnds:
        try:
            cands, _, _ = M247.capture_uia(M.wrap(h))
        except Exception:
            continue
        for c in cands:
            t = (c.get("text") or "").strip()
            if not t or not bool(c.get("enabled", True)):
                continue
            x, y, w, hh = [int(v) for v in (c.get("rect") or [0, 0, 0, 0])]
            if w < 4 or hh < 4 or x < -2 or y < -2 or x + w > W0 + 2 or y + hh > H0 + 2:
                continue
            x0, y0, x1, y1 = max(0, x), max(0, y), min(W0, x + w), min(H0, y + hh)
            if x1 <= x0 or y1 <= y0:
                continue
            key = (t, c.get("control_type") or "", (x0, y0, x1 - x0, y1 - y0))
            if key in seen:
                continue
            seen.add(key)
            lab = M687.norm_label(t)
            anns.append({"app": APP, "state": state, "text": t, "label": lab,
                         "role": c.get("control_type") or c.get("cls") or "",
                         "rect": [x0, y0, x1 - x0, y1 - y0], "enabled": True})
    return anns


def add_state(screens, doc_idx, state_name, hwnds, extra=None):
    if isinstance(hwnds, int):
        hwnds = [hwnds]
    CAPTURE.mkdir(parents=True, exist_ok=True)
    shot = pyautogui.screenshot().convert("RGB")
    if shot.size != (W0, H0):
        print(f"[state] skip doc{doc_idx} {state_name}: size={shot.size}", flush=True)
        return None
    path = CAPTURE / f"m764_npp_doc{doc_idx:02d}_{state_name}.png"
    shot.save(path)
    anns = annotate_hwnds(state_name, hwnds)
    rec = {"app": APP, "doc": doc_idx, "state": state_name,
           "screenshot": str(path.relative_to(ROOT)).replace("\\", "/"),
           "width": shot.width, "height": shot.height,
           "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
           "n_controls": len(anns), "annotations": anns}
    if extra:
        rec.update(extra)
    screens.append(rec)
    labels = {a["label"] for a in anns}
    keys = [k for k in REQUIRED_KEY_LABELS if k in labels]
    print(f"[state] doc{doc_idx:02d} {state_name}: controls={len(anns)} labels={len(labels)} req_keys={keys}", flush=True)
    return rec


def click_rect(rect):
    x, y, w, h = rect
    pyautogui.click(x + w // 2, y + h // 2)


def close_dialog_safe(dh, main_h):
    """Close own dialog without executing any action (only Cancel/Close/Esc; never OK/Yes/Replace)."""
    try:
        dc, _, _ = M247.capture_uia(M.wrap(dh))
        btn = M.find_cand(dc, ["取消", "Cancel", "关闭", "Close"], {"Button"})
        if btn is not None:
            click_rect(btn["rect"])
            time.sleep(0.7)
            return True
    except Exception:
        pass
    try:
        pyautogui.press("esc")
        time.sleep(0.5)
    except Exception:
        pass
    try:
        if win32gui.IsWindowVisible(dh):
            win32gui.PostMessage(dh, win32con.WM_CLOSE, 0, 0)
            time.sleep(0.5)
    except Exception:
        pass
    return not win32gui.IsWindowVisible(dh)


def own_extra_windows(pid, main_h):
    return [oh for oh, ot, oc in M.hwnds_for(pid) if oh != main_h and win32gui.IsWindowVisible(oh)]


def focus_editor(h):
    """Single safe click inside own Notepad++ editor client area (moves caret only; no text input)."""
    try:
        x0, y0, x1, y1 = client_rect(h)
        cx, cy = int((x0 + x1) / 2), int((y0 + y1) / 2)
        pyautogui.click(cx, cy)
        time.sleep(0.25)
        return True
    except Exception:
        return False


def main():
    t_all = time.time()
    CAPTURE.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    try:
        probe = pyautogui.screenshot()
        print(f"[desktop] OK size={probe.size}", flush=True)
    except Exception as e:
        res = {"status": "desktop_unavailable", "error": repr(e), "verdict": "partial",
               "meta": {"note": "M764 desktop unavailable; no app launched/no capture", "seconds": round(time.time() - t_all, 1)}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[desktop] unavailable; abort", flush=True)
        return

    existing = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            n = (p.info.get("name") or "").lower()
            if "notepad++" in n:
                existing.append({"pid": p.info.get("pid"), "name": p.info.get("name")})
        except Exception:
            pass
    if existing:
        res = {"status": "existing_notepadpp_process", "existing": existing, "verdict": "partial",
               "meta": {"note": "M764 abort: existing Notepad++ process present; never touch user process",
                        "seconds": round(time.time() - t_all, 1)}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[abort] existing Notepad++ process", existing, flush=True)
        return

    before_wins = visible_windows()
    screens = []
    errors = []
    skipped = []
    launched_pids = []
    temp_files_removed = 0
    contents = {
        5: ["M764_OLD M764_OLD", "alpha M764_5", "beta M764_5", "gamma M764_5", ""],
        6: [f"M764 doc06 row {i:02d}: The quick brown fox jumps over the lazy dog 0123456789" for i in range(1, 19)],
        7: ["M764 doc07 header", ""] + [f"M764 doc07 paragraph {i:02d} lorem ipsum dolor sit amet consectetur adipiscing elit" for i in range(1, 33)],
        8: ["M764_OLD M764_OLD M764_OLD", "M764 doc08 second line", "M764 doc08 third line", "M764 doc08 fourth line"],
    }

    for di in DOC_IDS:
        proc = None
        txt_path = SCRATCH / f"m764_doc{di:02d}.txt"
        try:
            txt_path.write_text("\n".join(contents[di]) + "\n", encoding="utf-8")
            proc = subprocess.Popen([str(M.APPS["notepadpp"]), "-multiInst", "-nosession", str(txt_path)])
            launched_pids.append(proc.pid)
            hwnd = M.wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)
            if hwnd is None:
                for oh, ot, oc in M.hwnds_for(proc.pid):
                    if "notepad" in ((ot or "") + " " + (oc or "")).lower() or f"m764_doc{di:02d}" in (ot or "").lower():
                        hwnd = (oh, ot, oc)
                        break
            if hwnd is None:
                errors.append({"doc": di, "error": "window_not_found"})
                continue
            h, title, cls = hwnd
            try:
                win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
                time.sleep(0.7)
            except Exception:
                pass
            ok_fg, fg_tries = ensure_fg_retry(h, tries=3, sleep_s=0.5)
            if not ok_fg:
                errors.append({"doc": di, "error": "window_not_foreground", "fg_tries": fg_tries})
                continue
            time.sleep(0.8)
            extra = {"title": title, "class": cls, "foreground_tries": fg_tries, "client_rect": client_rect(h)}
            if win32gui.GetForegroundWindow() != h:
                errors.append({"doc": di, "error": "foreground_changed_before_main"})
                continue
            add_state(screens, di, "main", own_visible_hwnds(proc.pid, h), extra)

            # 6 menu-open states (UIA click menu bar only; close Esc; no menu command)
            for menu_label, state_name in MENU_LABELS:
                ok_fg, _ = ensure_fg_retry(h, tries=2, sleep_s=0.4)
                if not ok_fg or win32gui.GetForegroundWindow() != h:
                    skipped.append({"doc": di, "state": state_name, "reason": "not_foreground"})
                    continue
                try:
                    cands, _, _ = M247.capture_uia(M.wrap(h))
                    item = M.find_cand(cands, [menu_label], {"MenuItem"})
                    if item is None:
                        skipped.append({"doc": di, "state": state_name, "reason": "menu_item_not_found"})
                        continue
                    rect = item["rect"]
                    if not (0 <= rect[0] <= W0 and 0 <= rect[1] <= H0):
                        skipped.append({"doc": di, "state": state_name, "reason": "menu_rect_out"})
                        continue
                    click_rect(rect)
                    time.sleep(0.9)
                    add_state(screens, di, state_name, own_visible_hwnds(proc.pid, h), extra)
                    pyautogui.press("esc")
                    time.sleep(0.4)
                except Exception as e:
                    skipped.append({"doc": di, "state": state_name, "reason": "err:" + repr(e)})
                    try:
                        pyautogui.press("esc")
                    except Exception:
                        pass

            # Replace dialog Ctrl+H (no Replace All click); fallback Search menu -> Replace...
            ok_fg, _ = ensure_fg_retry(h, tries=2, sleep_s=0.4)
            if ok_fg and win32gui.GetForegroundWindow() == h:
                try:
                    focus_editor(h)
                    pyautogui.hotkey("ctrl", "h")
                    time.sleep(1.0)
                    extras = own_extra_windows(proc.pid, h)
                    if not extras:
                        # fallback: open Search menu via UIA and click Replace... menu item (safe)
                        cands, _, _ = M247.capture_uia(M.wrap(h))
                        sm = M.find_cand(cands, ["Search"], {"MenuItem"})
                        if sm is not None:
                            click_rect(sm["rect"])
                            time.sleep(0.8)
                            after, _, _ = M247.capture_uia(M.wrap(h))
                            ri = M.find_cand(after, ["Replace...", "Replace", "替换..."], {"MenuItem"})
                            if ri is not None:
                                click_rect(ri["rect"])
                                time.sleep(1.0)
                                extras = own_extra_windows(proc.pid, h)
                            else:
                                pyautogui.press("esc")
                                time.sleep(0.4)
                    add_state(screens, di, "replace_dialog", [h] + extras, extra)
                    for dh in extras:
                        close_dialog_safe(dh, h)
                    pyautogui.press("esc")
                    time.sleep(0.5)
                except Exception as e:
                    skipped.append({"doc": di, "state": "replace_dialog", "reason": "err:" + repr(e)})
                    try:
                        pyautogui.press("esc")
                    except Exception:
                        pass
            else:
                skipped.append({"doc": di, "state": "replace_dialog", "reason": "not_foreground"})

            # Find dialog Ctrl+F (no text input / no find execution)
            ok_fg, _ = ensure_fg_retry(h, tries=2, sleep_s=0.4)
            if ok_fg and win32gui.GetForegroundWindow() == h:
                try:
                    focus_editor(h)
                    pyautogui.hotkey("ctrl", "f")
                    time.sleep(0.8)
                    extras = own_extra_windows(proc.pid, h)
                    add_state(screens, di, "find_dialog", [h] + extras, extra)
                    for dh in extras:
                        close_dialog_safe(dh, h)
                    pyautogui.press("esc")
                    time.sleep(0.5)
                except Exception as e:
                    skipped.append({"doc": di, "state": "find_dialog", "reason": "err:" + repr(e)})
                    try:
                        pyautogui.press("esc")
                    except Exception:
                        pass
            else:
                skipped.append({"doc": di, "state": "find_dialog", "reason": "not_foreground"})

            # Preferences dialog: Settings menu -> Preferences... (no save/OK/Apply)
            ok_fg, _ = ensure_fg_retry(h, tries=2, sleep_s=0.4)
            if ok_fg and win32gui.GetForegroundWindow() == h:
                try:
                    cands, _, _ = M247.capture_uia(M.wrap(h))
                    sc = M.find_cand(cands, ["Settings", "设置"], {"MenuItem"})
                    if sc is None:
                        skipped.append({"doc": di, "state": "preferences_dialog", "reason": "settings_menu_not_found"})
                    else:
                        click_rect(sc["rect"])
                        time.sleep(0.8)
                        after, _, _ = M247.capture_uia(M.wrap(h))
                        pref = M.find_cand(after, ["Preferences...", "Preferences", "首选项"], {"MenuItem"})
                        if pref is None:
                            skipped.append({"doc": di, "state": "preferences_dialog", "reason": "preferences_item_not_found"})
                            pyautogui.press("esc")
                            time.sleep(0.4)
                        else:
                            click_rect(pref["rect"])
                            time.sleep(1.2)
                            extras = own_extra_windows(proc.pid, h)
                            add_state(screens, di, "preferences_dialog", [h] + extras, extra)
                            for dh in extras:
                                close_dialog_safe(dh, h)
                            pyautogui.press("esc")
                            time.sleep(0.5)
                except Exception as e:
                    skipped.append({"doc": di, "state": "preferences_dialog", "reason": "err:" + repr(e)})
                    try:
                        pyautogui.press("esc")
                    except Exception:
                        pass
            else:
                skipped.append({"doc": di, "state": "preferences_dialog", "reason": "not_foreground"})
        except Exception as e:
            errors.append({"doc": di, "error": repr(e)})
            print("[doc err]", di, repr(e), flush=True)
        finally:
            if proc is not None:
                try:
                    M.kill_tree(proc.pid)
                except Exception:
                    pass
                time.sleep(0.35)
            try:
                txt_path.unlink(missing_ok=True)
                temp_files_removed += 1
            except Exception:
                pass
        if errors and len(errors) >= 3:
            print("[stop] too many doc errors", errors[-2:], flush=True)
            break

    after_wins = visible_windows()
    launched_set = set(launched_pids)
    own_new, nonown_new = [], []
    for h, info in after_wins.items():
        if h in before_wins:
            continue
        if info.get("pid") in launched_set:
            own_new.append({"hwnd": h, **info})
        else:
            nonown_new.append({"hwnd": h, **info})
    alive = []
    for pid in launched_pids:
        try:
            if psutil.pid_exists(pid):
                alive.append(pid)
        except Exception:
            pass
    cleanup_ok = bool(len(own_new) == 0 and len(alive) == 0)

    all_anns = [(s["doc"], s["state"], a) for s in screens for a in s["annotations"]]
    label_counts = Counter(a["label"] for _, _, a in all_anns if a.get("label"))
    hashes = {s["sha256"] for s in screens}
    sizes_ok = all(s["width"] == W0 and s["height"] == H0 for s in screens)
    key_present = [k for k in KEY_LABELS_REQUESTED if k in label_counts]
    key_missing = [k for k in KEY_LABELS_REQUESTED if k not in label_counts]
    required_present = [k for k in REQUIRED_KEY_LABELS if k in label_counts]
    required_missing = [k for k in REQUIRED_KEY_LABELS if k not in label_counts]
    ref_vocab = list(json.loads(VOCAB_REF.read_text(encoding="utf-8"))["vocab"])
    compat_present = [k for k in ref_vocab if k in label_counts]
    compat_missing = [k for k in ref_vocab if k not in label_counts]
    replace_all_rect_screens = 0
    for s in screens:
        if s["state"] == "replace_dialog":
            for a in s["annotations"]:
                if a.get("label") == "Replace All" and a.get("rect") == REPLACE_ALL_RECT:
                    replace_all_rect_screens += 1
                    break

    stats = {
        "n_screenshots": len(screens),
        "n_unique_sha256": len(hashes),
        "n_annotations": len(all_anns),
        "n_unique_labels": len(label_counts),
        "n_key_labels_present": len(key_present),
        "key_labels_present": key_present,
        "key_labels_missing": key_missing,
        "required_key_labels_present": required_present,
        "required_key_labels_missing": required_missing,
        "replace_all_rect_screens": replace_all_rect_screens,
        "replace_all_rect_expected": REPLACE_ALL_RECT,
        "vocab_compat": {"source": str(VOCAB_REF.relative_to(ROOT)).replace("\\", "/"),
                         "vocab_size": len(ref_vocab), "present_count": len(compat_present),
                         "missing": compat_missing},
        "top_labels": label_counts.most_common(40),
        "screenshots_by_state": dict(Counter(s["state"] for s in screens)),
        "screenshots_by_doc": dict(Counter(s["doc"] for s in screens)),
        "all_screens_2560x1440": bool(sizes_ok),
        "errors": errors,
        "skipped_states": skipped,
        "cleanup": {
            "own_processes_only": True,
            "launched_pids": launched_pids,
            "temp_txt_removed": temp_files_removed,
            "alive_launched_pids_after": alive,
            "own_new_windows_after_cleanup": own_new,
            "nonown_new_windows": nonown_new,
            "explorer_touched": False,
            "gimp_qgis_touched": False,
            "existing_user_notepadpp_present_before": False,
        },
        "cleanup_ok": cleanup_ok,
        "guard_violations": len(nonown_new) + len(own_new) + len(alive),
    }
    ok = bool(stats["n_unique_sha256"] >= 40 and stats["n_annotations"] >= 1900 and
              stats["n_unique_labels"] >= 100 and len(required_missing) == 0 and
              replace_all_rect_screens >= 4 and sizes_ok and cleanup_ok and stats["guard_violations"] == 0)
    verdict = "764-capture-ok" if ok else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": "M764 Notepad++ round-2 fresh targeted data capture (collection-only, 0 train/0 live): own Notepad++ -multiInst -nosession + 4 new own temp ASCII text docs m764_doc05-08; 4 docs x10 states main / 6 menu-open (UIA menu bar click only, Esc close) / Replace dialog Ctrl+H (safe focus_editor + Search->Replace fallback; never click Replace/Replace All/Find Next; only close) / Find dialog Ctrl+F / Preferences dialog (Settings->Preferences...; Cancel/Close/Esc only, no settings save); UIA used for GT/safe state setup only; own process kill_tree + temp files cleanup; non-own snapshot guard; existing user NPP process abort check; compatible with m761_npp_vocab.json V_NPP=80; old vocab80/old 7 checkpoints/M758 route untouched; M758 primary unchanged.",
            "seconds": round(time.time() - t_all, 1),
            "state_version_before": 1023,
            "npp_exe": str(M.APPS["notepadpp"]),
            "no_training": True, "no_live_eval": True,
            "desktop_probe_size": [probe.width, probe.height],
            "vocab_ref": str(VOCAB_REF.relative_to(ROOT)).replace("\\", "/"),
            "vocab_size_ref": len(ref_vocab),
            "vocab_compat": stats["vocab_compat"],
            "old_vocab80_untouched": True,
        },
        "stats": stats,
        "screens": screens,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} unique={stats['n_unique_sha256']} screens={stats['n_screenshots']} "
          f"anns={stats['n_annotations']} labels={stats['n_unique_labels']} key_present={len(key_present)} "
          f"req_missing={required_missing} replace_all_rect_screens={replace_all_rect_screens} "
          f"vocab_compat={len(compat_present)}/{len(ref_vocab)} cleanup_ok={cleanup_ok} "
          f"guard={stats['guard_violations']} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
