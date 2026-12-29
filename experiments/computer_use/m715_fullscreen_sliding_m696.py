"""M715: full-screen sliding-window localization eval of frozen M687 crop model
on M696's 20 new screens (140 old-vocab matched annotations). Blocking-instrument:
0 training, 0 collection. Reuses M691 sliding protocol. Prereg: M715_PREREG.md.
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
import m691_fullscreen_sliding_eval as M691  # noqa: E402

OUT = ROOT / "results/computer_use/m715_fullscreen_sliding_m696.json"
D696 = ROOT / "results/computer_use/m696_real_dataset.json"


def norm_label(t):
    s = (t or "").split("\t")[0].strip()
    for suf in ["...", "…"]:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    s = s.replace("&", "").strip()
    return s


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, vocab, vmap = M691.load_model(dev)
    d = json.loads(D696.read_text(encoding="utf-8"))
    screens = d["screens"]
    all_rows = []
    per_screen = []
    dup_map = {}
    for si, sc in enumerate(screens):
        matched = [a for a in sc["annotations"] if norm_label(a["text"]) in vmap]
        if not matched:
            continue
        lc = Counter(norm_label(a["text"]) for a in matched)
        anns = []
        for a in matched:
            lab = norm_label(a["text"])
            rx, ry, rw, rh = a["rect"]
            anns.append({"app": sc["app"], "state": sc["state"], "label": lab, "rect": [rx, ry, rw, rh]})
            dup_map[(sc["app"], sc["state"], lab, tuple([rx, ry, rw, rh]))] = lc[lab] > 1
        img = Image.open(ROOT / sc["screenshot"]).convert("RGB")
        if img.size != (M691.W0, M691.H0):
            img = img.resize((M691.W0, M691.H0), Image.BILINEAR)
        img_t = torch.from_numpy(np.asarray(img).copy()).permute(2, 0, 1).contiguous()
        rows, meta = M691.eval_screen(model, img_t, anns, vmap, dev, 128, 96)
        for r in rows:
            r["is_dup"] = dup_map.get((r["app"], r["state"], r["label"], tuple(r["rect"])), False)
        all_rows.extend(rows)
        per_screen.append({"screen": si, "app": sc["app"], "state": sc["state"], "n_anns": len(anns), **meta})
        print(f"[screen {si+1}/{len(screens)}] {sc['app']}/{sc['state']} n={len(anns)} "
              f"hit={sum(1 for r in rows if r['hit'])}/{len(rows)} {meta['seconds']}s", flush=True)

    def summ(rows):
        n = len(rows)
        if n == 0:
            return {"n": 0}
        h = sum(1 for r in rows if r["hit"])
        return {"n": n, "hit_n": h, "hit_rate": round(h / max(1, n), 4),
                "chance_area_mean": round(float(np.mean([r["chance_area"] for r in rows])), 7),
                "hit_labels": dict(Counter(r["label"] for r in rows if r["hit"]).most_common(20))}

    by_app = {app: summ([r for r in all_rows if r["app"] == app]) for app in sorted({r["app"] for r in all_rows})}
    res = {"status": "ok",
           "meta": {"note": "M715 blocking-instrument full-screen sliding-window localization eval (0 train/0 "
                            "collect): frozen M687 GuiGroundV5 197,360 params vocab80 on M696 20 new screens "
                            "(2560x1440) old-vocab matched 140 annotations; 512x288 windows stride 128x96 (221 "
                            "windows/screen), target-word logits mapped to 640x360 (4px cell) full-screen max "
                            "heatmap, global argmax click, hit if inside GT rect; compare M691 legacy holdout "
                            "2/111=1.80% and M714 crop-oracle on same M696 screens 315/420=75.00%",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 961,
                    "n_screens": len(per_screen), "n_anns": len(all_rows)},
           "results": {"overall": summ(all_rows), "by_app": by_app,
                       "unique_label_anns": summ([r for r in all_rows if not r["is_dup"]]),
                       "duplicate_label_anns": summ([r for r in all_rows if r["is_dup"]]),
                       "screens": per_screen,
                       "rows_sample": all_rows[:80]},
           "verdict": "715-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[overall]", res["results"]["overall"], flush=True)
    print("[by_app]", {k: (v["hit_n"], v["n"], v["hit_rate"]) for k, v in by_app.items()}, flush=True)
    print(f"[verdict] 715-ok elapsed={res['meta']['seconds']}s out={OUT}", flush=True)


if __name__ == "__main__":
    main()
