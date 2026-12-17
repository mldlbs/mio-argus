"""M244: reversible checkable toggle Temporal Controller verified by bridge checked state.

Prereg: results/paper/M244_PREREG.md
UIA-only candidate pool (cached qg wrapper, targeted types incl CheckBox/ToolButton)
because bridge action rect for Temporal Controller differs from UIA screen rect.
5 trials: checked baseline False -> click -> verify checked True -> click same -> False restored.
"""
import json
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

import candidate_bench as cb  # noqa: E402
import m220_paraphrase_policy as M20  # noqa: E402
import m236_dialog_scoped_close as M36  # noqa: E402

OUT = ROOT / "results/computer_use/m244_checkable_temporal.json"
N_TRIALS = 5
INSTR = "Click the 'Temporal Controller' button"
TARGET_CLEAN = "temporal controller"
TARGET_TEXT = "Temporal Controller"
TYPES = ("Button", "CheckBox", "ToolButton", "MenuItem", "TabItem", "Edit",
         "ListItem", "TreeItem", "RadioButton", "ComboBox")


def capture_uia(qg):
    t0 = time.perf_counter()
    out = []
    seen = set()
    for ct in TYPES:
        try:
            elems = qg.descendants(control_type=ct)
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
    return cands, (time.perf_counter() - t0) * 1000.0


def read_action_checked():
    from client import call
    st = call({"op": "structure"}, timeout=5) or {}
    for a in st.get("actions", []):
        if (a.get("text") or "").strip() == TARGET_TEXT:
            return {"checkable": a.get("checkable"), "checked": a.get("checked"),
                    "enabled": a.get("enabled"), "rect": a.get("rect"), "toolbar": a.get("toolbar")}
    return None


def key_set(cands):
    return {((a.get("text") or "").strip(), tuple(a.get("rect") or [])) for a in cands}


def pix_diff(a, b):
    if a.shape != b.shape:
        return 999.0
    return float(np.abs(a - b).mean())


def score_click(model, mu, sd, idf, cands):
    t0 = time.perf_counter()
    bi, li, ph = M20.score(model, mu, sd, idf, cands, INSTR)
    score_ms = (time.perf_counter() - t0) * 1000.0
    top = cands[bi]
    lex = cands[li]
    txt = (top.get("text") or "").strip()
    clean = M36.norm_btn_text(txt)
    r = top.get("rect") or [0, 0, 0, 0]
    cx = float(r[0]) + float(r[2]) / 2.0
    cy = float(r[1]) + float(r[3]) / 2.0
    sel = (clean == TARGET_CLEAN)
    safe = (clean == TARGET_CLEAN) and bool(top.get("enabled", True)) and (0 <= cx < 2560 and 0 <= cy < 1440)
    clicked = False
    if safe:
        pyautogui.moveTo(cx, cy, duration=0.05)
        pyautogui.click(cx, cy)
        clicked = True
    return {"instruction": INSTR, "n_cands": len(cands), "model_top1_text": txt,
            "model_top1_rect": r, "top_enabled": top.get("enabled"),
            "top_class": top.get("class_name"), "top_control_type": top.get("control_type"),
            "top_kind": top.get("kind"), "click_point": [round(cx, 1), round(cy, 1)],
            "score_ms": round(score_ms, 2), "selected_correct": sel, "safe": safe,
            "clicked": clicked, "lexical2_top1_text": (lex.get("text") or "").strip()}


def main():
    t_all = time.time()
    from client import call
    try:
        print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
        call({"op": "close_dialogs"}, timeout=3)
    except Exception as e:
        print("[warn] bridge", e, flush=True)
    pyautogui.press("esc")
    time.sleep(0.4)
    qg = M20.find_qgis_window()
    if qg is None:
        raise SystemExit("no QGIS window")
    M20.focus_qg(qg)
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants}", flush=True)

    trials = []
    aborted = False
    for ti in range(N_TRIALS):
        t_tr = time.time()
        M36.esc_until_closed(0)
        M20.focus_qg(qg)
        time.sleep(0.4)
        base_cands, base_obs_ms = capture_uia(qg)
        base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
        base_checked = read_action_checked()
        base_keys = key_set(base_cands)
        res1 = score_click(model, mu, sd, idf, base_cands)
        checked_after = None
        pd_after = None
        sym_after = []
        if res1["clicked"]:
            time.sleep(1.0)
            checked_after = read_action_checked()
            after_cands, after_obs_ms = capture_uia(qg)
            after_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            pd_after = pix_diff(after_shot, base_shot)
            sym_after = list(base_keys - key_set(after_cands)) + list(key_set(after_cands) - base_keys)
        else:
            after_cands, after_obs_ms = base_cands, base_obs_ms
        base_val = (base_checked or {}).get("checked")
        after_val = (checked_after or {}).get("checked")
        state_changed = bool(base_val is not None and after_val is not None and after_val != base_val)

        res2 = {"instruction": INSTR, "selected_correct": False, "safe": False, "clicked": False,
                "model_top1_text": None}
        checked_restored = None
        pd_restore = None
        sym_restore = []
        restored = False
        if res1["clicked"]:
            res2 = score_click(model, mu, sd, idf, after_cands)
            if res2["clicked"]:
                time.sleep(1.0)
                checked_restored = read_action_checked()
                restored_cands, restored_obs_ms = capture_uia(qg)
                restored_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                pd_restore = pix_diff(restored_shot, base_shot)
                sym_restore = list(base_keys - key_set(restored_cands)) + list(key_set(restored_cands) - base_keys)
                restored_val = (checked_restored or {}).get("checked")
                restored = bool(restored_val == base_val)
            else:
                restored_obs_ms = None
        else:
            restored_obs_ms = None
        try:
            ping = call({"op": "ping"}, timeout=3)
            ping_ok = bool(ping and ping.get("ok"))
        except Exception:
            ping_ok = False
        restored = bool(restored and ping_ok)
        full_ok = bool(
            res1["selected_correct"] and res1["safe"] and res1["clicked"] and state_changed and
            res2.get("selected_correct") and res2.get("safe") and res2.get("clicked") and restored
        )
        row = {
            "trial": ti + 1, "n_cands_base": len(base_cands),
            "base_obs_ms": round(base_obs_ms, 2),
            "after_obs_ms": round(after_obs_ms, 2) if res1["clicked"] else None,
            "restore_obs_ms": None if restored_obs_ms is None else round(restored_obs_ms, 2),
            "base_action": base_checked, "checked_after": checked_after,
            "checked_restored": checked_restored,
            "first": res1, "restore_action": res2,
            "base_checked_bool": base_val, "after_checked_bool": after_val,
            "restored_checked_bool": None if checked_restored is None else checked_restored.get("checked"),
            "state_changed": state_changed,
            "pixel_diff_after": None if pd_after is None else round(pd_after, 4),
            "key_symdiff_after": len(sym_after),
            "pixel_diff_restore": None if pd_restore is None else round(pd_restore, 4),
            "key_symdiff_restore": len(sym_restore),
            "restored": restored, "full_success": full_ok,
            "trial_seconds": round(time.time() - t_tr, 2),
        }
        trials.append(row)
        print(f"[{ti+1}/{N_TRIALS}] top={res1['model_top1_text']!r} cls={res1['top_class']}/{res1['top_control_type']} "
              f"rect={res1['model_top1_rect']} sel={res1['selected_correct']} clicked={res1['clicked']} | "
              f"checked {base_val}->{after_val} state_changed={state_changed} pd_after={row['pixel_diff_after']} | "
              f"restore top={res2.get('model_top1_text')!r} clicked={res2.get('clicked')} checked_restored="
              f"{row['restored_checked_bool']} restored={restored} OK={full_ok}", flush=True)
        if not restored:
            print("[abort] checked state restoration failed; stopping remaining trials", flush=True)
            aborted = True
            break

    n = len(trials)
    succ = sum(1 for t in trials if t["full_success"])
    ch = sum(1 for t in trials if t["state_changed"])
    rest = sum(1 for t in trials if t["restored"])
    if rest != n or succ <= 2:
        verdict = "fail"
    elif succ >= 4:
        verdict = "strong"
    elif succ == 3:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok" if not aborted else "aborted_restore_failed",
        "meta": {
            "n_trials": n, "instruction": INSTR, "uia_types": list(TYPES),
            "candidate_pool": "UIA-only from cached qg wrapper; bridge actions excluded from click geometry; "
                               "bridge structure checked used for verification",
            "model_params": 7745, "seconds": round(time.time() - t_all, 1),
        },
        "summary": {
            "n": n, "full_success": succ, "state_changed": ch, "restored": rest,
            "verdict": verdict, "strong_ge_4": bool(succ >= 4 and rest == n),
            "partial_3": bool(succ == 3 and rest == n),
            "fail_le_2": bool(succ <= 2 or rest != n),
        },
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
