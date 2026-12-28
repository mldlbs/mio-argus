"""M686: real data expansion round 3 (Writer/Calc more menus+dialogs, NPP Replace dialog,
Sumatra zoom-out/single-page states) + merged crop v4 (M679+M683+M685+M686, vocab80,
GuiGroundV2, 30 epochs). Eval holdout SumatraPDF crops + train sanity. 1 train, 0 collect.
Prereg: results/paper/M686_PREREG.md.
"""
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
from PIL import Image  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m678_gui_ground_v2 as M678  # noqa: E402
import m679_real_dataset_expand as E9  # noqa: E402

OUT_DATA = ROOT / "results/computer_use/m686_real_dataset.json"
OUT = ROOT / "results/computer_use/m686_crop_v4.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m686_crop_v4.pt"
SCREENS = ROOT / "artifacts/computer_use/m5v/noncanvas_ground/m686_screens"
DATASETS = [ROOT / "results/computer_use/m679_real_dataset.json",
            ROOT / "results/computer_use/m683_real_dataset.json",
            ROOT / "results/computer_use/m685_real_dataset.json",
            ROOT / "results/computer_use/m686_real_dataset.json"]
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
VOCAB_TOP = 80
EPOCHS = 30
BATCH = 32
LR = 1e-3
SEED = 0
POS_W = 20.0
MAX_TRAIN_ANN_PER_EP = 1400
EVAL_CROPS_PER_ANN = 3
TRAIN_EVAL_SAMPLE_ANNS = 400
HOLDOUT_APPS = {"sumatrapdf", "explorer", "obsidian", "freecad"}
SHORTCUT_LABELS = {"系统", "最小化", "还原", "关闭", "最大化", "关闭窗口"}
SHORTCUT_PREFIX = ("关闭",)


def ensure_fg(h):
    try:
        M.wrap(h).set_focus()
    except Exception:
        pass
    try:
        win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
    except Exception:
        pass
    time.sleep(0.8)
    return win32gui.GetForegroundWindow() == h


def click_rect(rect):
    x, y, w, h = rect
    pyautogui.click(x + w // 2, y + h // 2)


def annotate_hwnds(app, state, hwnds):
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
            anns.append({"app": app, "state": state, "text": t,
                         "role": c.get("control_type") or c.get("cls") or "",
                         "rect": [x0, y0, x1 - x0, y1 - y0], "enabled": True})
    return anns


def add_state(states, app, name, hwnds, extra=None):
    if isinstance(hwnds, int):
        hwnds = [hwnds]
    SCREENS.mkdir(parents=True, exist_ok=True)
    path = SCREENS / f"{app}_{name}.png"
    pyautogui.screenshot().convert("RGB").save(path)
    anns = annotate_hwnds(app, name, hwnds)
    rec = {"app": app, "state": name, "screenshot": str(path.relative_to(ROOT)).replace("\\", "/"),
           "n_controls": len(anns), "annotations": anns}
    if extra:
        rec.update(extra)
    states.append(rec)
    print(f"[state] {app}/{name}: controls={len(anns)}", flush=True)


def find_new_window(pid, exclude=(), title_keys=(), timeout=5.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for h, t, c in M.hwnds_for(pid):
            if h in exclude:
                continue
            if not title_keys or any(k in (t or "") for k in title_keys):
                return h, t, c
        time.sleep(0.25)
    return None


def close_dialog(h):
    try:
        dc, _, _ = M247.capture_uia(M.wrap(h))
        cancel = M.find_cand(dc, ["取消", "Cancel", "关闭", "Close"], {"Button"})
        if cancel:
            click_rect(cancel["rect"])
            time.sleep(0.7)
            return
    except Exception:
        pass
    pyautogui.press("esc")
    time.sleep(0.5)


def capture_lo(states, mode="writer"):
    prof = Path(tempfile.mkdtemp(prefix=f"m686_lo_{mode}_"))
    proc = None
    try:
        uri = "file:///" + str(prof).replace("\\", "/")
        proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}",
                                 f"--{mode}", "--norestore", "--nologo"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=30)
        if hwnd is None:
            return
        h = hwnd[0]
        app = "libreoffice_writer" if mode == "writer" else "libreoffice_calc"
        if not ensure_fg(h):
            return
        win = M.wrap(h)
        menus = ["样式(Y)", "表单(R)", "帮助(H)"] if mode == "writer" else ["样式(Y)", "工作表(S)", "数据(D)", "工具(T)"]
        for ml in menus:
            try:
                c0, _, _ = M247.capture_uia(win)
                base = re.sub(r"\(.*$", "", ml).strip()
                mc = M.find_cand(c0, [ml, base], {"MenuItem"})
                if mc is None:
                    continue
                click_rect(mc["rect"])
                time.sleep(0.8)
                add_state(states, app, f"menu_{base}", h)
                pyautogui.press("esc")
                time.sleep(0.35)
            except Exception:
                pyautogui.press("esc")
                time.sleep(0.3)
        plans = []
        if mode == "writer":
            plans = [("格式(O)", "格式", ["段落", "段落...", "Paragraph"], ["段落", "Paragraph"]),
                     ("工具(T)", "工具", ["字数统计", "字数统计...", "Word Count"], ["字数统计", "Word Count"])]
        else:
            plans = [("插入(I)", "插入", ["函数", "函数...", "函数向导", "Function"], ["函数", "Function"])]
        for menu_lab, base, item_labs, dlg_keys in plans:
            try:
                c0, _, _ = M247.capture_uia(win)
                mc = M.find_cand(c0, [menu_lab, base], {"MenuItem"})
                if mc is None:
                    continue
                click_rect(mc["rect"])
                time.sleep(0.9)
                c1, _, _ = M247.capture_uia(win)
                item = M.find_cand(c1, item_labs, {"MenuItem"})
                if item is None:
                    pyautogui.press("esc")
                    time.sleep(0.4)
                    continue
                click_rect(item["rect"])
                time.sleep(1.4)
                nw = find_new_window(proc.pid, exclude={h}, title_keys=dlg_keys, timeout=4.0)
                if nw:
                    dh, dt, dc = nw
                    add_state(states, app, f"dialog_{dlg_keys[0]}", dh, {"title": dt})
                    close_dialog(dh)
                else:
                    pyautogui.press("esc")
                    time.sleep(0.4)
            except Exception:
                pyautogui.press("esc")
                time.sleep(0.3)
    except Exception as e:
        print(f"[lo {mode} err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid, marker=str(prof))
        shutil.rmtree(prof, ignore_errors=True)


def capture_npp(states):
    proc = None
    try:
        proc = subprocess.Popen([str(M.APPS["notepadpp"]), "-multiInst", "-nosession"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"Notepad++"}, timeout=20)
        if hwnd is None:
            return
        h = hwnd[0]
        if not ensure_fg(h):
            return
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        sm = M.find_cand(c0, ["Search"], {"MenuItem"})
        if sm:
            click_rect(sm["rect"])
            time.sleep(0.8)
            c1, _, _ = M247.capture_uia(win)
            rep = M.find_cand(c1, ["Replace...", "Replace", "替换...", "替换"], {"MenuItem"})
            if rep:
                click_rect(rep["rect"])
                time.sleep(1.2)
                nw = find_new_window(proc.pid, exclude={h}, title_keys=("Replace", "替换"), timeout=4.0)
                if nw:
                    dh, dt, dc = nw
                    add_state(states, "notepadpp", "replace_dialog", dh, {"title": dt})
                    close_dialog(dh)
                else:
                    pyautogui.press("esc")
            else:
                pyautogui.press("esc")
    except Exception as e:
        print("[npp err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def capture_sumatra(states):
    proc = None
    try:
        pdf = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m673_2page.pdf"
        if not pdf.exists():
            from m673_noncanvas_office_browser import make_pdf_pages
            pdf.write_bytes(make_pdf_pages(2))
        proc = subprocess.Popen([str(M.APPS["sumatrapdf"]), str(pdf)])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SUMATRA_PDF_FRAME"}, timeout=20)
        if hwnd is None:
            return
        h = hwnd[0]
        if not ensure_fg(h):
            return
        win = M.wrap(h)
        c0, _, _ = M247.capture_uia(win)
        zo = M.find_cand(c0, ["缩小", "缩小 (Ctrl + Subtract)"], {"Button"})
        if zo:
            click_rect(zo["rect"])
            time.sleep(0.7)
            add_state(states, "sumatrapdf", "zoom_out", h)
        c1, _, _ = M247.capture_uia(win)
        sp = M.find_cand(c1, ["单页视图"], {"Button"})
        if sp:
            click_rect(sp["rect"])
            time.sleep(0.7)
            add_state(states, "sumatrapdf", "single_page_view", h)
    except Exception as e:
        print("[sumatra err]", repr(e), flush=True)
    finally:
        if proc is not None:
            M.kill_tree(proc.pid)


def norm_label(t):
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    s = s.replace("&", "").strip()
    return s


def is_shortcut(label):
    return label in SHORTCUT_LABELS or any(label.startswith(p) for p in SHORTCUT_PREFIX)


def load_all_screens():
    screens = []
    for path in DATASETS:
        if not path.exists():
            continue
        d = json.loads(path.read_text(encoding="utf-8"))
        tag = path.stem.split("_")[0]
        for sc in d["screens"]:
            screens.append({"app": sc["app"], "state": sc["state"], "screenshot": sc["screenshot"],
                            "annotations": sc["annotations"], "set": tag})
    return screens


def build_vocab(screens):
    cnt = Counter()
    for sc in screens:
        if sc["app"] in HOLDOUT_APPS:
            continue
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if is_shortcut(lab) or not (1 <= len(lab) <= 14):
                continue
            cnt[lab] += 1
    cand = [(lab, c) for lab, c in cnt.most_common() if c >= 2][:VOCAB_TOP]
    return [lab for lab, _ in cand], cnt


def load_bank(screens, vmap):
    bank = torch.empty((len(screens), 3, H0, W0), dtype=torch.uint8)
    samples = []
    for si, sc in enumerate(screens):
        im = Image.open(ROOT / sc["screenshot"]).convert("RGB")
        if im.size != (W0, H0):
            im = im.resize((W0, H0), Image.BILINEAR)
        bank[si] = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)
        for a in sc["annotations"]:
            lab = norm_label(a["text"])
            if lab not in vmap:
                continue
            rx, ry, rw, rh = a["rect"]
            samples.append({"screen": si, "app": sc["app"], "state": sc["state"], "set": sc["set"],
                            "label": lab, "word_idx": vmap[lab], "role": a["role"],
                            "rect": [rx, ry, rw, rh], "is_holdout": sc["app"] in HOLDOUT_APPS})
    return bank, samples


def sample_crop_origin(rng, rect, rw=CW, rh=CH):
    x, y, w, h = rect
    if w > rw - 4 or h > rh - 4 or w < 2 or h < 2:
        return None
    lo_x = max(0, (x + w) - (rw - 2))
    hi_x = min(x - 2, W0 - rw)
    lo_y = max(0, (y + h) - (rh - 2))
    hi_y = min(y - 2, H0 - rh)
    if lo_x > hi_x or lo_y > hi_y:
        lo_x = max(0, (x + w) - rw)
        hi_x = min(x, W0 - rw)
        lo_y = max(0, (y + h) - rh)
        hi_y = min(y, H0 - rh)
    if lo_x > hi_x or lo_y > hi_y:
        return None
    x0 = int(rng.randint(lo_x, hi_x + 1))
    y0 = int(rng.randint(lo_y, hi_y + 1))
    bx, by, bw, bh = x - x0, y - y0, w, h
    if bx < 0 or by < 0 or bx + bw > rw or by + bh > rh:
        return None
    return x0, y0, [float(bx), float(by), float(bw), float(bh)]


def boxes_to_target(boxes, gw=128, gh=72, cell=4):
    B = boxes.shape[0]
    cx = (boxes[:, 0] + boxes[:, 2] / 2.0) / cell
    cy = (boxes[:, 1] + boxes[:, 3] / 2.0) / cell
    ys = torch.arange(gh, device=boxes.device, dtype=torch.float32).view(1, gh, 1)
    xs = torch.arange(gw, device=boxes.device, dtype=torch.float32).view(1, 1, gw)
    return torch.exp(-((xs - cx.view(B, 1, 1)) ** 2 + (ys - cy.view(B, 1, 1)) ** 2) / (2 * 1.0 ** 2))


def norm(x):
    return x.float().div(255.0).sub(0.5).div(0.5)


def make_eval_crops(samples, rng):
    out = []
    for smp in samples:
        for _ in range(EVAL_CROPS_PER_ANN):
            r = sample_crop_origin(rng, smp["rect"])
            if r is None:
                continue
            x0, y0, box = r
            out.append({"screen": smp["screen"], "app": smp["app"], "state": smp["state"],
                        "set": smp["set"], "label": smp["label"], "word_idx": smp["word_idx"],
                        "x0": x0, "y0": y0, "box": box,
                        "area_frac": round((box[2] * box[3]) / (CW * CH), 6)})
    return out


def eval_crops(model, bank, crops, dev, bs=64):
    model.eval()
    rows = []
    with torch.no_grad():
        for i in range(0, len(crops), bs):
            chunk = crops[i:i + bs]
            xs = [bank[c["screen"]][:, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW] for c in chunk]
            xb = norm(torch.stack(xs)).to(dev)
            widx = torch.tensor([c["word_idx"] for c in chunk], device=dev)
            logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), widx]
            pred = sel.view(sel.shape[0], -1).argmax(dim=1).cpu().numpy()
            for k, c in enumerate(chunk):
                row_, col_ = divmod(int(pred[k]), 128)
                px, py = (col_ + 0.5) * 4, (row_ + 0.5) * 4
                bx, by, bw, bh = c["box"]
                hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
                rows.append({**{kk: c[kk] for kk in ("app", "state", "set", "label", "box", "area_frac")},
                             "pred_xy": [round(px, 1), round(py, 1)], "hit": hit})

    def summ(sub):
        n = len(sub)
        h = sum(1 for r in sub if r["hit"])
        return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
                "chance_area_mean": None if not sub else round(float(np.mean([r["area_frac"] for r in sub])), 6)}

    by_app = {app: summ([r for r in rows if r["app"] == app]) for app in sorted({r["app"] for r in rows})}
    hit_labels = Counter(r["label"] for r in rows if r["hit"])
    return {"overall": summ(rows), "by_app": by_app,
            "hit_label_counts": dict(hit_labels.most_common(25)),
            "hits_sample": [r for r in rows if r["hit"]][:50]}


def main():
    t_all = time.time()
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    SCREENS.mkdir(parents=True, exist_ok=True)
    states = []
    capture_lo(states, "writer")
    capture_lo(states, "calc")
    capture_npp(states)
    capture_sumatra(states)
    all_anns = [(s["app"], s["state"], a) for s in states for a in s["annotations"]]
    dstats = {"n_screenshots": len(states), "n_annotations": len(all_anns),
              "screenshots_by_app": dict(Counter(s["app"] for s in states)),
              "annotations_by_app": dict(Counter(app for app, _, _ in all_anns)),
              "states": [[s["app"], s["state"], s["n_controls"]] for s in states]}
    print("[dataset]", json.dumps(dstats, ensure_ascii=False), flush=True)
    OUT_DATA.write_text(json.dumps({"status": "ok", "meta": {"note": "M686 real data expansion round 3",
                                                               "seconds": round(time.time() - t_all, 1)},
                                    "stats": dstats, "screens": states,
                                    "verdict": "686-capture-ok"}, ensure_ascii=False, indent=1), encoding="utf-8")
    t2 = time.time()
    screens = load_all_screens()
    vocab, cnt = build_vocab(screens)
    vmap = {w: i for i, w in enumerate(vocab)}
    V = len(vocab)
    print(f"[vocab] V={V} top={[(w, cnt[w]) for w in vocab[:12]]}", flush=True)
    bank, samples = load_bank(screens, vmap)
    train_s = [s for s in samples if not s["is_holdout"]]
    hold_s = [s for s in samples if s["is_holdout"]]
    print(f"[data] screens={len(screens)} matched={len(samples)} train={len(train_s)} holdout={len(hold_s)} "
          f"by_set={dict(Counter(s['set'] for s in samples))} by_app={dict(Counter(s['app'] for s in samples))}",
          flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = M678.GuiGroundV2(V).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] GuiGroundV2(V={V}) params={n_params}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    train_rng = np.random.RandomState(SEED)
    hist = []
    t_train = time.time()
    for ep in range(EPOCHS):
        model.train()
        n_sel = min(MAX_TRAIN_ANN_PER_EP, len(train_s))
        idx = train_rng.choice(len(train_s), size=n_sel, replace=False)
        crops = []
        for j in idx:
            smp = train_s[int(j)]
            r = sample_crop_origin(train_rng, smp["rect"])
            if r is None:
                continue
            x0, y0, box = r
            crops.append({"screen": smp["screen"], "word_idx": smp["word_idx"], "x0": x0, "y0": y0, "box": box})
        train_rng.shuffle(crops)
        tot, nb = 0.0, 0
        for i in range(0, len(crops), BATCH):
            chunk = crops[i:i + BATCH]
            xs = [bank[c["screen"]][:, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW] for c in chunk]
            xb = norm(torch.stack(xs)).to(dev)
            bb = torch.tensor([c["box"] for c in chunk], dtype=torch.float32, device=dev)
            wb = torch.tensor([c["word_idx"] for c in chunk], dtype=torch.long, device=dev)
            tgt = boxes_to_target(bb)
            logits = model(xb)
            sel = logits[torch.arange(logits.shape[0], device=dev), wb]
            loss = F.binary_cross_entropy_with_logits(sel, tgt, pos_weight=torch.tensor([POS_W], device=dev))
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(chunk)
            nb += len(chunk)
        avg = round(tot / max(1, nb), 5)
        hist.append({"epoch": ep + 1, "bce": avg})
        if ep == 0 or (ep + 1) % 5 == 0 or ep == EPOCHS - 1:
            print(f"[epoch {ep+1}/{EPOCHS}] bce={avg} crops={len(crops)} elapsed={round(time.time()-t_train,1)}s", flush=True)
    train_sec = round(time.time() - t_train, 1)
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "arch": "GuiGroundV2", "n_params": n_params,
                "vocab": vocab, "vocab_map": vmap, "crop": [CW, CH], "cell": CELL,
                "epochs": EPOCHS, "batch": BATCH, "lr": LR, "version": "m686_crop_v4"}, CKPT)
    print(f"[train] done {train_sec}s", flush=True)
    eval_rng = np.random.RandomState(SEED + 23)
    hold_crops = make_eval_crops(hold_s, eval_rng)
    tr_samp = train_s
    if len(tr_samp) > TRAIN_EVAL_SAMPLE_ANNS:
        sel = sorted(eval_rng.choice(len(tr_samp), size=TRAIN_EVAL_SAMPLE_ANNS, replace=False).tolist())
        tr_samp = [tr_samp[i] for i in sel]
    train_crops = make_eval_crops(tr_samp, eval_rng)
    ev_hold = eval_crops(model, bank, hold_crops, dev)
    ev_train = eval_crops(model, bank, train_crops, dev)
    print("[holdout crops]", {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")}, flush=True)
    print("[train sanity]", {k: ev_train[k] for k in ("overall", "by_app")}, flush=True)
    res = {"status": "ok",
           "meta": {"note": "M686 merged real data round3 (M679+M683+M685+M686) + crop v4: GuiGroundV2(vocab=80) "
                            "from scratch 30 epochs native 512x288 random-offset crops, batch32 lr1e-3 seed0; eval "
                            "holdout SumatraPDF crops + train sanity; 1 training run, 0 collection",
                    "vocab_size": V, "params": n_params, "train_seconds": train_sec,
                    "elapsed_seconds": round(time.time() - t_all, 1), "epochs": EPOCHS,
                    "batch": BATCH, "lr": LR, "pos_weight": POS_W,
                    "n_screens": len(screens), "n_matched": len(samples), "n_train_ann": len(train_s),
                    "n_holdout_ann": len(hold_s), "n_holdout_crops": len(hold_crops),
                    "n_train_eval_crops": len(train_crops),
                    "matched_by_set": dict(Counter(s["set"] for s in samples)),
                    "matched_by_app": dict(Counter(s["app"] for s in samples)),
                    "loss_history": hist},
           "results": {"holdout_apps_crops": {k: ev_hold[k] for k in ("overall", "by_app", "hit_label_counts")},
                       "train_apps_crops_sanity": {k: ev_train[k] for k in ("overall", "by_app", "hit_label_counts")}},
           "hits": {"holdout": ev_hold["hits_sample"], "train": ev_train["hits_sample"]},
           "verdict": "686-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 686-ok elapsed {res['meta']['elapsed_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
