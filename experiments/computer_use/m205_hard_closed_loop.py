"""M205: harder live QGIS closed-loop with paraphrased/no-overlap instructions.

Prereg: results/paper/M205_PREREG.md
Four safe dialog-opening targets, but instructions share no lexical tokens with the target
button names. Compare lexical / meta-only / visual-trio rankings, click visual top-1 with
new-window environment feedback and top-3 fallback, closing dialogs after each task.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402

import candidate_bench as cb  # noqa: E402
import m201_candidate_ranker as M1  # noqa: E402
import m202_visual_ranker as M2  # noqa: E402
import m203_wide_context as M3  # noqa: E402
import m204_live_closed_loop as M4  # noqa: E402

TASKS = [
    ("open the dialog for connecting to databases and web services", "Data Source Manager"),
    ("choose the window that arranges pages for printing", "Layout Manager…"),
    ("start a fresh page design for output", "New Print Layout…"),
    ("change colors and symbols used by layers", "Style Manager…"),
]
BLACKLIST = {"关闭", "最小化", "还原", "悬浮", "Save", "Save Layer Edits", "Remove Layer/Group",
             "Delete Selected", "Cut Features", "Paste Features", "New", "Open…",
             "New 3D Map View", "New Map View", "退出", "Exit", "Close"}
OUT = ROOT / "results/computer_use/m205_hard_closed_loop.json"


def fit_meta_model(man, idf):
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
        if lab is not None and X.size:
            rows.append({"X": X, "label": lab})
    F = np.concatenate([r["X"] for r in rows], axis=0)
    fmu, fsd = F.mean(axis=0), F.std(axis=0) + 1e-6
    torch.manual_seed(20261216)
    model = M1.Ranker(F.shape[1], 64)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    model.train()
    for ep in range(80):
        opt.zero_grad()
        losses = []
        for r in rows:
            Xf = torch.tensor((r["X"] - fmu) / fsd, dtype=torch.float32)
            losses.append(nn.functional.cross_entropy(model(Xf).unsqueeze(0), torch.tensor([r["label"]])))
        torch.stack(losses).mean().backward()
        opt.step()
    model.eval()
    return model, fmu, fsd


def rank_all(instr, buttons, shot, idf, meta_bundle, visual_bundle, vis_model):
    W, H = shot.size
    names = list(buttons.keys())
    cands = [M4.make_meta_candidate(n, buttons[n]) for n in names]
    fake_row = {"screen": [W, H]}
    phrase = M1.phrase_of_instruction(instr)
    itoks = set(cb.toks(instr))
    role = cb.role_of(instr)
    tot = sum(idf.get(t, 0.0) for t in itoks)
    X = np.asarray([M1.feats(a, fake_row, instr, phrase, itoks, tot, idf, role, W, H) for a in cands],
                   dtype=np.float32)
    # lexical baseline
    lex_scores = cb.rank_lexical2(instr, cands, idf)
    lex_order = [names[i] for i in sorted(range(len(names)), key=lambda i: -lex_scores[i])]
    # meta-only model
    mmodel, mfmu, mfsd = meta_bundle
    with torch.no_grad():
        ms = mmodel(torch.tensor((X - mfmu) / mfsd, dtype=torch.float32)).numpy().tolist()
    meta_order = [names[i] for i in sorted(range(len(names)), key=lambda i: -ms[i])]
    # visual combo model
    vmodel, fmu, fsd, pca = visual_bundle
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
    with torch.no_grad():
        vs = vmodel(torch.tensor((F - fmu) / fsd, dtype=torch.float32)).numpy().tolist()
    vis_order = [{"name": names[i], "rect": buttons[names[i]], "score": float(vs[i])}
                 for i in sorted(range(len(names)), key=lambda i: -vs[i])]
    return lex_order, meta_order, vis_order


def main():
    man = json.load(open(ROOT / "artifacts/computer_use_inloop/cand_manifest.json", encoding="utf-8"))
    idf = cb.idf_map(man, "affordances")
    meta_model, mfmu, mfsd = fit_meta_model(man, idf)
    ck = torch.load(ROOT / "artifacts/computer_use_inloop/m204_live_ranker.pt", map_location="cpu",
                    weights_only=False)
    vmodel = M1.Ranker(ck["dim"], 64)
    vmodel.load_state_dict(ck["state_dict"])
    vmodel.eval()
    pca = {"T": (ck["tight_mu"], ck["tight_comp"]), "W": (ck["wide_mu"], ck["wide_comp"])}
    visual_bundle = (vmodel, ck["fmu"], ck["fsd"], pca)
    meta_bundle = (meta_model, mfmu, mfsd)

    ok, launch_note = M4.ensure_qgis(2)
    if not ok:
        OUT.write_text(json.dumps({"status": "blocked", "launch_note": launch_note}, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[blocked]", launch_note, flush=True)
        return 2
    import pyautogui
    qg = None
    for _ in range(20):
        qg = M4.find_qgis_window()
        if qg is not None:
            break
        time.sleep(1.5)
    if qg is None:
        OUT.write_text(json.dumps({"status": "blocked", "launch_note": launch_note + "; no window"}, ensure_ascii=False, indent=1), encoding="utf-8")
        return 2
    M4.focus_qg(qg)
    buttons = M4.uia_buttons(qg)
    print(f"[qgis] buttons={len(buttons)} tasks={len(TASKS)}", flush=True)
    from transformers import ViTModel
    vis_model = ViTModel.from_pretrained(str(M2.VIT_SNAP), local_files_only=True,
                                         torch_dtype=torch.float16).to("cuda").eval()
    result = {"status": "ok", "launch_note": launch_note, "qgis_buttons": len(buttons),
              "tasks": TASKS, "blacklist": sorted(BLACKLIST), "task_results": []}
    try:
        for instr, target in TASKS:
            if not M4.find_qgis_window():
                result["status"] = "aborted_qgis_lost"
                break
            M4.focus_qg(qg)
            shot = pyautogui.screenshot()
            t0 = time.time()
            lex_order, meta_order, vis_order = rank_all(instr, buttons, shot, idf,
                                                         meta_bundle, visual_bundle, vis_model)
            rank_s = time.time() - t0
            safe_vis = [c for c in vis_order if c["name"] not in BLACKLIST]
            top_visible = vis_order[0]["name"] if vis_order else None
            wins_before = M4.visible_windows()
            tries = []
            success = False
            fb_title = None
            new_hwnd = None
            clicked = None
            for attempt in range(min(3, len(safe_vis))):
                cand = safe_vis[attempt]
                x, y, w, h = cand["rect"]
                pyautogui.click(x + w // 2, y + h // 2)
                time.sleep(1.0)
                wins_after = M4.visible_windows()
                new_ids = [h for h in wins_after if h not in wins_before]
                nw = [(h, wins_after[h]["title"], wins_after[h]["cls"]) for h in new_ids]
                tries.append({"attempt": attempt + 1, "name": cand["name"], "rect": cand["rect"],
                              "new_windows": nw, "change": bool(nw)})
                clicked = cand["name"]
                if nw:
                    success = True
                    new_hwnd = nw[0][0]
                    fb_title = nw[0][1] or nw[0][2]
                    break
            if success and new_hwnd is not None:
                M4.close_new_window(new_hwnd)
                time.sleep(0.5)
                M4.focus_qg(qg)
            tr = {"instruction": instr, "target": target,
                  "target_in_lex_top3": target in lex_order[:3],
                  "lex_top3": lex_order[:3], "lex_top1": lex_order[0],
                  "meta_top1": meta_order[0], "meta_top3": meta_order[:3],
                  "meta_top1_hit": meta_order[0] == target, "meta_top3_hit": target in meta_order[:3],
                  "visual_raw_top1": top_visible, "visual_top1_hit": top_visible == target,
                  "visual_top3_safe": [c["name"] for c in safe_vis[:3]],
                  "visual_top1_hit_safe": safe_vis[0]["name"] == target if safe_vis else False,
                  "visual_top3_hit_safe": target in [c["name"] for c in safe_vis[:3]],
                  "clicked": clicked, "attempts": len(tries), "success": bool(success),
                  "feedback_title": fb_title, "rank_seconds": round(rank_s, 2), "tries": tries}
            result["task_results"].append(tr)
            print(f"[task] {instr!r} -> target={target!r} | meta1={meta_order[0]!r} vis1={top_visible!r} "
                  f"vis_safe1={safe_vis[0]['name'] if safe_vis else None!r} attempts={len(tries)} "
                  f"success={success} fb={fb_title!r}", flush=True)
    finally:
        result["n_tasks"] = len(result["task_results"])
        result["n_success"] = sum(1 for r in result["task_results"] if r["success"])
        result["closed_loop_rate"] = result["n_success"] / max(result["n_tasks"], 1)
        result["meta_top1_hits"] = sum(1 for r in result["task_results"] if r["meta_top1_hit"])
        result["visual_top1_hits_raw"] = sum(1 for r in result["task_results"] if r["visual_top1_hit"])
        result["visual_top1_hits_safe"] = sum(1 for r in result["task_results"] if r["visual_top1_hit_safe"])
        result["pass_ge_2_and_visual_gt_meta"] = bool(
            result["n_success"] >= 2 and (result["visual_top1_hits_safe"] >= 2 or
                                          result["visual_top1_hits_safe"] > result["meta_top1_hits"]))
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[out] {OUT} success={result['n_success']}/{result['n_tasks']} meta1={result['meta_top1_hits']} "
              f"visual_safe1={result['visual_top1_hits_safe']} pass={result['pass_ge_2_and_visual_gt_meta']}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
