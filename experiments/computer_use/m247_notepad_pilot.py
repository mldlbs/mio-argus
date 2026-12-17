"""M247: cross-app environment-feedback pilot on Notepad (Chinese UI menus 文件/编辑/查看).

Prereg: results/paper/M247_PREREG.md
UIA-only candidate pool from cached Notepad window wrapper; 3 menus x2 trials;
verify menu opened via full-screen pixel diff / UIA MenuItem increase, Esc restore, terminate launched Notepad only.
"""
import json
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
from pywinauto import Desktop  # noqa: E402

import candidate_bench as cb  # noqa: E402
import m220_paraphrase_policy as M20  # noqa: E402
import m236_dialog_scoped_close as M36  # noqa: E402

OUT = ROOT / "results/computer_use/m247_notepad_pilot.json"
MENUS = ["文件", "编辑", "查看"]
TRIALS_PER_MENU = 2
TYPES = ("Button", "CheckBox", "ToolButton", "MenuItem", "TabItem", "Edit",
         "ListItem", "TreeItem", "RadioButton", "ComboBox", "SplitButton")
PIX_CHANGE = 0.05
PIX_RESTORE = 0.05


def notepad_pids():
    pids = set()
    try:
        import psutil
        for p0 in psutil.process_iter(["pid", "name"]):
            if "notepad" in (p0.info.get("name") or "").lower():
                pids.add(p0.info["pid"])
    except Exception:
        pass
    return pids


def terminate_new_notepad(before_pids):
    try:
        import psutil
        for p0 in psutil.process_iter(["pid", "name"]):
            if "notepad" in (p0.info.get("name") or "").lower() and p0.info["pid"] not in before_pids:
                try:
                    p0.terminate()
                except Exception:
                    pass
    except Exception:
        pass


def find_notepad_window(before_pids, timeout=20):
    t0 = time.time()
    new_pids = set()
    while time.time() - t0 < timeout:
        try:
            cur = notepad_pids()
            new_pids = cur - before_pids
        except Exception:
            new_pids = set()
        for w in Desktop(backend="uia").windows(visible_only=True):
            try:
                pid = w.element_info.process_id
                if pid not in new_pids:
                    continue
                title = w.window_text() or ""
                cls = w.element_info.class_name or ""
                r = w.rectangle()
                if r.width() > 200 and r.height() > 100 and ("notepad" in cls.lower() or "notepad" in title.lower() or "记事本" in title):
                    return w, new_pids, title, cls
            except Exception:
                continue
        time.sleep(0.5)
    return None, new_pids, None, None


def capture_uia(win):
    t0 = time.perf_counter()
    out = []
    seen = set()
    for ct in TYPES:
        try:
            elems = win.descendants(control_type=ct)
        except Exception:
            elems = []
        for c in elems:
            try:
                t = (c.window_text() or "").strip()
                if not t:
                    continue
                r = c.rectangle()
                if r.width() < 4 or r.height() < 4:
                    continue
                box = [int(r.left), int(r.top), int(r.width()), int(r.height())]
                key = (t, tuple(box))
                if key in seen:
                    continue
                seen.add(key)
                out.append({"text": t, "rect": box, "cls": ct, "control_type": ct,
                            "class_name": c.element_info.class_name or "",
                            "path": "", "enabled": bool(c.is_enabled()), "kind": "uia",
                            "shortcut": "", "objectName": ""})
            except Exception:
                continue
    cands = cb.dedupe(out, [2560, 1440])
    n_menu = sum(1 for a in cands if (a.get("control_type") or "") == "MenuItem")
    return cands, n_menu, (time.perf_counter() - t0) * 1000.0


def score_click(model, mu, sd, idf, cands, menu):
    instr = f"Click the '{menu}' menuitem"
    target = M20.clean_text(menu).lower()
    t0 = time.perf_counter()
    bi, li, ph = M20.score(model, mu, sd, idf, cands, instr)
    score_ms = (time.perf_counter() - t0) * 1000.0
    top = cands[bi]
    lex = cands[li]
    txt = (top.get("text") or "").strip()
    clean = M36.norm_btn_text(txt)
    r = top.get("rect") or [0, 0, 0, 0]
    cx = float(r[0]) + float(r[2]) / 2.0
    cy = float(r[1]) + float(r[3]) / 2.0
    sel = (clean == target)
    safe = (clean == target) and bool(top.get("enabled", True)) and (0 <= cx < 2560 and 0 <= cy < 1440)
    clicked = False
    if safe:
        pyautogui.moveTo(cx, cy, duration=0.05)
        pyautogui.click(cx, cy)
        clicked = True
    return {"instruction": instr, "n_cands": len(cands), "model_top1_text": txt,
            "model_top1_rect": r, "top_enabled": top.get("enabled"),
            "top_class": top.get("class_name"), "top_control_type": top.get("control_type"),
            "click_point": [round(cx, 1), round(cy, 1)], "score_ms": round(score_ms, 2),
            "selected_correct": sel, "safe": safe, "clicked": clicked,
            "lexical2_top1_text": (lex.get("text") or "").strip()}


def pixdiff(a, b):
    if a.shape != b.shape:
        return 999.0
    return float(np.abs(a - b).mean())


def main():
    t_all = time.time()
    before = notepad_pids()
    print("[notepad] existing pids", before, flush=True)
    p = None
    try:
        p = subprocess.Popen(["notepad.exe"])
        win, new_pids, title, cls = find_notepad_window(before, timeout=20)
        if win is None:
            res = {"status": "blocked", "error": "notepad window not found", "before_pids": list(before)}
            OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
            print("[blocked] notepad window not found", flush=True)
            return 2
        print(f"[notepad] window title={title!r} cls={cls} new_pids={new_pids}", flush=True)
        try:
            win.set_focus()
        except Exception:
            pass
        time.sleep(0.6)
        model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
        print(f"[model] rows={n_rows} variants={n_variants}", flush=True)

        trials = []
        aborted = False
        for menu in MENUS:
            for k in range(TRIALS_PER_MENU):
                ti = len(trials) + 1
                t_tr = time.time()
                pyautogui.press("esc")
                time.sleep(0.3)
                try:
                    win.set_focus()
                except Exception:
                    pass
                time.sleep(0.3)
                base_cands, base_n_menu, base_obs_ms = capture_uia(win)
                base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}
                base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                res1 = score_click(model, mu, sd, idf, base_cands, menu)
                pd_after = None
                n_menu_after = None
                uia_added = None
                menu_open = False
                after_keys = base_keys
                if res1["clicked"]:
                    time.sleep(0.8)
                    after_cands, n_menu_after, after_obs_ms = capture_uia(win)
                    after_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after_cands}
                    uia_added = len(after_keys - base_keys)
                    after_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                    pd_after = pixdiff(after_shot, base_shot)
                    menu_open = bool(pd_after > PIX_CHANGE or n_menu_after > base_n_menu)
                else:
                    after_obs_ms = None
                # close menu with Esc up to 2 times
                pyautogui.press("esc")
                time.sleep(0.3)
                pyautogui.press("esc")
                time.sleep(0.4)
                rest_cands, n_menu_rest, _ = capture_uia(win)
                rest_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in rest_cands}
                rest_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                pd_restore = pixdiff(rest_shot, base_shot)
                key_diff_restore = len(base_keys ^ rest_keys)
                restored = bool(pd_restore < PIX_RESTORE)
                full_ok = bool(res1["selected_correct"] and res1["safe"] and res1["clicked"] and
                               menu_open and restored)
                row = {
                    "trial": ti, "menu": menu, "trial_in_menu": k + 1,
                    "base_n_cands": len(base_cands), "base_n_menuitem": base_n_menu,
                    "base_obs_ms": round(base_obs_ms, 2),
                    "after_obs_ms": round(after_obs_ms, 2) if after_obs_ms is not None else None,
                    "n_menu_after": n_menu_after, "uia_key_added": uia_added,
                    "first": res1,
                    "pixel_diff_after": None if pd_after is None else round(pd_after, 4),
                    "menu_open_verified": menu_open,
                    "pixel_diff_restore": round(pd_restore, 4),
                    "key_symdiff_restore": key_diff_restore,
                    "n_menu_restore": n_menu_rest,
                    "restored": restored, "full_success": full_ok,
                    "trial_seconds": round(time.time() - t_tr, 2),
                }
                trials.append(row)
                print(f"[{ti}/6 {menu}#{k+1}] top={res1['model_top1_text']!r} cls={res1['top_class']}/{res1['top_control_type']} "
                      f"rect={res1['model_top1_rect']} sel={res1['selected_correct']} clicked={res1['clicked']} | "
                      f"pd_after={row['pixel_diff_after']} nmenu {base_n_menu}->{n_menu_after} uia_added={uia_added} "
                      f"open={menu_open} | pd_restore={row['pixel_diff_restore']} restored={restored} OK={full_ok}",
                      flush=True)
                if not restored:
                    print("[abort] notepad menu restore failed; stopping remaining trials", flush=True)
                    aborted = True
                    break
            if aborted:
                break
        n = len(trials)
        succ = sum(1 for t in trials if t["full_success"])
        rest = sum(1 for t in trials if t["restored"])
        if rest != n or succ <= 3:
            verdict = "fail"
        elif succ >= 5:
            verdict = "strong"
        elif succ == 4:
            verdict = "partial"
        else:
            verdict = "fail"
        res = {
            "status": "ok" if not aborted else "aborted_restore_failed",
            "meta": {
                "notepad_window_title": title, "notepad_window_class": cls,
                "new_notepad_pids": sorted(new_pids), "existing_pids": sorted(before),
                "menus": MENUS, "trials_per_menu": TRIALS_PER_MENU, "n_trials": n,
                "pixel_change_threshold": PIX_CHANGE, "pixel_restore_threshold": PIX_RESTORE,
                "uia_types": list(TYPES), "model_params": 7745,
                "seconds": round(time.time() - t_all, 1),
                "note": "cross-app Notepad Chinese menus UIA-only; exact accessible menu labels; open verify via pixel diff/MenuItem count; Esc restore; launched Notepad terminated without saving",
            },
            "summary": {
                "n": n, "full_success": succ, "restored": rest, "verdict": verdict,
                "strong_ge_5_of_6": bool(succ >= 5 and rest == n),
                "partial_4_of_6": bool(succ == 4 and rest == n),
                "fail_le_3_of_6": bool(succ <= 3 or rest != n),
            },
            "trials": trials,
        }
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
        print(f"[out] {OUT}", flush=True)
        return 0
    finally:
        try:
            pyautogui.press("esc")
        except Exception:
            pass
        terminate_new_notepad(before)
        time.sleep(0.5)
        print("[cleanup] terminated new notepad processes only; existing pids untouched", flush=True)


if __name__ == "__main__":
    sys.exit(main())
