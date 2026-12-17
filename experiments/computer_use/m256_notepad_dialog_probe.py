"""M256 blocking-instrument diagnostic probe for Notepad 文件->页面设置 dialog.

Prereg: results/paper/M256_PREREG.md
1 fresh-process trial; NO model (0 training); direct UIA exact click on 文件 then 页面设置;
broad observation: all visible desktop top-level windows (all processes), full main-window
UIA descendants, screenshots; unconditional Esc up to 2 times; cleanup only new pid.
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

import m247_notepad_pilot as M247  # noqa: E402
import m248_notepad_fresh_process as M248  # noqa: E402

OUT = ROOT / "results/computer_use/m256_notepad_dialog_probe.json"
TMP = Path(r"C:\Users\gf191\AppData\Local\Temp\opencode")
DIALOG_BUTTON_TEXTS = ("确定", "取消", "应用", "帮助", "关闭", "OK", "Cancel", "Apply", "Help")


def handle_of(w):
    for attr in ("handle",):
        try:
            h = getattr(w, attr)
            if h:
                return int(h)
        except Exception:
            pass
    try:
        return int(w.element_info.handle)
    except Exception:
        return None


def enum_all_windows():
    out = []
    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            r = w.rectangle()
            if r.width() < 30 or r.height() < 20:
                continue
            ei = w.element_info
            pid = int(ei.process_id)
            pname = ""
            try:
                import psutil
                p = psutil.Process(pid)
                pname = p.name()
            except Exception:
                pass
            out.append({
                "pid": pid, "process": pname,
                "title": w.window_text() or "",
                "class_name": ei.class_name or "",
                "handle": handle_of(w),
                "rect": [int(r.left), int(r.top), int(r.width()), int(r.height())],
            })
        except Exception:
            continue
    return out


def uia_all(win, cap=4000):
    out = []
    try:
        elems = win.descendants()
    except Exception:
        elems = []
    for c in elems:
        if len(out) >= cap:
            break
        try:
            e = c.element_info
            r = c.rectangle()
            txt = (c.window_text() or "").strip()
            out.append({
                "control_type": getattr(e, "control_type_name", "") or "",
                "class_name": e.class_name or "",
                "automation_id": getattr(e, "automation_id", "") or "",
                "text": txt,
                "rect": [int(r.left), int(r.top), int(r.width()), int(r.height())],
                "enabled": bool(c.is_enabled()),
            })
        except Exception:
            continue
    return out


def uia_keys(cands):
    return {(a["control_type"], a["text"], tuple(a["rect"])) for a in cands}


def uia_diff(base, cur):
    bk = uia_keys(base)
    ck = uia_keys(cur)
    added = ck - bk
    removed = bk - ck
    added_samples = [a for a in cur if (a["control_type"], a["text"], tuple(a["rect"])) in added]
    removed_samples = [a for a in base if (a["control_type"], a["text"], tuple(a["rect"])) in removed]
    return {
        "n_added": len(added), "n_removed": len(removed),
        "added_text_samples": [{"control_type": a["control_type"], "text": a["text"],
                                "rect": a["rect"], "enabled": a["enabled"]} for a in added_samples[:80]],
        "removed_text_samples": [{"control_type": a["control_type"], "text": a["text"],
                                  "rect": a["rect"]} for a in removed_samples[:40]],
    }


def win_diff(base, cur):
    def key(w):
        return (w.get("pid"), w.get("title"), w.get("class_name"), tuple(w.get("rect") or []), w.get("handle"))
    bk = {key(w) for w in base}
    ck = {key(w) for w in cur}
    added = [w for w in cur if key(w) not in bk]
    removed = [w for w in base if key(w) not in ck]
    return {"n_added": len(added), "n_removed": len(removed),
            "added_windows": added, "removed_windows": removed}


def shot():
    return np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)


def find_uia_by_text(win, target, only_control_type=None):
    try:
        elems = win.descendants()
    except Exception:
        elems = []
    matches = []
    for c in elems:
        try:
            e = c.element_info
            ct = getattr(e, "control_type_name", "") or ""
            if only_control_type and ct != only_control_type:
                continue
            if (c.window_text() or "").strip() == target:
                r = c.rectangle()
                matches.append({"wrapper": c, "control_type": ct,
                                "class_name": e.class_name or "",
                                "rect": [int(r.left), int(r.top), int(r.width()), int(r.height())],
                                "enabled": bool(c.is_enabled())})
        except Exception:
            continue
    return matches


def observed_state(win, names):
    win_all = enum_all_windows()
    uia = uia_all(win)
    img = shot()
    return {"windows": win_all, "uia": uia, "img": img}


def main():
    t_all = time.time()
    before = M247.notepad_pids()
    p = subprocess.Popen(["notepad.exe"])
    win, new_pids, title, cls = M247.find_notepad_window(before, timeout=20)
    if win is None:
        res = {"status": "launch_failed", "new_pids": sorted(new_pids)}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[launch_failed]", sorted(new_pids), flush=True)
        return
    try:
        win.set_focus()
    except Exception:
        pass
    time.sleep(0.8)
    main_handle = handle_of(win)
    main_rect = win.rectangle()
    main_info = {"title": title, "class_name": cls, "handle": main_handle,
                 "rect": [int(main_rect.left), int(main_rect.top), int(main_rect.width()), int(main_rect.height())]}
    print(f"[main] {main_info} new_pids={sorted(new_pids)}", flush=True)

    base = observed_state(win, "base")
    try:
        pyautogui.screenshot().save(str(TMP / "m256_base.png"))
    except Exception:
        pass
    print(f"[base] windows={len(base['windows'])} uia={len(base['uia'])}", flush=True)

    # Click 文件 exact UIA
    file_matches = find_uia_by_text(win, "文件")
    file_click = {"matched": len(file_matches), "chosen": None, "clicked": False}
    # prefer MenuItem/MenuBarItem-ish match (smallest rect area? choose control_type MenuItem if exists)
    if file_matches:
        prefer = [m for m in file_matches if "Menu" in (m.get("control_type") or "")]
        chosen = (prefer or file_matches)[0]
        file_click["chosen"] = {"control_type": chosen["control_type"], "class_name": chosen["class_name"],
                                "rect": chosen["rect"], "enabled": chosen["enabled"]}
        r = chosen["rect"]
        cx, cy = r[0] + r[2] / 2.0, r[1] + r[3] / 2.0
        pyautogui.moveTo(cx, cy, duration=0.05)
        pyautogui.click(cx, cy)
        file_click["clicked"] = True
        file_click["click_point"] = [round(cx, 1), round(cy, 1)]
    time.sleep(0.8)
    open_state = observed_state(win, "open")
    try:
        pyautogui.screenshot().save(str(TMP / "m256_open.png"))
    except Exception:
        pass
    open_diff_vs_base = {
        "pd": round(M247.pixdiff(open_state["img"], base["img"]), 4),
        "windows": win_diff(base["windows"], open_state["windows"]),
        "uia": uia_diff(base["uia"], open_state["uia"]),
    }
    segment = 0
    # menu items currently visible in UIA
    menu_items_after_open = [a for a in open_state["uia"] if a["control_type"] == "MenuItem"]
    print(f"[open] pd={open_diff_vs_base['pd']} menu_items={len(menu_items_after_open)} "
          f"uia_added={open_diff_vs_base['uia']['n_added']}", flush=True)

    # Find 页面设置 in currently opened UIA descendants
    ps_matches = find_uia_by_text(win, "页面设置")
    ps_click = {"matched": len(ps_matches), "chosen": None, "clicked": False}
    chosen_ps = None
    if ps_matches:
        # prefer smaller/previously MenuFlyoutItem; choose any enabled match (prefer MenuItem)
        prefer = [m for m in ps_matches if m["enabled"] and "Menu" in (m.get("control_type") or "")]
        chosen_ps = (prefer or ps_matches)[0]
        ps_click["chosen"] = {"control_type": chosen_ps["control_type"],
                              "class_name": chosen_ps["class_name"],
                              "rect": chosen_ps["rect"], "enabled": chosen_ps["enabled"]}
        r = chosen_ps["rect"]
        cx, cy = r[0] + r[2] / 2.0, r[1] + r[3] / 2.0
        pyautogui.moveTo(cx, cy, duration=0.05)
        pyautogui.click(cx, cy)
        ps_click["clicked"] = True
        ps_click["click_point"] = [round(cx, 1), round(cy, 1)]
    time.sleep(1.2)
    click_state = observed_state(win, "after_click")
    try:
        pyautogui.screenshot().save(str(TMP / "m256_after_click.png"))
    except Exception:
        pass
    click_diff = {
        "pd_vs_base": round(M247.pixdiff(click_state["img"], base["img"]), 4),
        "pd_vs_open": round(M247.pixdiff(click_state["img"], open_state["img"]), 4),
        "windows_vs_base": win_diff(base["windows"], click_state["windows"]),
        "windows_vs_open": win_diff(open_state["windows"], click_state["windows"]),
        "uia_vs_base": uia_diff(base["uia"], click_state["uia"]),
        "uia_vs_open": uia_diff(open_state["uia"], click_state["uia"]),
    }
    dialog_button_hits = []
    for a in click_state["uia"]:
        if any(t == a["text"].strip() for t in DIALOG_BUTTON_TEXTS) and a["control_type"] in (
                "Button", "MenuItem", "Text", "Window", ""):
            dialog_button_hits.append({"control_type": a["control_type"], "text": a["text"],
                                       "rect": a["rect"], "enabled": a["enabled"]})
    # also scan all windows for dialog-like titles/new windows beyond main
    new_windows_vs_base = click_diff["windows_vs_base"]["added_windows"]
    non_main_new_windows = [w for w in new_windows_vs_base
                            if not (w.get("handle") == main_handle)]
    print(f"[click 页面设置] ps_matches={ps_click['matched']} clicked={ps_click['clicked']} "
          f"pd_vs_base={click_diff['pd_vs_base']} pd_vs_open={click_diff['pd_vs_open']} "
          f"win_added={click_diff['windows_vs_base']['n_added']} non_main_new_windows={len(non_main_new_windows)} "
          f"uia_added={click_diff['uia_vs_base']['n_added']} uia_removed={click_diff['uia_vs_base']['n_removed']}",
          flush=True)
    for w in non_main_new_windows:
        print(f"    NEW WINDOW: {w}", flush=True)
    print(f"    dialog_button_hits={dialog_button_hits[:30]}", flush=True)
    added_texts = click_diff["uia_vs_base"]["added_text_samples"]
    print(f"    uia_added_samples={[ (a['control_type'], a['text'], a['rect']) for a in added_texts[:30] ]}", flush=True)

    # Unconditional Esc up to 2 attempts, observe each
    esc_steps = []
    for k in range(2):
        pyautogui.press("esc")
        time.sleep(0.8)
        st = observed_state(win, f"after_esc_{k+1}")
        try:
            pyautogui.screenshot().save(str(TMP / f"m256_after_esc_{k+1}.png"))
        except Exception:
            pass
        step = {
            "attempt": k + 1,
            "pd_vs_base": round(M247.pixdiff(st["img"], base["img"]), 4),
            "pd_vs_click": round(M247.pixdiff(st["img"], click_state["img"]), 4),
            "windows_vs_base": win_diff(base["windows"], st["windows"]),
            "windows_vs_click": win_diff(click_state["windows"], st["windows"]),
            "uia_vs_base": uia_diff(base["uia"], st["uia"]),
            "uia_vs_click": uia_diff(click_state["uia"], st["uia"]),
        }
        esc_steps.append(step)
        print(f"[esc {k+1}] pd_base={step['pd_vs_base']} pd_click={step['pd_vs_click']} "
              f"win_added_vs_base={step['windows_vs_base']['n_added']} "
              f"uia_added_vs_base={step['uia_vs_base']['n_added']} uia_removed_vs_base={step['uia_vs_base']['n_removed']} "
              f"windows_vs_click_added={step['windows_vs_click']['n_added']} windows_vs_click_removed={step['windows_vs_click']['n_removed']}",
              flush=True)
        # if we are back to baseline (no windows/uia diff and small pixel diff), can stop; but
        # for diagnostics always record the first Esc, and only skip 2nd if fully baseline
        if (step["windows_vs_base"]["n_added"] == 0 and step["windows_vs_base"]["n_removed"] == 0 and
                step["uia_vs_base"]["n_added"] == 0 and step["uia_vs_base"]["n_removed"] == 0 and
                step["pd_vs_base"] < 0.05):
            break

    killed = M248.terminate_only_new(before)
    cleanup_ok, remaining = M248.cleanup_check(before)

    # Diagnostic classification:
    # dialog evidence if click_state has non-main new window OR uia added controls that look like dialog
    # or pd_vs_open large >0.05 and persisted after Esc1.
    any_extra_win_after_click = len(non_main_new_windows) > 0
    uia_added_after_click = click_diff["uia_vs_base"]["n_added"]
    uia_removed_after_click = click_diff["uia_vs_base"]["n_removed"]
    pd_after_click = click_diff["pd_vs_open"]
    likely_dialog = bool(any_extra_win_after_click or len(dialog_button_hits) > 0 or uia_added_after_click > 5)
    last_esc = esc_steps[-1] if esc_steps else None
    restored_after_esc = bool(last_esc and last_esc["windows_vs_base"]["n_added"] == 0 and
                              last_esc["windows_vs_base"]["n_removed"] == 0 and
                              last_esc["uia_vs_base"]["n_added"] == 0 and
                              last_esc["uia_vs_base"]["n_removed"] == 0 and last_esc["pd_vs_base"] < 0.05)
    diagnostics_conclusive = bool(ps_click["clicked"] and (
        (likely_dialog is not None and (likely_dialog or (pd_after_click < 0.01 and uia_added_after_click == 0)))
    ))
    diag_success = bool(diagnostics_conclusive and len(esc_steps) >= 1 and cleanup_ok)

    res = {
        "status": "ok" if cleanup_ok else "cleanup_failed",
        "meta": {
            "mode": "blocking-instrument diagnostic; no model/0 training; 1 trial",
            "main": main_info, "new_pids": sorted(new_pids),
            "seconds": round(time.time() - t_all, 1),
            "screenshot_paths": {
                "base": str(TMP / "m256_base.png"), "open": str(TMP / "m256_open.png"),
                "after_click": str(TMP / "m256_after_click.png"),
                "after_esc_1": str(TMP / "m256_after_esc_1.png"),
                "after_esc_2": str(TMP / "m256_after_esc_2.png"),
            },
            "note": "direct UIA exact click 文件 -> 页面设置 (policy not evaluated, M255 already had top1 3/3); "
                    "all-process top-level window enum + full main-window UIA descendants + pixel diffs; "
                    "unconditional Esc max2; only new pid terminated; no input/save/file write",
        },
        "file_click": file_click,
        "ps_click": ps_click,
        "base_windows_count": len(base["windows"]),
        "open_diff_vs_base": open_diff_vs_base,
        "click_diff": click_diff,
        "non_main_new_windows": non_main_new_windows,
        "dialog_button_hits": dialog_button_hits,
        "esc_steps": esc_steps,
        "killed_pids": killed, "remaining_pids": remaining, "cleanup_ok": cleanup_ok,
        "classification": {
            "extra_window_after_click": any_extra_win_after_click,
            "uia_added_after_click": uia_added_after_click,
            "uia_removed_after_click": uia_removed_after_click,
            "pd_vs_open_after_click": pd_after_click,
            "likely_dialog": likely_dialog,
            "restored_after_esc": restored_after_esc,
            "diagnostics_conclusive": diagnostics_conclusive,
            "diagnostic_success": diag_success,
        },
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[classification]", json.dumps(res["classification"], ensure_ascii=False), flush=True)
    print(f"[cleanup] ok={cleanup_ok} remaining={remaining} killed={killed}", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
