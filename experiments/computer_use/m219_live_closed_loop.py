"""M219: live QGIS closed-loop environment-feedback policy test.

Prereg: results/paper/M219_PREREG.md
- Capture full live UIA/bridge candidate pool via record_chain.qgis_observation().
- Fit M218 recipe ranker (M201 features, 54-d, hidden64, 80 epochs) on old
  cand_manifest.json 74 rows only (deterministic seed 20261216; no live labels).
- For 13 menubar menu names, evaluate two arms:
  A exact:    Click the '<name>' menuitem
  B paraphrase: Open the <name> menu
- Click top-1 (only if center is in top menubar safety zone y<=60), verify dropdown
  menu opens via new UIA MenuItem rows below menubar / pixel diff, then Esc and
  verify restoration. Also report lexical2 top-1 on same pool.
"""
import json
import time
from pathlib import Path
import sys

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import pyautogui  # noqa: E402
from PIL import ImageGrab  # noqa: E402

import candidate_bench as cb  # noqa: E402
import m201_candidate_ranker as M1  # noqa: E402
import record_chain as RC  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
OLD_MANIFEST = ART / "cand_manifest.json"
OUT = ROOT / "results/computer_use/m219_live_closed_loop.json"
MENUS = ["Project", "Edit", "View", "Layer", "Settings", "Plugins", "Vector",
         "Raster", "Database", "Web", "Mesh", "Processing", "Help"]


def fit_model():
    torch.manual_seed(20261216)
    np.random.seed(20261216)
    man = json.load(open(OLD_MANIFEST, encoding="utf-8"))
    idf = cb.idf_map(man, "affordances")
    rows = []
    for r in man["rows"]:
        cands = cb.dedupe(r.get("affordances") or [], r.get("screen"))
        lab = cb.label_index(r, cands) if cands else None
        if lab is None or not cands:
            continue
        instr = r.get("instruction") or ""
        phrase = M1.phrase_of_instruction(instr)
        itoks = set(cb.toks(instr))
        role = cb.role_of(instr)
        W, H = (r.get("screen") or [2560, 1440])[:2]
        tot = sum(idf.get(t, 0.0) for t in itoks)
        X = np.asarray([M1.feats(a, r, instr, phrase, itoks, tot, idf, role, W, H) for a in cands],
                       dtype=np.float32)
        rows.append({"label": lab, "X": X})
    cat = np.concatenate([r["X"] for r in rows], axis=0)
    mu, sd = cat.mean(axis=0), cat.std(axis=0) + 1e-6
    model = M1.Ranker(cat.shape[1], 64)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    model.train()
    for ep in range(80):
        opt.zero_grad()
        losses = []
        for r in rows:
            X = torch.tensor((r["X"] - mu) / sd, dtype=torch.float32)
            losses.append(nn_cross_entropy(model(X).unsqueeze(0), r["label"]))
        torch.stack(losses).mean().backward()
        opt.step()
    model.eval()
    print(f"[model] old_rows={len(rows)} dim={cat.shape[1]} params={sum(p.numel() for p in model.parameters())}", flush=True)
    return model, mu, sd, idf, len(rows)


def nn_cross_entropy(logits, label):
    import torch.nn as nn
    return nn.functional.cross_entropy(logits, torch.tensor([label], dtype=torch.long))


def live_pool():
    obs = RC.qgis_observation()
    cands = cb.dedupe(obs.get("affordances") or [], [2560, 1440])
    return cands, obs


def score_model(model, mu, sd, idf, cands, instr):
    phrase = M1.phrase_of_instruction(instr)
    itoks = set(cb.toks(instr))
    role = cb.role_of(instr)
    W, H = 2560, 1440
    tot = sum(idf.get(t, 0.0) for t in itoks)
    row = {"screen": [W, H]}
    X = np.asarray([M1.feats(a, row, instr, phrase, itoks, tot, idf, role, W, H) for a in cands],
                   dtype=np.float32)
    with torch.no_grad():
        sc = model(torch.tensor((X - mu) / sd, dtype=torch.float32)).numpy().tolist()
    # lexical2 baseline with frame-local idf
    fake = {"rows": [{"affordances": cands, "screen": [W, H]}]}
    idf_live = cb.idf_map(fake, "affordances")
    lex = cb.rank_lexical2(instr, cands, idf_live)
    bi = max(range(len(cands)), key=lambda i: sc[i])
    li = max(range(len(cands)), key=lambda i: lex[i])
    return bi, sc, li


def dropdown_count(obs):
    aff = obs.get("affordances") or []
    n = 0
    for a in aff:
        r = a.get("rect") or [0, 0, 0, 0]
        cls = ((a.get("cls") or "") + " " + (a.get("control_type") or "")).lower()
        if "menuitem" in cls and r[1] > 50:
            n += 1
    return n


def screen_gray():
    im = ImageGrab.grab(all_screens=False).convert("L")
    return np.asarray(im, dtype=np.float32)


def esc_restore(before_dd, base_pix):
    for _ in range(3):
        pyautogui.press("esc")
        time.sleep(0.25)
    time.sleep(0.3)
    # close any unexpected dialogs safely
    from client import call
    try:
        call({"op": "close_dialogs"}, timeout=3)
    except Exception:
        pass
    time.sleep(0.2)
    obs = RC.qgis_observation()
    dd = dropdown_count(obs)
    pix = screen_gray()
    diff = float(np.abs(pix - base_pix).mean())
    restored = (dd <= before_dd) and (diff < 1.0)
    return obs, dd, diff, restored


def main():
    t0 = time.time()
    # ensure no menus/dialogs open and QGIS focused
    try:
        from client import call
        print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
        call({"op": "close_dialogs"}, timeout=3)
    except Exception as e:
        print("[warn] bridge", e, flush=True)
    pyautogui.press("esc")
    time.sleep(0.3)
    try:
        from pywinauto import Desktop
        for w in Desktop(backend="uia").windows(visible_only=True):
            try:
                if "QGIS" in (w.window_text() or "") and w.is_visible():
                    w.set_focus()
                    break
            except Exception:
                continue
    except Exception as e:
        print("[warn] focus", e, flush=True)
    time.sleep(0.5)

    model, mu, sd, idf, n_old_rec = fit_model()
    base_cands, base_obs = live_pool()
    base_dd = dropdown_count(base_obs)
    base_pix = screen_gray()
    print(f"[base] cands={len(base_cands)} dropdown_items_below={base_dd}", flush=True)

    trials = []
    arms = [("A", "Click the '{name}' menuitem"), ("B", "Open the {name} menu")]
    for arm, tmpl in arms:
        for name in MENUS:
            instr = tmpl.format(name=name)
            cands, obs_before = live_pool()
            dd_before = dropdown_count(obs_before)
            if dd_before > base_dd:
                _, dd_before, _, _ = esc_restore(base_dd, base_pix)
                cands, obs_before = live_pool()
                dd_before = dropdown_count(obs_before)
            bi, sc, li = score_model(model, mu, sd, idf, cands, instr)
            top = cands[bi]
            lex_top = cands[li]
            rect = top.get("rect") or [0, 0, 0, 0]
            cx = float(rect[0]) + float(rect[2]) / 2.0
            cy = float(rect[1]) + float(rect[3]) / 2.0
            safe = (0 <= cx < 2560 and 0 <= cy <= 60)
            selected_correct = (top.get("text") or "").strip() == name
            lex_correct = (lex_top.get("text") or "").strip() == name
            menu_open = False
            dd_after = None
            pixel_diff = None
            clicked = False
            t_click = time.time()
            if safe:
                pyautogui.moveTo(cx, cy, duration=0.05)
                pyautogui.click(cx, cy)
                clicked = True
                time.sleep(0.7)
                obs_after = RC.qgis_observation()
                dd_after = dropdown_count(obs_after)
                pix_after = screen_gray()
                pixel_diff = float(np.abs(pix_after[80:, :] - base_pix[80:, :]).mean())
                menu_open = (dd_after > dd_before) or (pixel_diff > 1.0)
            obs_rest, dd_rest, diff_rest, restored = esc_restore(base_dd, base_pix)
            ok = bool(safe and selected_correct and menu_open and restored)
            row = {
                "arm": arm, "target": name, "instruction": instr,
                "n_cands": len(cands), "dropdown_before": dd_before,
                "model_top1_text": (top.get("text") or ""),
                "model_top1_rect": rect, "click_point": [round(cx, 1), round(cy, 1)],
                "safe_menubar_zone": safe, "selected_correct": selected_correct,
                "lexical2_top1_text": (lex_top.get("text") or ""), "lexical2_correct": lex_correct,
                "clicked": clicked, "dropdown_after": dd_after, "pixel_diff": None if pixel_diff is None else round(pixel_diff, 3),
                "menu_open_verified": bool(menu_open), "restored": restored,
                "restore_dd": dd_rest, "restore_pixel_diff": round(diff_rest, 3),
                "closed_loop_success": ok, "trial_seconds": round(time.time() - t_click, 2),
            }
            trials.append(row)
            print(f"[{arm}:{name}] top={row['model_top1_text']!r} safe={safe} sel={selected_correct} "
                  f"lex={row['lexical2_top1_text']!r} dd={dd_before}->{dd_after} pix={row['pixel_diff']} "
                  f"open={menu_open} restored={restored} OK={ok}", flush=True)
    def rate(arm):
        rs = [r for r in trials if r["arm"] == arm]
        n = len(rs)
        return {
            "n": n,
            "closed_loop_success": round(sum(1 for r in rs if r["closed_loop_success"]) / max(n, 1), 4),
            "selection_correct": round(sum(1 for r in rs if r["selected_correct"]) / max(n, 1), 4),
            "menu_open_verified": round(sum(1 for r in rs if r["menu_open_verified"]) / max(n, 1), 4),
            "restored": round(sum(1 for r in rs if r["restored"]) / max(n, 1), 4),
            "lexical2_correct": round(sum(1 for r in rs if r["lexical2_correct"]) / max(n, 1), 4),
            "blocked_safety": sum(1 for r in rs if not r["safe_menubar_zone"]),
            "success_count": sum(1 for r in rs if r["closed_loop_success"]),
        }
    armA, armB = rate("A"), rate("B")
    verdict = "strong" if armA["selection_correct"] >= 0.90 and armA["closed_loop_success"] >= 0.90 else (
        "partial" if armA["closed_loop_success"] >= 0.70 else "fail")
    res = {
        "meta": {
            "menus": MENUS, "base_candidates": len(base_cands), "base_dropdown_items": base_dd,
            "old_manifest_rows": 74, "old_recallable_rows": n_old_rec,
            "model_params": 7745, "seconds": round(time.time() - t0, 1),
            "note": "live full UIA/bridge candidate pool per trial; model trained only on old 74 rows; "
                    "click only in top menubar safety zone y<=60; verifier uses UIA dropdown items or pixel diff; Esc after each trial",
        },
        "armA_exact": armA, "armB_paraphrase": armB,
        "verdict": verdict,
        "paraphrase_bonus": bool(armB["closed_loop_success"] >= 10 / 13),
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary A]", json.dumps(armA, ensure_ascii=False), flush=True)
    print("[summary B]", json.dumps(armB, ensure_ascii=False), flush=True)
    print("[verdict]", verdict, "paraphrase_bonus", res["paraphrase_bonus"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
