"""P8：从现有示范里造"同屏多目标"数据集（同一张规范图 × 多个指令/目标）。

原理：按感知哈希分组，组内像素差 <2% 的视为**同一屏幕状态**；
取组内第一张为规范图，把组内所有去重后的 (instruction, x, y) 都标到这张图上。
这样同一张图就有 2–5 个不同答案，只有"看指令"才能答对。

输出：
  artifacts/computer_use_inloop/pairs_p8/demo.json   训练用（app=pair，id=g<组号>:<序号>）
  results/computer_use/p8_groups.json                分组清单（含每组的指令/目标，供评测）

用法：python experiments/computer_use/build_paired_dataset.py
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "artifacts/computer_use_inloop/pairs_p8"
OUT_GROUPS = ROOT / "results/computer_use/p8_groups.json"


def phash(path, size=8):
    im = Image.open(path).convert("L").resize((size * 4, size * 4), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float32)
    b = a.reshape(size, 4, size, 4).mean(axis=(1, 3))
    return (b > b.mean()).flatten()


def arr(p, shape=(864, 1536)):
    return np.asarray(Image.open(p).convert("L").resize((shape[1], shape[0])), dtype=np.int16)


def main():
    rows = []
    for f in sorted((ROOT / "artifacts/computer_use_inloop").rglob("demo*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:                                    # noqa: BLE001
            continue
        for it in (d if isinstance(d, list) else []):
            p = it.get("params") or {}
            shot = it.get("screenshot")
            if "x" not in p or not shot or not it.get("instruction"):
                continue
            sp = Path(shot)
            sp = sp if sp.is_absolute() else ROOT / sp
            if sp.exists():
                rows.append({"shot": sp, "x": int(p["x"]), "y": int(p["y"]),
                             "ins": it["instruction"].strip(),
                             "screen": it.get("screen") or [2560, 1440]})

    groups = defaultdict(list)
    for r in rows:
        groups[tuple(phash(r["shot"]))].append(r)

    kept, gi = [], 0
    for v in groups.values():
        if len({(r["x"], r["y"]) for r in v}) < 2:
            continue
        base = arr(v[0]["shot"])
        if any(np.abs(arr(r["shot"]) - base).mean() > 0.02 for r in v[1:]):
            continue
        # 去重 (instruction, x, y)
        seen, uniq = set(), []
        for r in v:
            k = (r["ins"], r["x"], r["y"])
            if k in seen:
                continue
            seen.add(k)
            uniq.append(r)
        if len({(r["x"], r["y"]) for r in uniq}) < 2:
            continue
        kept.append({"group": f"g{gi:03d}", "image": str(v[0]["shot"]).replace("\\", "/"),
                     "screen": v[0]["screen"], "items": uniq})
        gi += 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    demo = []
    for g in kept:
        for j, r in enumerate(g["items"]):
            demo.append({"id": f"{g['group']}:{j}", "screenshot": g["image"],
                         "instruction": r["ins"], "action": "click",
                         "params": {"x": r["x"], "y": r["y"]},
                         "meta": {"app": "pair", "group": g["group"]},
                         "screen": g["screen"]})
    (OUT_DIR / "demo.json").write_text(json.dumps(demo, ensure_ascii=False), encoding="utf-8")

    summary = {"n_groups": len(kept), "n_rows": len(demo),
               "groups": [{"group": g["group"], "image": g["image"], "screen": g["screen"],
                           "items": [{"instruction": r["ins"], "x": r["x"], "y": r["y"]}
                                     for r in g["items"]]} for g in kept]}
    OUT_GROUPS.parent.mkdir(parents=True, exist_ok=True)
    OUT_GROUPS.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[out] {OUT_DIR / 'demo.json'}  rows={len(demo)}  groups={len(kept)}")
    print(f"[out] {OUT_GROUPS}")
    print("每组目标数分布:", sorted((len({(r['x'], r['y']) for r in g['items']}) for g in kept),
                                    reverse=True)[:10])
    return 0


if __name__ == "__main__":
    sys.exit(main())
