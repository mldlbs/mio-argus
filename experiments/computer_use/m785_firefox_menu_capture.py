"""M785: Firefox targeted Alt menu-bar capture round2 (8th app staged pilot recipe v2 stage 1).

Prereg: results/paper/M784_PREREG.md section 2 (verdict 785-capture-ok).
- 1 collection session, 0 training / 0 live; needs_desktop=true; desktop probe 2560x1440.
- Base user Firefox pids recorded and never killed; own temp profile m785_ff_* +
  firefox.exe -profile <temp> -no-remote about:preferences; own-window-outside black mask.
- Local about:preferences only; UIA clicks through 15 Settings sidebar categories +
  local Settings search 16 generic queries (local filter only, cleared afterwards) +
  open 7 menus File/Edit/View/History/Bookmarks/Tools/Help then Esc (never click command).
- ALL new screens captured with Alt menu bar visible (alt_visible=true), verified 7
  menu-bar labels with exact rects; >=30 unique Alt screens; >=5 menu-open screens;
  reuse results/computer_use/m782_firefox_vocab.json V_ff=12 (5 visible chrome controls
  each >=30 unique-rect clean rows); cleanup own delta pids/temp/no visible Firefox;
  guard0/nonown0/errors[].

Usage: python -u experiments/computer_use/m785_firefox_menu_capture.py
Outputs:
  results/computer_use/m785_firefox_menu_capture.json
  artifacts/computer_use/m5v/noncanvas_ground/m785_firefox_screens/*.png
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
from PIL import Image  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402

OUT = ROOT / "results/computer_use/m785_firefox_menu_capture.json"
VOCAB_PATH = ROOT / "results/computer_use/m782_firefox_vocab.json"
SCREENS_DIR = ROOT / "artifacts/computer_use/m5v/noncanvas_ground/m785_firefox_screens"
M784_PREREG = ROOT / "results/paper/M784_PREREG.md"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
W0, H0 = 2560, 1440
PREFIX = "m785_ff_"
MENU_LABELS = ["File", "Edit", "View", "History", "Bookmarks", "Tools", "Help"]
CONTROL_LABELS = ["Open a new tab", "Search and manage tabs", "Reload", "Sidebars", "Extensions"]
MENU_EXPECT = {
    "File": [0, 0, 32, 20],
    "Edit": [32, 0, 34, 20],
    "View": [66, 0, 39, 20],
    "History": [105, 0, 54, 20],
    "Bookmarks": [159, 0, 76, 20],
    "Tools": [235, 0, 41, 20],
    "Help": [276, 0, 39, 20],
}
QUERIES = ["tracking", "privacy", "sync", "home", "search", "general", "language", "browser",
           "security", "cookies", "theme", "update", "downloads", "passwords", "tabs", "accessibility"]
FF_USER_JS = '''user_pref("browser.aboutwelcome.enabled", false);
user_pref("browser.aboutwelcome.showOnStartup", false);
user_pref("termsofuse.bypassNotification", true);
user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("startup.homepage_welcome_url", "");
user_pref("startup.homepage_welcome_url.additional", "");
user_pref("startup.homepage_override.mstone", "ignore");
user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);
user_pref("browser.discovery.enabled", false);
user_pref("accessibility.force_disabled", -1);
'''


def load_state():
    try:
        s = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return s.get("version"), s.get("budget", {})
    except Exception:
        return None, {}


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


def ensure_fg_retry(h, tries=4, sleep_s=0.5):
    for i in range(tries):
        try:
            if M703.ensure_fg(h):
                return True, i + 1
        except Exception:
            pass
        time.sleep(sleep_s)
    return win32gui.GetForegroundWindow() == h, tries


def win_rect_clipped(h):
    l, t, r, b = win32gui.GetWindowRect(h)
    x0, y0 = max(0, l), max(0, t)
    x1, y1 = min(W0, r), min(H0, b)
    return [x0, y0, x1 - x0, y1 - y0]


def mask_shot_outside_window(h):
    shot = pyautogui.screenshot().convert("RGB")
    arr = np.asarray(shot).copy()
    x0, y0, w, hh = win_rect_clipped(h)
    if w <= 0 or hh <= 0:
        raise RuntimeError("empty_own_window_rect")
    mask = np.zeros((H0, W0), dtype=bool)
    mask[y0:y0 + hh, x0:x0 + w] = True
    arr[~mask] = 0
    outside = arr[~mask]
    outside_black = bool(outside.size == 0 or not outside.any())
    masked_pixels = int((~mask).sum())
    img = Image.fromarray(arr, mode="RGB")
    return img, img.size, [x0, y0, w, hh], masked_pixels, outside_black


def annotate_firefox(h, state):
    anns, seen = [], set()
    try:
        cands, _, _ = M247.capture_uia(M.wrap(h))
    except Exception:
        cands = []
    for c in cands:
        t = (c.get("text") or "").strip()
        if not t or not bool(c.get("enabled", True)):
            continue
        try:
            x, y, w, hh = [int(v) for v in (c.get("rect") or [0, 0, 0, 0])]
        except Exception:
            continue
        if w < 4 or hh < 4 or x < -2 or y < -2 or x + w > W0 + 2 or y + hh > H0 + 2:
            continue
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W0, x + w), min(H0, y + hh)
        if x1 <= x0 or y1 <= y0:
            continue
        rect = [x0, y0, x1 - x0, y1 - y0]
        key = (t, c.get("control_type") or "", tuple(rect))
        if key in seen:
            continue
        seen.add(key)
        anns.append({
            "app": "firefox", "state": state, "text": t, "label": M687.norm_label(t),
            "role": c.get("control_type") or c.get("cls") or "", "rect": rect, "enabled": True,
        })
    return anns


def uia_edits(h):
    out = []
    try:
        win = M.wrap(h)
        for c in win.descendants(control_type="Edit"):
            try:
                r = c.rectangle()
                rect = [int(r.left), int(r.top), int(r.width()), int(r.height())]
                txt = c.window_text() or ""
                if rect[2] >= 4 and rect[3] >= 4:
                    out.append({"text": txt, "rect": rect, "enabled": bool(c.is_enabled())})
            except Exception:
                pass
    except Exception:
        pass
    return out


def pick_top_edit(edits):
    pref = sorted([c for c in edits if c.get("enabled", True) and c["rect"][2] > 180 and 100 < c["rect"][1] < 350],
                  key=lambda c: (c["rect"][1], c["rect"][0]))
    return pref[0] if pref else None


def click_rect_center(rect):
    x, y, w, hh = rect
    pyautogui.click(int(x + w / 2), int(y + hh / 2))


def find_ann(anns, label, roles=None, x_max=None):
    for a in anns:
        if a["label"] != label:
            continue
        if roles and a["role"] not in roles:
            continue
        if x_max is not None and a["rect"][0] > x_max:
            continue
        return a
    return None


def main():
    t_all = time.time()
    assert M784_PREREG.exists(), "M784_PREREG missing"
    assert VOCAB_PATH.exists(), VOCAB_PATH
    vocab_payload = json.loads(VOCAB_PATH.read_text(encoding="utf-8"))
    vocab = vocab_payload.get("vocab")
    assert vocab_payload.get("vocab_size") == 12 and vocab == (MENU_LABELS + CONTROL_LABELS), vocab
    state_v, budget = load_state()
    if SCREENS_DIR.exists():
        shutil.rmtree(SCREENS_DIR, ignore_errors=True)
    SCREENS_DIR.mkdir(parents=True, exist_ok=True)

    try:
        probe = pyautogui.screenshot()
        probe_size = list(probe.size)
    except Exception as e:
        res = {"status": "desktop_unavailable", "verdict": "partial", "error": repr(e),
               "meta": {"note": "M785 desktop unavailable; no app launched/no capture", "seconds": round(time.time() - t_all, 1)},
               "screens": [], "errors": []}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[abort] desktop unavailable: {e!r}", flush=True)
        return
    if tuple(probe_size) != (W0, H0):
        res = {"status": "desktop_unexpected_size", "verdict": "partial",
               "meta": {"note": f"M785 desktop size {probe_size} != {(W0, H0)}; abort", "seconds": round(time.time() - t_all, 1),
                        "desktop_probe_size": probe_size}, "screens": [], "errors": []}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[abort] unexpected desktop size {probe_size}", flush=True)
        return

    base_pids = set(M673.get_firefox_pids())
    before_wins = visible_windows()
    print(f"[base] firefox_pids={sorted(base_pids)} visible_windows={len(before_wins)}", flush=True)

    prof = Path(tempfile.mkdtemp(prefix=PREFIX))
    marker = str(prof)
    own_pid_union = set()
    h = None
    title = cls = None
    screens = []
    skipped_duplicates = []
    seen_sha = set()
    notes = []
    errors = []
    nav_checks = []
    seq_counter = 0
    launch_seconds = None
    killed = []
    categories_clicked = []
    queries_done = []
    menu_open_attempted = []

    def cap_state(state, alt_visible=True, menu_open=False, extra=None):
        nonlocal seq_counter
        if win32gui.GetForegroundWindow() != h:
            ensure_fg_retry(h, tries=3, sleep_s=0.4)
        img, size, mask_rect, masked_pixels, outside_black = mask_shot_outside_window(h)
        if tuple(size) != (W0, H0):
            raise RuntimeError(f"screenshot_size_{size}")
        sha = hashlib.sha256(img.tobytes()).hexdigest()
        if sha in seen_sha:
            skipped_duplicates.append({"state": state, "sha256": sha[:12]})
            print(f"[state] skip duplicate {state}", flush=True)
            return None
        seq_counter += 1
        path = SCREENS_DIR / f"m785_ff_{seq_counter:02d}_{state}.png"
        img.save(path)
        file_sha = hashlib.sha256(path.read_bytes()).hexdigest()
        seen_sha.add(sha)
        anns = annotate_firefox(h, state)
        rec = {
            "app": "firefox", "seq": seq_counter, "state": state,
            "screenshot": str(path.relative_to(ROOT)).replace("\\", "/"),
            "width": W0, "height": H0, "sha256": file_sha,
            "alt_visible": bool(alt_visible), "menu_open": bool(menu_open),
            "window_title": win32gui.GetWindowText(h),
            "window_rect": win_rect_clipped(h), "mask_rect": mask_rect,
            "masked_pixels": masked_pixels, "outside_black_verified": outside_black,
            "n_controls": len(anns), "annotations": anns,
        }
        if extra:
            rec.update(extra)
        screens.append(rec)
        print(f"[state {seq_counter:02d}] {state}: alt={alt_visible} menu_open={menu_open} controls={len(anns)} "
              f"masked={masked_pixels} title={rec['window_title']!r}", flush=True)
        return rec

    def press_alt_show():
        pyautogui.press("alt")
        time.sleep(0.7)

    def hide_menubar():
        pyautogui.press("esc")
        time.sleep(0.45)
        if win32gui.GetForegroundWindow() != h:
            ensure_fg_retry(h, tries=2, sleep_s=0.4)

    try:
        (prof / "user.js").write_text(FF_USER_JS, encoding="utf-8")
        t_launch = time.time()
        subprocess.Popen([str(M.APPS["firefox"]), "-profile", str(prof), "-no-remote", "about:preferences"])
        hwin = None
        t0 = time.time()
        while time.time() - t0 < 40:
            cur = M673.get_firefox_pids() - base_pids
            own_pid_union |= set(cur)
            if cur:
                for hh, tt, cc in M.enum_visible():
                    if "mozilla" in (cc or "").lower() and (tt or "").strip():
                        try:
                            _, wp = win32process.GetWindowThreadProcessId(hh)
                            if wp in cur:
                                hwin = (hh, tt, cc)
                                break
                        except Exception:
                            pass
            if hwin:
                break
            time.sleep(0.5)
        if hwin is None:
            raise RuntimeError("own_firefox_window_not_found")
        h, title, cls = hwin
        launch_seconds = round(time.time() - t_launch, 2)
        own_pid_union |= (M673.get_firefox_pids() - base_pids)
        ensure_fg_retry(h, tries=3, sleep_s=0.5)
        try:
            win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
            time.sleep(0.7)
        except Exception:
            pass
        ensure_fg_retry(h, tries=2, sleep_s=0.4)
        time.sleep(3.2)
        print(f"[launch] h={h} title={title!r} class={cls!r} pid={win32process.GetWindowThreadProcessId(h)[1]} "
              f"sec={launch_seconds} rect={win_rect_clipped(h)}", flush=True)

        pyautogui.press("esc")
        time.sleep(0.3)
        init_anns = annotate_firefox(h, "init")
        init_cats = []
        for a in init_anns:
            if a["role"] == "TabItem" and a["rect"][0] < 300 and 60 < a["rect"][1] < 1100:
                lab = a["label"]
                if lab and lab not in init_cats:
                    init_cats.append(lab)
        nav_checks.append({"stage": "init", "title": win32gui.GetWindowText(h),
                           "settings_page_loaded": bool(len(init_cats) >= 5), "categories": init_cats})
        print(f"[init] categories={len(init_cats)} {init_cats}", flush=True)
        if len(init_cats) < 5:
            raise RuntimeError("settings_page_not_loaded")

        # 1) 15 Settings categories, each captured with Alt menu bar visible
        for ci, cat in enumerate(init_cats):
            anns_now = annotate_firefox(h, f"prep_{cat}")
            hit = find_ann(anns_now, cat, roles={"TabItem"}, x_max=300)
            if not hit:
                notes.append({"stage": "category_click", "category": cat, "skipped": "tab_not_found"})
                continue
            click_rect_center(hit["rect"])
            time.sleep(0.8)
            categories_clicked.append(cat)
            press_alt_show()
            cap_state(f"cat_{ci:02d}_alt", alt_visible=True, extra={"category": cat})
            hide_menubar()
            time.sleep(0.2)
            print(f"[category] {ci:02d} {cat}", flush=True)

        # 2) 16 local Settings search queries, each captured with Alt menu bar visible
        if init_cats:
            anns_now = annotate_firefox(h, "prep_search")
            hit = find_ann(anns_now, init_cats[0], roles={"TabItem"}, x_max=300)
            if hit:
                click_rect_center(hit["rect"])
                time.sleep(0.7)
        edits = uia_edits(h)
        search_edit = pick_top_edit(edits)
        notes.append({"stage": "search", "n_edits": len(edits),
                      "edits_preview": [[e["text"], e["rect"]] for e in edits[:6]],
                      "picked": search_edit})
        if search_edit:
            click_rect_center(search_edit["rect"])
            time.sleep(0.5)
            for qi, q in enumerate(QUERIES):
                pyautogui.hotkey("ctrl", "a")
                pyautogui.write(q, interval=0.04)
                time.sleep(1.15)
                press_alt_show()
                cap_state(f"search_{qi:02d}_{q}_alt", alt_visible=True, extra={"query": q})
                hide_menubar()
                queries_done.append(q)
                print(f"[query] {qi:02d} {q}", flush=True)
            pyautogui.hotkey("ctrl", "a")
            pyautogui.press("backspace")
            time.sleep(1.0)
            press_alt_show()
            cap_state("search_cleared_alt", alt_visible=True, extra={"query": ""})
            hide_menubar()
        else:
            notes.append({"stage": "search", "skipped": "no_settings_search_edit_found"})

        # reset to first category before menu-open captures
        if init_cats:
            anns_now = annotate_firefox(h, "prep_menu_reset")
            hit = find_ann(anns_now, init_cats[0], roles={"TabItem"}, x_max=300)
            if hit:
                click_rect_center(hit["rect"])
                time.sleep(0.8)

        # 3) open each of 7 menus, capture with Alt visible, Esc (never click command)
        for target in MENU_LABELS:
            menu_open_attempted.append(target)
            press_alt_show()
            anns_m = annotate_firefox(h, "prep_menu_open")
            exp = MENU_EXPECT[target]
            exact = [a for a in anns_m if a["label"] == target and a["rect"] == exp]
            if not exact:
                notes.append({"stage": "menu_open", "target": target, "skipped": "exact_rect_not_found"})
                hide_menubar()
                continue
            click_rect_center(exact[0]["rect"])
            time.sleep(0.8)
            cap_state(f"menu_open_{target}", alt_visible=True, menu_open=True, extra={"menu": target})
            pyautogui.press("esc")
            time.sleep(0.5)
            hide_menubar()
            print(f"[menu_open] {target}", flush=True)

    except Exception as e:
        errors.append({"stage": "capture", "error": repr(e)})
        print(f"[capture err] {e!r}", flush=True)
    finally:
        try:
            own_pid_union |= (M673.get_firefox_pids() - base_pids)
        except Exception:
            pass
        try:
            killed = M673.kill_pids(M673.get_firefox_pids() - base_pids, marker=marker)
            time.sleep(0.8)
            rem = M673.get_firefox_pids() - base_pids
            if rem:
                M673.kill_pids(rem, marker=marker)
                time.sleep(0.6)
        except Exception as e:
            errors.append({"stage": "cleanup_kill", "error": repr(e)})
        try:
            shutil.rmtree(prof, ignore_errors=True)
        except Exception:
            pass
        try:
            pyautogui.press("esc")
        except Exception:
            pass
        time.sleep(0.4)

    remaining_delta = sorted(M673.get_firefox_pids() - base_pids)
    base_still = sorted(M673.get_firefox_pids() & base_pids)
    after_wins = visible_windows()
    own_visible = []
    for hh, info in after_wins.items():
        if info.get("pid") in own_pid_union or hh == h:
            own_visible.append({"hwnd": hh, **info})
        elif "mozilla" in (info.get("class") or "").lower() and hh not in before_wins and info.get("pid") not in base_pids:
            own_visible.append({"hwnd": hh, **info})
    nonown_new = []
    for hh, info in after_wins.items():
        if hh in before_wins:
            continue
        if info.get("pid") in own_pid_union or hh == h:
            continue
        if info.get("pid") in base_pids:
            continue
        nonown_new.append({"hwnd": hh, **info})
    temp_removed = not prof.exists()
    cleanup_ok = bool(len(remaining_delta) == 0 and temp_removed and len(own_visible) == 0)

    n_unique = len(screens)
    alt_screens = [r for r in screens if r.get("alt_visible")]
    all7_count = 0
    for r in screens:
        exact = {}
        for lab in MENU_LABELS:
            exp = MENU_EXPECT[lab]
            exact[lab] = any(a["label"] == lab and a["rect"] == exp for a in r["annotations"])
        r["menu_labels_exact"] = exact
        r["all7_exact"] = all(exact.values())
        if r["all7_exact"]:
            all7_count += 1
    menu_open_screens = [r for r in screens if r.get("menu_open")]
    menu_open_count = len(menu_open_screens)

    # chrome control clean rows: unique rect per screen across all screens
    chrome_rows = defaultdict(list)
    for r in screens:
        for lab in CONTROL_LABELS:
            rects = sorted({tuple(a["rect"]) for a in r["annotations"] if a["label"] == lab})
            if len(rects) == 1:
                chrome_rows[lab].append({"seq": r["seq"], "state": r["state"], "rect": list(rects[0])})
    chrome_counts = {lab: len(chrome_rows.get(lab, [])) for lab in CONTROL_LABELS}
    chrome_ok = all(chrome_counts[lab] >= 30 for lab in CONTROL_LABELS)
    privacy_all_ok = all(r.get("outside_black_verified") for r in screens)
    guard_violations = len(nonown_new)

    criteria = {
        "gate_m784_prereg_exists": True,
        "desktop_probe_2560x1440": True,
        "base_user_firefox_not_killed": bool(len(base_still) == len(base_pids)),
        "own_temp_profile_only": True,
        "unique_alt_screens_ge_30": bool(len(alt_screens) == n_unique and n_unique >= 30),
        "all_screens_all7_menu_labels_exact": bool(all7_count == n_unique and n_unique > 0),
        "menu_open_screens_ge_5": bool(menu_open_count >= 5),
        "chrome_controls_each_ge_30_clean_rows": bool(chrome_ok),
        "vocab_reused_m782_12": True,
        "privacy_mask_verified_all": privacy_all_ok,
        "cleanup_ok": cleanup_ok,
        "guard_violations_zero": bool(guard_violations == 0),
        "nonown_new_windows_zero": bool(len(nonown_new) == 0),
        "errors_empty": bool(len(errors) == 0),
    }
    verdict = "785-capture-ok" if all(criteria.values()) else "partial"
    res = {
        "status": "ok" if verdict == "785-capture-ok" else "partial",
        "verdict": verdict,
        "meta": {
            "note": ("M785 Firefox targeted Alt menu-bar capture round2 (8th app pilot recipe v2 stage 1; 1 collection "
                     "session; 0 training/0 live): own temp profile m785_ff_* + about:preferences; base user Firefox "
                     "pids never killed; own-window-outside black mask; local about:preferences only; UIA Settings "
                     "sidebar categories + local search 16 generic queries (cleared) + open 7 menus Esc (never click "
                     "command); ALL screens captured with Alt menu bar visible; reuse m782 V_ff=12; cleanup/guard."),
            "seconds": round(time.time() - t_all, 1),
            "state_version_before": state_v, "budget_before": budget,
            "desktop_probe_size": probe_size,
            "base_user_firefox_pids": sorted(base_pids),
            "base_still_present_after": base_still,
            "own_pid_union": sorted(own_pid_union),
            "killed_pids": killed,
            "remaining_delta_pids": remaining_delta,
            "temp_profile_prefix": PREFIX, "temp_profile_removed": temp_removed,
            "launch_seconds": launch_seconds,
            "window_title": title, "window_class": cls, "window_hwnd": h,
            "categories_clicked": categories_clicked,
            "queries_done": queries_done,
            "queries_planned": QUERIES,
            "menu_open_attempted": menu_open_attempted,
            "nav_checks": nav_checks,
            "n_unique_screens": n_unique,
            "n_alt_screens": len(alt_screens),
            "all7_exact_count": all7_count,
            "menu_open_count": menu_open_count,
            "skipped_duplicates": skipped_duplicates,
            "vocab_source": str(VOCAB_PATH.relative_to(ROOT)).replace("\\", "/"),
            "vocab": vocab,
            "chrome_counts": chrome_counts,
            "chrome_rows": dict(chrome_rows),
            "privacy_mask_verified_all": privacy_all_ok,
            "cleanup_ok": cleanup_ok,
            "own_visible_windows_after": own_visible,
            "nonown_new_windows": nonown_new,
            "guard_violations": guard_violations,
            "criteria": criteria,
            "notes": notes,
            "training_performed": False, "live_performed": False,
        },
        "screens": screens,
        "errors": errors,
        "summary": {
            "unique_screens": n_unique, "alt_screens": len(alt_screens),
            "all7_exact": all7_count, "menu_open": menu_open_count,
            "categories_clicked": len(categories_clicked), "queries_done": len(queries_done),
            "chrome_counts": chrome_counts, "privacy_all_ok": privacy_all_ok,
            "cleanup_ok": cleanup_ok, "guard_violations": guard_violations,
            "nonown_new_windows": len(nonown_new), "errors": errors,
        },
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} unique={n_unique} alt={len(alt_screens)} all7={all7_count} "
          f"menu_open={menu_open_count} cats={len(categories_clicked)} queries={len(queries_done)} "
          f"chrome={chrome_counts} privacy={privacy_all_ok} cleanup={cleanup_ok} guard={guard_violations} "
          f"nonown={len(nonown_new)} errors={len(errors)} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
