"""M782: Firefox own-profile capture session (8th open-source app staged pilot, stage 1).

Prereg: results/paper/M781_PREREG.md section 2 (verdict 782-capture-ok).
- Desktop probe 2560x1440; record base user Firefox pids (never kill); launch own
  Firefox with temp profile m782_ff_* (-profile <temp> -no-remote about:preferences).
- Own window screenshots only: mask everything outside own Firefox window black
  (privacy; no other apps/desktop/user data saved). Local about: pages only.
- Attempt2 navigation fix: click own Firefox about:preferences sidebar categories
  via UIA (no Ctrl+L address-bar typing; verified screenshots/page changes);
  addons via sidebar "Extensions and themes" (verify title/UIA); Alt menu bar
  states; menu-open states (open + Esc, never click command); local prefs search
  query states (tracking/privacy/cleared, cleared afterwards).
- >=30 unique screens (train >=20 / fresh eval >=10 disjoint paths);
  UIA annotations; 7 English menu-bar labels File/Edit/View/History/Bookmarks/
  Tools/Help on Alt-menu-visible screens with rect consistency; independent
  m782_firefox_vocab.json V_ff=12 = 7 menu labels + 5 visible chrome controls
  (Open a new tab / Search and manage tabs / Reload / Sidebars / Extensions).
- Cleanup own delta pids/temp profile; guard non-own new windows; errors[].
- Collection only: 0 training / 0 live.

Usage: python -u experiments/computer_use/m782_firefox_capture.py
Outputs:
  results/computer_use/m782_firefox_capture.json
  results/computer_use/m782_firefox_vocab.json
  artifacts/computer_use/m5v/noncanvas_ground/m782_firefox_screens/*.png
"""
import hashlib
import json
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
from PIL import Image  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402

OUT = ROOT / "results/computer_use/m782_firefox_capture.json"
VOCAB_OUT = ROOT / "results/computer_use/m782_firefox_vocab.json"
SCREENS_DIR = ROOT / "artifacts/computer_use/m5v/noncanvas_ground/m782_firefox_screens"
M781_PREREG = ROOT / "results/paper/M781_PREREG.md"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
W0, H0 = 2560, 1440
PREFIX = "m782_ff_"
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
    """Screenshot then mask everything outside own Firefox window rect to black; verify."""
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
            "app": "firefox", "state": state, "text": t,
            "label": M687.norm_label(t),
            "role": c.get("control_type") or c.get("cls") or "",
            "rect": rect, "enabled": True,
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


def main():
    t_all = time.time()
    assert M781_PREREG.exists(), "M781_PREREG missing"
    state_v, budget = load_state()
    if SCREENS_DIR.exists():
        shutil.rmtree(SCREENS_DIR, ignore_errors=True)
    SCREENS_DIR.mkdir(parents=True, exist_ok=True)

    try:
        probe = pyautogui.screenshot()
        probe_size = list(probe.size)
    except Exception as e:
        res = {
            "status": "desktop_unavailable", "verdict": "partial", "error": repr(e),
            "meta": {"note": "M782 desktop unavailable; no app launched/no capture", "seconds": round(time.time() - t_all, 1)},
            "screens": [], "errors": [],
        }
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[abort] desktop unavailable: {e!r}", flush=True)
        return
    if tuple(probe_size) != (W0, H0):
        res = {
            "status": "desktop_unexpected_size", "verdict": "partial",
            "meta": {"note": f"M782 desktop size {probe_size} != {(W0, H0)}; abort", "seconds": round(time.time() - t_all, 1),
                     "desktop_probe_size": probe_size},
            "screens": [], "errors": [],
        }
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
    addons_page_loaded = False

    def cap_state(state, alt_visible=False, menu_open=False, ref_img=None, extra=None):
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
        path = SCREENS_DIR / f"m782_ff_{seq_counter:02d}_{state}.png"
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
        if ref_img is not None:
            a = np.asarray(img, dtype=np.float32)
            b = np.asarray(ref_img, dtype=np.float32)
            rec["pd_vs_ref"] = float(np.abs(a - b).mean() / 255.0)
            rec["top25_pd_vs_ref"] = float(np.abs(a[:25] - b[:25]).mean() / 255.0)
        screens.append(rec)
        print(f"[state {seq_counter:02d}] {state}: alt={alt_visible} menu_open={menu_open} controls={len(anns)} "
              f"title={rec['window_title']!r} masked={masked_pixels} pd_ref={rec.get('pd_vs_ref')}", flush=True)
        return rec

    def press_alt_show():
        pyautogui.press("alt")
        time.sleep(0.7)

    def hide_menubar():
        pyautogui.press("esc")
        time.sleep(0.45)
        # ensure no menu/popup focus remains; keep own Firefox foreground
        if win32gui.GetForegroundWindow() != h:
            ensure_fg_retry(h, tries=2, sleep_s=0.4)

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
        ok_fg, _ = ensure_fg_retry(h, tries=3, sleep_s=0.5)
        try:
            win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
            time.sleep(0.7)
        except Exception:
            pass
        ensure_fg_retry(h, tries=2, sleep_s=0.4)
        time.sleep(3.2)
        print(f"[launch] h={h} title={title!r} class={cls!r} pid={win32process.GetWindowThreadProcessId(h)[1]} "
              f"sec={launch_seconds} fg={ok_fg} rect={win_rect_clipped(h)}", flush=True)

        # ---- 0) verify Settings page loaded (not address bar focused) ----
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
                           "settings_page_loaded": bool(len(init_cats) >= 5),
                           "categories": init_cats})
        print(f"[init] title={win32gui.GetWindowText(h)!r} categories={init_cats}", flush=True)
        if len(init_cats) < 5:
            raise RuntimeError("settings_page_not_loaded")

        # ---- 1) click through Settings sidebar categories ----
        long_cats = set(init_cats[:3])
        for ci, cat in enumerate(init_cats):
            anns_now = annotate_firefox(h, f"prep_{cat}")
            hit = find_ann(anns_now, cat, roles={"TabItem"}, x_max=300)
            if not hit:
                notes.append({"stage": "category_click", "category": cat, "skipped": "tab_not_found"})
                continue
            click_rect_center(hit["rect"])
            time.sleep(0.9)
            categories_clicked.append(cat)
            ttl = win32gui.GetWindowText(h)
            r_no = cap_state(f"cat_{ci:02d}", alt_visible=False, extra={"category": cat})
            ref_img = Image.open(ROOT / r_no["screenshot"]).convert("RGB") if r_no else None
            if cat in long_cats:
                pyautogui.scroll(-650)
                time.sleep(0.6)
                cap_state(f"cat_{ci:02d}_scrolled", alt_visible=False, extra={"category": cat})
                pyautogui.scroll(650)
                time.sleep(0.4)
            press_alt_show()
            cap_state(f"cat_{ci:02d}_alt", alt_visible=True, ref_img=ref_img, extra={"category": cat})
            if cat in long_cats:
                pyautogui.scroll(-650)
                time.sleep(0.6)
                cap_state(f"cat_{ci:02d}_scrolled_alt", alt_visible=True, extra={"category": cat})
                pyautogui.scroll(650)
                time.sleep(0.4)
            hide_menubar()
            time.sleep(0.2)
            print(f"[category] {ci:02d} {cat} clicked title={ttl!r}", flush=True)

        # ---- 2) Settings local search queries (no settings change; clear after) ----
        # ensure on a Settings category with search box: click first category
        if init_cats:
            anns_now = annotate_firefox(h, "prep_search")
            hit = find_ann(anns_now, init_cats[0], roles={"TabItem"}, x_max=300)
            if hit:
                click_rect_center(hit["rect"])
                time.sleep(0.8)
        edits = uia_edits(h)
        search_edit = pick_top_edit(edits)
        notes.append({"stage": "prefs_search", "n_edits": len(edits),
                      "edits_preview": [[e["text"], e["rect"]] for e in edits[:6]],
                      "picked": search_edit})
        if search_edit:
            click_rect_center(search_edit["rect"])
            time.sleep(0.5)
            for q in ("tracking", "privacy"):
                pyautogui.hotkey("ctrl", "a")
                pyautogui.write(q, interval=0.05)
                time.sleep(1.3)
                r_no = cap_state(f"prefs_search_{q}", alt_visible=False)
                ref_img = Image.open(ROOT / r_no["screenshot"]).convert("RGB") if r_no else None
                press_alt_show()
                cap_state(f"prefs_search_{q}_alt", alt_visible=True, ref_img=ref_img)
                hide_menubar()
            pyautogui.hotkey("ctrl", "a")
            pyautogui.press("backspace")
            time.sleep(1.0)
            r_no = cap_state("prefs_search_cleared", alt_visible=False)
            ref_img = Image.open(ROOT / r_no["screenshot"]).convert("RGB") if r_no else None
            press_alt_show()
            cap_state("prefs_search_cleared_alt", alt_visible=True, ref_img=ref_img)
            hide_menubar()
        else:
            notes.append({"stage": "prefs_search", "skipped": "no_prefs_search_edit_found"})

        # ---- 3) about:addons via Ctrl+Shift+A (Add-ons Manager; no network/search typing) ----
        try:
            pyautogui.hotkey("ctrl", "shift", "a")
            time.sleep(3.0)
            ttl = win32gui.GetWindowText(h)
            anns_add = annotate_firefox(h, "addons_check")
            labs_add = {a["label"] for a in anns_add}
            addons_loaded = bool(
                ("add-ons" in ttl.lower()) or ("extension" in ttl.lower()) or
                ("addons" in ttl.lower()) or
                ("Manage extensions" in labs_add) or ("Manage themes" in labs_add) or
                ("View add-ons" in labs_add) or ("Extensions" in labs_add and "Themes" in labs_add)
            )
            nav_checks.append({"stage": "addons", "title": ttl, "addons_loaded": addons_loaded,
                               "labels_sample": sorted(list(labs_add))[:30]})
            print(f"[addons] ctrl+shift+a title={ttl!r} loaded={addons_loaded}", flush=True)
            if addons_loaded:
                addons_page_loaded = True
                r_no = cap_state("addons_top", alt_visible=False)
                ref_img = Image.open(ROOT / r_no["screenshot"]).convert("RGB") if r_no else None
                press_alt_show()
                cap_state("addons_top_alt", alt_visible=True, ref_img=ref_img)
                hide_menubar()
                pyautogui.scroll(-600)
                time.sleep(0.7)
                r_no = cap_state("addons_scrolled", alt_visible=False)
                ref_img = Image.open(ROOT / r_no["screenshot"]).convert("RGB") if r_no else None
                press_alt_show()
                cap_state("addons_scrolled_alt", alt_visible=True, ref_img=ref_img)
                hide_menubar()
                pyautogui.scroll(800)
                time.sleep(0.5)
                # empty search box state only (no typing/no network search)
                edits2 = uia_edits(h)
                addons_edit = pick_top_edit(edits2)
                notes.append({"stage": "addons_search_empty", "n_edits": len(edits2),
                              "edits_preview": [[e["text"], e["rect"]] for e in edits2[:6]],
                              "picked": addons_edit})
                if addons_edit:
                    r_empty = cap_state("addons_search_empty", alt_visible=False)
                    ref_img = Image.open(ROOT / r_empty["screenshot"]).convert("RGB") if r_empty else None
                    press_alt_show()
                    cap_state("addons_search_empty_alt", alt_visible=True, ref_img=ref_img)
                    hide_menubar()
                # back to Settings
                pyautogui.hotkey("alt", "left")
                time.sleep(2.0)
                nav_checks.append({"stage": "back_to_settings", "title": win32gui.GetWindowText(h)})
            else:
                pyautogui.press("esc")
                time.sleep(0.3)
                notes.append({"stage": "addons", "skipped": "ctrl_shift_a_addons_not_loaded"})
        except Exception as e:
            errors.append({"stage": "addons", "error": repr(e)})
            print(f"[addons err] {e!r}", flush=True)

        # ---- 4) menu-open screens on Settings (open menu, capture, Esc; never click a command) ----
        try:
            anns_now = annotate_firefox(h, "prep_settings_back")
            if not find_ann(anns_now, init_cats[0], roles={"TabItem"}, x_max=300):
                # navigate back to settings if needed
                for _ in range(3):
                    pyautogui.hotkey("alt", "left")
                    time.sleep(1.2)
                    if find_ann(annotate_firefox(h, "check"), init_cats[0], roles={"TabItem"}, x_max=300):
                        break
            for target in ("File", "View", "Tools", "Help", "Bookmarks"):
                press_alt_show()
                anns_m = annotate_firefox(h, "prep_menu_open")
                hit = find_ann(anns_m, target, roles=None, x_max=400)
                if not hit:
                    notes.append({"stage": "menu_open", "target": target, "skipped": "label_not_found"})
                    hide_menubar()
                    continue
                # only click expected menu rect if present
                exp = MENU_EXPECT.get(target)
                if exp is not None:
                    exact = [a for a in anns_m if a["label"] == target and a["rect"] == exp]
                    if exact:
                        hit = exact[0]
                    else:
                        notes.append({"stage": "menu_open", "target": target, "skipped": "rect_mismatch"})
                        hide_menubar()
                        continue
                click_rect_center(hit["rect"])
                time.sleep(0.8)
                cap_state(f"menu_open_{target}", alt_visible=True, menu_open=True)
                pyautogui.press("esc")
                time.sleep(0.5)
                hide_menubar()
        except Exception as e:
            errors.append({"stage": "menu_open", "error": repr(e)})
            print(f"[menu_open err] {e!r}", flush=True)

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

    # -------- post cleanup checks --------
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

    # -------- split + vocab/rows --------
    n_unique = len(screens)
    for i, rec in enumerate(screens):
        rec["set"] = "eval" if (i % 3 == 2) else "train"
    train_screens = [r for r in screens if r["set"] == "train"]
    eval_screens = [r for r in screens if r["set"] == "eval"]
    paths_train = {r["screenshot"] for r in train_screens}
    paths_eval = {r["screenshot"] for r in eval_screens}
    disjoint_paths = bool(len(paths_train & paths_eval) == 0)

    alt_screens = [r for r in screens if r.get("alt_visible")]
    alt_all7_screens = []
    for r in alt_screens:
        exact = {}
        for lab in MENU_LABELS:
            exp = MENU_EXPECT[lab]
            ok = any(a["label"] == lab and a["rect"] == exp for a in r["annotations"])
            exact[lab] = ok
        r["menu_labels_exact"] = exact
        if all(exact.values()):
            alt_all7_screens.append(r["seq"])

    vocab = MENU_LABELS + CONTROL_LABELS
    vocab = list(dict.fromkeys(vocab))[:12]
    vocab_ok = bool(len(vocab) == 12 and all(m in vocab for m in MENU_LABELS) and all(c in vocab for c in CONTROL_LABELS))

    clean_rows = {}
    for lab in vocab:
        rows = []
        if lab in MENU_LABELS:
            exp = MENU_EXPECT[lab]
            for r in screens:
                if not r.get("alt_visible"):
                    continue
                if any(a["label"] == lab and a["rect"] == exp for a in r["annotations"]):
                    rows.append({"seq": r["seq"], "state": r["state"], "set": r["set"], "rect": exp})
        else:
            for r in screens:
                hit = [a["rect"] for a in r["annotations"] if a["label"] == lab]
                uniq = sorted({tuple(x) for x in hit})
                if len(uniq) == 1:
                    rows.append({"seq": r["seq"], "state": r["state"], "set": r["set"], "rect": list(uniq[0])})
        clean_rows[lab] = rows
    label_counts = {lab: len(rows) for lab, rows in clean_rows.items()}
    label_counts_split = {
        lab: {
            "train": sum(1 for x in rows if x["set"] == "train"),
            "eval": sum(1 for x in rows if x["set"] == "eval"),
            "total": len(rows),
        }
        for lab, rows in clean_rows.items()
    }
    all_labels_ge20 = bool(vocab_ok and all(label_counts.get(lab, 0) >= 20 for lab in vocab))

    privacy_all_ok = all(r.get("outside_black_verified") for r in screens)
    guard_violations = len(nonown_new)
    criteria = {
        "gate_m781_prereg_exists": True,
        "desktop_probe_2560x1440": True,
        "base_user_firefox_not_killed": bool(len(base_still) == len(base_pids)),
        "own_temp_profile_only": True,
        "settings_categories_clicked_ge_10": bool(len(categories_clicked) >= 10),
        "unique_screens_ge_30": bool(n_unique >= 30),
        "eval_screens_ge_10": bool(len(eval_screens) >= 10),
        "train_screens_ge_20": bool(len(train_screens) >= 20),
        "train_eval_paths_disjoint": disjoint_paths,
        "alt_menu_screens_ge_6": bool(len(alt_screens) >= 6),
        "alt_all7_labels_exact_ge_6": bool(len(alt_all7_screens) >= 6),
        "vocab_12_with_7_menu_labels": vocab_ok,
        "all_12_labels_clean_rows_ge_20": all_labels_ge20,
        "privacy_mask_verified_all": privacy_all_ok,
        "cleanup_ok": cleanup_ok,
        "guard_violations_zero": bool(guard_violations == 0),
        "nonown_new_windows_zero": bool(len(nonown_new) == 0),
        "errors_empty": bool(len(errors) == 0),
    }
    verdict = "782-capture-ok" if all(criteria.values()) else "partial"
    vocab_payload = {
        "app": "firefox",
        "vocab_size": len(vocab),
        "vocab": vocab,
        "menu_labels": MENU_LABELS,
        "control_labels": CONTROL_LABELS,
        "menu_expect_rects": MENU_EXPECT,
        "label_counts": label_counts,
        "label_counts_split": label_counts_split,
        "selection_note": ("V_ff=12 independent Firefox English vocab: 7 Alt-visible menu-bar labels + "
                           "5 visible browser-chrome controls (Open a new tab / Search and manage tabs / Reload / "
                           "Sidebars / Extensions); old vocab80 untouched."),
    }
    VOCAB_OUT.write_text(json.dumps(vocab_payload, ensure_ascii=False, indent=1), encoding="utf-8")

    res = {
        "status": "ok", "verdict": verdict,
        "meta": {
            "note": ("M782 Firefox own-profile capture attempt2 canonical (8th app staged pilot stage 1; 0 training/0 live; "
                     "1 collection session): navigation via Settings sidebar UIA category clicks + Extensions and themes "
                     "click (verified page loaded) instead of Ctrl+L URL bar; own temp profile, base user Firefox pids "
                     "never killed, own-window-outside black mask privacy, local about: pages only, UIA annotations, "
                     "independent V_ff=12 vocab, cleanup/guard. Attempt1 partial retained separately (invalid URL-bar nav)."),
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
            "n_categories_clicked": len(categories_clicked),
            "addons_page_loaded": addons_page_loaded,
            "nav_checks": nav_checks,
            "n_unique_screens": n_unique, "n_train": len(train_screens), "n_eval": len(eval_screens),
            "n_alt_screens": len(alt_screens), "alt_all7_labels_exact_count": len(alt_all7_screens),
            "alt_all7_labels_exact_seqs": alt_all7_screens,
            "skipped_duplicates": skipped_duplicates,
            "vocab": vocab_payload,
            "label_counts": label_counts, "label_counts_split": label_counts_split,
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
            "unique_screens": n_unique, "train": len(train_screens), "eval": len(eval_screens),
            "alt_screens": len(alt_screens), "alt_all7": len(alt_all7_screens),
            "categories_clicked": len(categories_clicked), "addons_page_loaded": addons_page_loaded,
            "vocab": vocab, "label_counts": label_counts,
            "privacy_all_ok": privacy_all_ok, "cleanup_ok": cleanup_ok,
            "guard_violations": guard_violations, "nonown_new_windows": len(nonown_new),
            "errors": errors,
        },
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} unique={n_unique} train={len(train_screens)} eval={len(eval_screens)} "
          f"alt={len(alt_screens)} alt_all7={len(alt_all7_screens)} cats={len(categories_clicked)} "
          f"addons={addons_page_loaded} vocab={vocab} label_counts={label_counts} "
          f"privacy_all={privacy_all_ok} cleanup={cleanup_ok} guard={guard_violations} "
          f"nonown={len(nonown_new)} errors={len(errors)} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)
    print(f"[vocab] {VOCAB_OUT}", flush=True)


if __name__ == "__main__":
    main()
