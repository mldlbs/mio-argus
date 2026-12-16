"""M225: low-lexical-overlap hard paraphrase stress test on the 10 safe QGIS dialog controls.

Prereg: results/paper/M225_PREREG.md
Uses M220 deterministic small ranker (old 68 + fanout 175 + 4 variants, 7745 params).
Live polygon: full qgis_observation candidate pool (~191), whitelist-safe click,
verify new top-level dialog, close safely and verify restore.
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

import pyautogui  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402

OUT = ROOT / "results/computer_use/m225_hard_paraphrase.json"
TASKS = [
    ("Data Source Manager", "Open the window for adding data connections"),
    ("Layout Manager…", "Manage saved map compositions"),
    ("Style Manager…", "Edit how layers are drawn"),
    ("New Print Layout…", "Create a blank page for making a map poster"),
    ("New Spatial Bookmark…", "Save this place on the map for later"),
    ("New GeoPackage Layer…", "Add a layer from a single-file SQLite database"),
    ("New Shapefile Layer…", "Add a layer from an ESRI vector file"),
    ("New SpatiaLite Layer…", "Add a layer from a compact embedded spatial database"),
    ("New Temporary Scratch Layer…", "Add a throwaway drawing surface"),
    ("New Mesh Layer…", "Add a 3D grid dataset"),
]
WHITELIST = {M20.clean_text(t[0]).lower() for t in TASKS}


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
    qg = None
    for _ in range(20):
        qg = M20.find_qgis_window()
        if qg is not None:
            break
        time.sleep(1.0)
    if qg is None:
        raise SystemExit("no QGIS window")
    M20.focus_qg(qg)

    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    base_pool = M20.live_pool()
    print(f"[live] base_pool={len(base_pool)} tasks={len(TASKS)}", flush=True)

    trials = []
    aborted = False
    for label, para in TASKS:
        M20.focus_qg(qg)
        cands = M20.live_pool()
        bi, li, phrase = M20.score(model, mu, sd, idf, cands, para)
        top = cands[bi]
        lex_top = cands[li]
        top_text = (top.get("text") or "").strip()
        top_clean = M20.clean_text(top_text).lower()
        target_clean = M20.clean_text(label).lower()
        selected_correct = (top_clean == target_clean)
        lex_correct = (M20.clean_text(lex_top.get("text") or "").lower() == target_clean)
        lex_text = (lex_top.get("text") or "").strip()
        rect = top.get("rect") or [0, 0, 0, 0]
        cx = float(rect[0]) + float(rect[2]) / 2.0
        cy = float(rect[1]) + float(rect[3]) / 2.0
        safe = (top_clean in WHITELIST) and (0 <= cx < 2560 and 0 <= cy < 1440)
        wins_before = M20.visible_windows()
        dialog_opened = False
        new_wins = []
        clicked = False
        if safe:
            pyautogui.moveTo(cx, cy, duration=0.05)
            pyautogui.click(cx, cy)
            clicked = True
            time.sleep(1.1)
            wins_after = M20.visible_windows()
            new_wins = M20.useful_new_windows(wins_before, wins_after)
            dialog_opened = len(new_wins) > 0
        for h, w in new_wins:
            M20.close_hwnd(h)
        try:
            call({"op": "close_dialogs"}, timeout=3)
        except Exception:
            pass
        time.sleep(0.3)
        M20.focus_qg(qg)
        wins_end = M20.visible_windows()
        leftover = [(h, w.get("title"), w.get("cls")) for h, w in new_wins if h in wins_end]
        try:
            ping = call({"op": "ping"}, timeout=3)
            ping_ok = bool(ping and ping.get("ok"))
        except Exception:
            ping_ok = False
        restored = (len(leftover) == 0) and ping_ok
        ok = bool(selected_correct and safe and clicked and dialog_opened and restored)
        row = {
            "target": label, "instruction": para, "phrase": phrase,
            "n_cands": len(cands), "model_top1_text": top_text,
            "model_top1_rect": rect, "click_point": [round(cx, 1), round(cy, 1)],
            "selected_correct": selected_correct, "safe_whitelist": safe, "clicked": clicked,
            "lexical2_top1_text": lex_text, "lexical2_correct": lex_correct,
            "dialog_opened": dialog_opened,
            "new_windows": [{"title": w.get("title"), "cls": w.get("cls"),
                             "w": w.get("w"), "h": w.get("h")} for _, w in new_wins],
            "restored": restored, "restore_leftover": leftover, "ping_ok": ping_ok,
            "closed_loop_success": ok,
        }
        trials.append(row)
        print(f"[{label}] top={top_text!r} sel={selected_correct} safe={safe} "
              f"lex={lex_text!r} dlg={dialog_opened} "
              f"new={[w.get('title') for _, w in new_wins]} restored={restored} OK={ok}", flush=True)
        if not restored:
            print("[abort] restoration failed; stopping remaining trials", flush=True)
            aborted = True
            break

    n = len(trials)
    hits = sum(1 for t in trials if t["closed_loop_success"])
    sel = sum(1 for t in trials if t["selected_correct"])
    dlg = sum(1 for t in trials if t["dialog_opened"])
    rest = sum(1 for t in trials if t["restored"])
    lexhits = sum(1 for t in trials if t["lexical2_correct"])
    if rest != n:
        verdict = "fail"
    elif hits >= 7:
        verdict = "strong"
    elif hits >= 5:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "meta": {
            "tasks_defined": len(TASKS), "tasks_run": n, "aborted": aborted,
            "seconds": round(time.time() - t_all, 1), "base_pool": len(base_pool),
            "model_train_rows": n_rows, "model_train_variants": n_variants,
            "model_params": 7745,
            "note": "hard low-lexical-overlap paraphrases on same 10 safe QGIS dialog controls; deterministic M220 "
                    "ranker recipe trained only on old+fanout (no live labels); compare M220 exact/lexical baseline 10/10",
        },
        "summary": {
            "n": n, "success": hits, "rate": round(hits / max(n, 1), 4),
            "selected_correct": sel, "dialog_opened": dlg, "restored": rest,
            "lexical2_correct": lexhits, "blocked_safety": sum(1 for t in trials if not t["safe_whitelist"]),
            "verdict": verdict, "strong_ge_7": bool(hits >= 7 and rest == n),
            "partial_5_6": bool(5 <= hits <= 6 and rest == n),
            "fail_le_4": bool(hits <= 4 or rest != n),
            "semantic_blocker_le_2": bool(hits <= 2),
            "m220_lexical_paraphrase_reference": 10,
        },
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
