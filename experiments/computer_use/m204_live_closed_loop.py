"""M204: live QGIS closed-loop pilot (prereg results/paper/M204_PREREG.md).

1. Fit the M203 trio ranker (meta54 + tight ViT PCA32 + wide ViT PCA32) on all 68 recallable
   manifest rows; save inference weights to artifacts/computer_use_inloop/m204_live_ranker.pt.
2. Start/ping the QGIS bridge (up to 2 launch attempts), enumerate UIA buttons on the QGIS main
   window, rank candidates for 4 safe dialog-opening tasks, click top-1, check environment feedback
   (new visible top-level window/dialog), close dialog, fallback to top-2/top-3 if no change.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
from PIL import Image  # noqa: E402

import candidate_bench as cb  # noqa: E402
import m201_candidate_ranker as M1  # noqa: E402
import m202_visual_ranker as M2  # noqa: E402
import m203_wide_context as M3  # noqa: E402
from transformers import ViTModel  # noqa: E402

QGIS_BAT = r"D:\QGIS\bin\qgis-ltr.bat"
STARTUP = str(ROOT / "experiments" / "qgis" / "qgis_bridge" / "_startup.py")
TASKS = ["Data Source Manager", "Layout Manager…", "New Print Layout…", "Style Manager…"]
OUT = ROOT / "results/computer_use/m204_live_closed_loop.json"
MODEL_PATH = ROOT / "artifacts/computer_use_inloop/m204_live_ranker.pt"


def fit_final_ranker():
    man = json.load(open(ROOT / "artifacts/computer_use_inloop/cand_manifest.json", encoding="utf-8"))
    idf = cb.idf_map(man, "affordances")
    rows = []
    for ri, r in enumerate(man["rows"]):
        cands = cb.dedupe(r.get("affordances") or [], r.get("screen"))
        lab = cb.label_index(r, cands) if cands else None
        instr = r.get("instruction") or ""
        phrase = M1.phrase_of_instruction(instr)
        itoks = set(cb.toks(instr))
        role = cb.role_of(instr)
        W, H = (r.get("screen") or [2560, 1440])[:2]
        tot = sum(idf.get(t, 0.0) for t in itoks)
        X = np.asarray([M1.feats(a, r, instr, phrase, itoks, tot, idf, role, W, H) for a in cands],
                       dtype=np.float32)
        rows.append({"id": r["id"], "row_index": ri, "cands": cands, "label": lab, "X": X})
    rec = [r for r in rows if r["label"] is not None and r["X"].size > 0]
    zt = np.load(ROOT / "artifacts/computer_use_inloop/m202_vit_candidates.npz", allow_pickle=True)
    zw = np.load(ROOT / "artifacts/computer_use_inloop/m203_vit_wide.npz", allow_pickle=True)
    assert [int(v) for v in zt["offsets"]] == [len(r["cands"]) for r in rec]
    assert [int(v) for v in zw["offsets"]] == [len(r["cands"]) for r in rec]
    tight = zt["emb"].astype(np.float32)
    wide = zw["emb"].astype(np.float32)
    offs = [0]
    for r in rec:
        offs.append(offs[-1] + len(r["cands"]))
    for i, r in enumerate(rec):
        r["T"] = tight[offs[i]:offs[i + 1]]
        r["W"] = wide[offs[i]:offs[i + 1]]
    pca = {}
    for key in ("T", "W"):
        V = np.concatenate([r[key] for r in rec], axis=0)
        mu = V.mean(axis=0)
        Xc = V - mu
        cov = (Xc.T @ Xc) / max(len(Xc), 1)
        w, vec = np.linalg.eigh(cov)
        idx = np.argsort(w)[::-1][:32]
        pca[key] = (mu, vec[:, idx].astype(np.float32))

    def feat(r):
        t = ((r["T"] - pca["T"][0]) @ pca["T"][1]).astype(np.float32)
        w = ((r["W"] - pca["W"][0]) @ pca["W"][1]).astype(np.float32)
        return np.concatenate([r["X"], t, w], axis=1)

    F = np.concatenate([feat(r) for r in rec], axis=0)
    fmu, fsd = F.mean(axis=0), F.std(axis=0) + 1e-6
    torch.manual_seed(20261216)
    model = M1.Ranker(F.shape[1], 64)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    model.train()
    for ep in range(80):
        opt.zero_grad()
        losses = []
        for r in rec:
            Xf = torch.tensor((feat(r) - fmu) / fsd, dtype=torch.float32)
            losses.append(nn.functional.cross_entropy(model(Xf).unsqueeze(0), torch.tensor([r["label"]])))
        torch.stack(losses).mean().backward()
        opt.step()
    model.eval()
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "dim": int(F.shape[1]),
                "fmu": fmu, "fsd": fsd,
                "tight_mu": pca["T"][0], "tight_comp": pca["T"][1],
                "wide_mu": pca["W"][0], "wide_comp": pca["W"][1]}, MODEL_PATH)
    print(f"[model] fitted final ranker on {len(rec)} recallable rows dim={F.shape[1]} -> {MODEL_PATH.name}", flush=True)
    return man, idf, model, fmu, fsd, pca


def bridge_ping(timeout=2):
    from client import call
    try:
        return call({"op": "ping"}, timeout=timeout)
    except Exception:
        return None


def ensure_qgis(attempts=2):
    from client import call
    for attempt in range(1, attempts + 1):
        if bridge_ping():
            print("[qgis] bridge already alive", flush=True)
            return True, "alive"
        print(f"[qgis] launch attempt {attempt}/{attempts}", flush=True)
        env = dict(__import__("os").environ, PYQGIS_STARTUP=STARTUP)
        subprocess.Popen(["cmd", "/c", QGIS_BAT], env=env, creationflags=0x00000008)
        t0 = time.time()
        while time.time() - t0 < 120:
            time.sleep(2.5)
            if bridge_ping():
                try:
                    call({"op": "win", "maximize": True}, timeout=10)
                except Exception:
                    pass
                print(f"[qgis] bridge ready in {time.time() - t0:.0f}s", flush=True)
                return True, f"launched in {time.time() - t0:.0f}s"
    return False, "bridge failed after 2 attempts"


def find_qgis_window():
    from pywinauto import Desktop
    import win32gui
    best, best_area = None, -1
    for w in Desktop(backend="uia").windows(visible_only=True):
        try:
            if (w.element_info.class_name or "") != "QgisApp":
                continue
            r = win32gui.GetWindowRect(w.handle)
            area = max(0, r[2] - r[0]) * max(0, r[3] - r[1])
            if area > best_area:
                best, best_area = w, area
        except Exception:
            continue
    return best


def uia_buttons(qg):
    out = {}
    for b in qg.descendants(control_type="Button"):
        try:
            name = (b.window_text() or "").strip()
            r = b.rectangle()
        except Exception:
            continue
        if name and r.width() >= 8 and r.height() >= 8 and name not in out:
            out[name] = [int(r.left), int(r.top), int(r.width()), int(r.height())]
    return out


def visible_windows():
    import win32gui
    res = {}

    def cb(hwnd, _):
        try:
            if not win32gui.IsWindowVisible(hwnd):
                return True
            title = win32gui.GetWindowText(hwnd) or ""
            cls = win32gui.GetClassName(hwnd) or ""
            l, t, r, b = win32gui.GetWindowRect(hwnd)
            if r - l <= 2 or b - t <= 2:
                return True
            res[hwnd] = {"title": title, "cls": cls, "rect": [l, t, r, b]}
        except Exception:
            pass
        return True

    win32gui.EnumWindows(cb, None)
    return res


def make_meta_candidate(name, rect):
    return {"text": name, "rect": [float(v) for v in rect], "cls": "Button", "kind": "uia",
            "control_type": "Button", "enabled": True, "path": "", "shortcut": "", "objectName": ""}


def rank_live(instr, buttons, shot, model, fmu, fsd, pca, idf):
    W, H = shot.size
    names = list(buttons.keys())
    cands = [make_meta_candidate(n, buttons[n]) for n in names]
    fake_row = {"screen": [W, H]}
    phrase = M1.phrase_of_instruction(instr)
    itoks = set(cb.toks(instr))
    role = cb.role_of(instr)
    tot = sum(idf.get(t, 0.0) for t in itoks)
    X = np.asarray([M1.feats(a, fake_row, instr, phrase, itoks, tot, idf, role, W, H) for a in cands],
                   dtype=np.float32)
    # visual crops
    vis_model = ViTModel.from_pretrained(str(M2.VIT_SNAP), local_files_only=True,
                                         torch_dtype=torch.float16).to("cuda").eval()
    t_list = [M2.crop_tensor(fake_row, shot, W, H, c["rect"]) for c in cands]
    w_list = [M3.crop_tensor_pad(fake_row, shot, W, H, c["rect"], 2.0) for c in cands]
    embs = {}
    for key, tensors in (("T", t_list), ("W", w_list)):
        out = []
        with torch.no_grad():
            for j in range(0, len(tensors), 32):
                x = torch.from_numpy(np.stack(tensors[j:j + 32])).half().to("cuda")
                out.append(vis_model(pixel_values=x).last_hidden_state[:, 0].float().cpu().numpy())
        embs[key] = np.concatenate(out, axis=0)
    tproj = ((embs["T"] - pca["T"][0]) @ pca["T"][1]).astype(np.float32)
    wproj = ((embs["W"] - pca["W"][0]) @ pca["W"][1]).astype(np.float32)
    F = np.concatenate([X, tproj, wproj], axis=1)
    Fn = (F - fmu) / fsd
    with torch.no_grad():
        scores = model(torch.tensor(Fn, dtype=torch.float32)).numpy().tolist()
    order = sorted(range(len(cands)), key=lambda i: -scores[i])
    return [{"name": names[i], "rect": buttons[names[i]], "score": float(scores[i])} for i in order], len(cands)


def focus_qg(qg):
    import win32gui
    try:
        qg.set_focus()
    except Exception:
        pass
    time.sleep(0.4)
    try:
        win32gui.SetForegroundWindow(qg.handle)
    except Exception:
        pass
    time.sleep(0.2)


def close_new_window(hwnd):
    import win32gui
    try:
        win32gui.PostMessage(hwnd, 0x0010, 0, 0)  # WM_CLOSE
    except Exception:
        pass
    time.sleep(0.8)
    if win32gui.IsWindow(hwnd):
        try:
            import pyautogui
            pyautogui.press("esc")
            time.sleep(0.5)
        except Exception:
            pass


def main():
    t_all = time.time()
    man, idf, model, fmu, fsd, pca = fit_final_ranker()
    ok, launch_note = ensure_qgis(2)
    if not ok:
        OUT.write_text(json.dumps({"status": "blocked", "launch_note": launch_note,
                                   "seconds": round(time.time() - t_all, 1)}, ensure_ascii=False, indent=1),
                       encoding="utf-8")
        print(f"[blocked] {launch_note}", flush=True)
        return 2
    import pyautogui
    import win32gui
    qg = None
    for _ in range(20):
        qg = find_qgis_window()
        if qg is not None:
            break
        time.sleep(1.5)
    if qg is None:
        OUT.write_text(json.dumps({"status": "blocked", "launch_note": launch_note + "; no QGIS window"},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        print("[blocked] no QGIS window", flush=True)
        return 2
    focus_qg(qg)
    buttons = uia_buttons(qg)
    print(f"[qgis] window={qg.handle} uia_buttons={len(buttons)}", flush=True)
    # resolve tasks (exact, then case-insensitive substring)
    resolved, unavailable = {}, []
    for t in TASKS:
        if t in buttons:
            resolved[t] = t
        else:
            cands = [b for b in buttons if t.lower().rstrip("…").replace("…", "") in b.lower()]
            if cands:
                resolved[t] = sorted(cands, key=len)[0]
            else:
                unavailable.append(t)
    print(f"[tasks] resolved={resolved} unavailable={unavailable}", flush=True)

    result = {"status": "ok", "launch_note": launch_note, "qgis_buttons": len(buttons),
              "tasks_defined": TASKS, "tasks_resolved": resolved, "tasks_unavailable": unavailable,
              "model": str(MODEL_PATH.relative_to(ROOT)),
              "model_fit_rows": 68, "cv_reference": {"m202_top1": 0.662, "m203_trio_top1": 0.691},
              "task_results": [], "unavailable_count": len(unavailable)}
    try:
        for target_orig, target_name in resolved.items():
            instr = f"click the '{target_orig}' button".lower()
            focus_qg(qg)
            shot = pyautogui.screenshot()
            t0 = time.time()
            ranked, n_c = rank_live(instr, buttons, shot, model, fmu, fsd, pca, idf)
            rank_s = time.time() - t0
            top1 = ranked[0]["name"]
            wins_before = visible_windows()
            tries = []
            success = False
            fb_title = None
            feedback_new_hwnd = None
            clicked_name = None
            for attempt in range(min(3, len(ranked))):
                cand = ranked[attempt]
                x, y, w, h = cand["rect"]
                pyautogui.click(x + w // 2, y + h // 2)
                time.sleep(1.0)
                wins_after = visible_windows()
                new_ids = [h for h in wins_after if h not in wins_before]
                # feedback: new visible top-level window, prefer non-empty title or dialog class
                nw = [(h, wins_after[h]["title"], wins_after[h]["cls"]) for h in new_ids]
                tries.append({"attempt": attempt + 1, "name": cand["name"], "rect": cand["rect"],
                              "new_windows": nw, "change": bool(nw)})
                clicked_name = cand["name"]
                if nw:
                    success = True
                    feedback_new_hwnd = nw[0][0]
                    fb_title = nw[0][1] or nw[0][2]
                    break
            if success and feedback_new_hwnd is not None:
                close_new_window(feedback_new_hwnd)
                time.sleep(0.5)
                focus_qg(qg)
            tr = {"target": target_orig, "uia_target": target_name, "instruction": instr,
                  "n_candidates": n_c, "top1_name": top1, "top1_correct": bool(top1 == target_name),
                  "clicked_name": clicked_name, "attempts": len(tries), "success": bool(success),
                  "feedback_title": fb_title, "rank_seconds": round(rank_s, 2),
                  "tries": tries}
            result["task_results"].append(tr)
            print(f"[task] {target_orig!r} top1={top1!r} correct={tr['top1_correct']} "
                  f"attempts={len(tries)} success={success} fb={fb_title!r} rank={rank_s:.2f}s", flush=True)
    finally:
        result["seconds"] = round(time.time() - t_all, 1)
        result["n_tasks"] = len(resolved)
        result["n_success"] = sum(1 for r in result["task_results"] if r["success"])
        result["closed_loop_rate"] = (result["n_success"] / len(resolved)) if resolved else 0.0
        result["pass_ge_75"] = bool(resolved and result["n_success"] / len(resolved) >= 0.75)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[out] {OUT} success={result.get('n_success', 0)}/{result.get('n_tasks', 0)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
