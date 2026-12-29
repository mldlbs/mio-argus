"""M714: zero-shot crop grounding evaluation of frozen models on M696's 20 new
screens (old Chinese vocab80 matched annotations, 3 crops/ann = 420 crops).
M687 never saw M696 screens/annotations; M698/M702 saw M696 train-app screens
(Impress/Draw/VLC/NPP) but not holdout Sumatra M696 screens. 0 train, 0 collect.
Prereg: results/paper/M714_PREREG.md.
"""
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch
from PIL import Image

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import m687_crop_v5_capacity_aug as M687  # noqa: E402

OUT = ROOT / "results/computer_use/m714_frozen_zeroshot_m696.json"
D696 = ROOT / "results/computer_use/m696_real_dataset.json"
CKPTS = {
    "m687_77screens_1876train": ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m687_crop_v5.pt",
    "m698_97screens_2009train": ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m698_crop_v10.pt",
    "m702_97screens_dedup1616train": ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m702_crop_v11_dedup.pt",
}
W0, H0 = 2560, 1440
CW, CH = 512, 288
SEED = 714


def norm_label(t):
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    s = s.replace("&", "").strip()
    return s


def summ(rows):
    n = len(rows)
    if n == 0:
        return {"n": 0}
    h = sum(1 for r in rows if r["hit"])
    return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
            "chance_area_mean": round(float(np.mean([r["area_frac"] for r in rows])), 6),
            "hit_labels": dict(Counter(r["label"] for r in rows if r["hit"]).most_common(15))}


def main():
    t_all = time.time()
    ck0 = torch.load(str(CKPTS["m687_77screens_1876train"]), map_location="cpu", weights_only=False)
    vocab = list(ck0["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    assert len(vocab) == 80
    d = json.loads(D696.read_text(encoding="utf-8"))
    screens = d["screens"]
    bank = torch.empty((len(screens), 3, H0, W0), dtype=torch.uint8)
    anns = []
    for si, sc in enumerate(screens):
        im = Image.open(ROOT / sc["screenshot"]).convert("RGB")
        if im.size != (W0, H0):
            im = im.resize((W0, H0), Image.BILINEAR)
        bank[si] = torch.from_numpy(np.asarray(im).copy()).permute(2, 0, 1)
        matched = [a for a in sc["annotations"] if norm_label(a["text"]) in vmap]
        lc = Counter(norm_label(a["text"]) for a in matched)
        for a in matched:
            lab = norm_label(a["text"])
            rx, ry, rw, rh = a["rect"]
            anns.append({"screen": si, "app": sc["app"], "state": sc["state"], "label": lab,
                         "word_idx": vmap[lab], "rect": [rx, ry, rw, rh],
                         "is_dup": lc[lab] > 1})
    print(f"[data] screens={len(screens)} matched_anns={len(anns)} by_app={dict(Counter(a['app'] for a in anns))}",
          flush=True)
    rng = np.random.RandomState(SEED)
    crops = []
    for ai, a in enumerate(anns):
        for _ in range(3):
            r = M687.sample_crop_fixed(rng, a["rect"])
            if r is None:
                continue
            x0, y0, box = r
            crops.append({"screen": a["screen"], "app": a["app"], "state": a["state"], "label": a["label"],
                          "word_idx": a["word_idx"], "is_dup": a["is_dup"], "x0": x0, "y0": y0, "box": box,
                          "area_frac": round((box[2] * box[3]) / (CW * CH), 6)})
    print(f"[crops] {len(crops)}", flush=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    results = {}
    for name, path in CKPTS.items():
        ck = torch.load(str(path), map_location="cpu", weights_only=False)
        model = M687.GuiGroundV5(len(vocab)).to(dev)
        model.load_state_dict(ck["state_dict"])
        model.eval()
        rows = []
        with torch.no_grad():
            for i in range(0, len(crops), 64):
                chunk = crops[i:i + 64]
                xs = [bank[c["screen"]][:, c["y0"]:c["y0"] + CH, c["x0"]:c["x0"] + CW] for c in chunk]
                xb = M687.norm(torch.stack(xs)).to(dev)
                widx = torch.tensor([c["word_idx"] for c in chunk], device=dev)
                logits = model(xb)
                sel = logits[torch.arange(logits.shape[0], device=dev), widx]
                pred = sel.view(sel.shape[0], -1).argmax(dim=1).cpu().numpy()
                for k, c in enumerate(chunk):
                    row_, col_ = divmod(int(pred[k]), 128)
                    px, py = (col_ + 0.5) * 4, (row_ + 0.5) * 4
                    bx, by, bw, bh = c["box"]
                    hit = bool(bx <= px <= bx + bw and by <= py <= by + bh)
                    rows.append({"app": c["app"], "state": c["state"], "label": c["label"],
                                 "is_dup": c["is_dup"], "area_frac": c["area_frac"], "hit": hit})
        by_app = {app: summ([r for r in rows if r["app"] == app]) for app in sorted({r["app"] for r in rows})}
        by_state = {f"{app}/{st}": summ([r for r in rows if r["app"] == app and r["state"] == st])
                    for app, st in sorted({(r["app"], r["state"]) for r in rows})}
        results[name] = {
            "overall": summ(rows),
            "by_app": by_app,
            "by_state": by_state,
            "unique_label_anns": summ([r for r in rows if not r["is_dup"]]),
            "duplicate_label_crops": summ([r for r in rows if r["is_dup"]]),
            "train_screens_known_to_m687": summ([r for r in rows if r["app"] in
                                                 {"notepadpp", "vlc", "libreoffice_impress", "libreoffice_draw"}]),
            "holdout_sumatra_new_states": summ([r for r in rows if r["app"] == "sumatrapdf"]),
            "unseen_apps_for_m687": summ([r for r in rows if r["app"] in
                                         {"libreoffice_impress", "libreoffice_draw", "obsidian", "sumatrapdf"}]),
        }
        print(f"[{name}] overall={results[name]['overall']}", flush=True)
        print(f"  by_app={ {k: (v['hit_n'], v['n'], v['hit_rate']) for k, v in by_app.items()} }", flush=True)
        print(f"  unique={results[name]['unique_label_anns']}", flush=True)
    res = {"status": "ok",
           "meta": {"note": "M714 blocking-instrument zero-shot crop eval (0 train/0 collect): frozen M687 "
                            "(never saw M696), M698/M702 (trained on M696 train-app screens; M696 sumatra holdout "
                            "never trained) evaluated on M696 20 new screens old vocab80 matched annotations (140 "
                            "anns, 3 fixed random-offset crops each RandomState(714)=420 crops); top1-in-box "
                            "overall/by_app/by_state/unique-dup; chance area",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 960,
                    "n_screens": len(screens), "n_matched_anns": len(anns), "n_crops": len(crops),
                    "by_app_anns": dict(Counter(a["app"] for a in anns)),
                    "dup_anns": sum(1 for a in anns if a["is_dup"]),
                    "unique_anns": sum(1 for a in anns if not a["is_dup"])},
           "results": results,
           "verdict": "714-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] 714-ok elapsed={res['meta']['seconds']}s out={OUT}", flush=True)


if __name__ == "__main__":
    main()
