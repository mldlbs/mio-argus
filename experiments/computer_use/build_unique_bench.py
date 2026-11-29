"""构建「无重复目标」清单：inloop 示范按 (截图, x, y) 去重，一个目标只出现一次。

背景：216 条冻结清单只有 45 个唯一目标，一个常数点就能拿 5.56%（见
results/computer_use/BENCHMARK_UNIT_AUDIT.md）。本脚本从 1026 条带坐标示范里
构造一个每个目标只出现一次的清单，并标出「训练见过 / 留出」。

输出：artifacts/computer_use_inloop/unique_bench.json（artifacts 不入 git）
用法：python experiments/computer_use/build_unique_bench.py
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

from train_inloop import load_demos, split_by_task  # noqa: E402

OUT = ROOT / "artifacts/computer_use_inloop/unique_bench.json"


def main():
    rows, _ = load_demos(ROOT / "artifacts/computer_use_inloop", ["qgis", "notepad"])
    with_xy = []
    for r in rows:
        p = r.get("params") or {}
        if "x" not in p or "y" not in p:
            continue
        with_xy.append(r)

    # 同图同点 = 同一目标；保留一条
    seen, uniq = set(), []
    for r in with_xy:
        k = (Path(r["_screenshot"]).as_posix(), int(r["params"]["x"]), int(r["params"]["y"]))
        if k in seen:
            continue
        seen.add(k)
        uniq.append(r)

    # 与 F1 训练一致的 seen / held-out 划分
    _, val_rows, _ = split_by_task(rows, 0.25, 42)
    held_ids = {r["id"] for r in val_rows}

    size_cache, out = {}, []
    for i, r in enumerate(uniq):
        shot = Path(r["_screenshot"])
        if shot not in size_cache:
            with Image.open(shot) as im:
                size_cache[shot] = list(im.size)
        W, H = size_cache[shot]
        screen = r.get("screen") or [2560, 1440]
        x, y = r["params"]["x"], r["params"]["y"]
        out.append({
            "id": f"ub{i:05d}",
            "src_id": r.get("id"),
            "image": str(shot),
            "image_size": [W, H],
            "screen": list(screen),
            "instruction": r["instruction"],
            "point_norm": [round(x / screen[0], 5), round(y / screen[1], 5)],
            "split": "held-out" if r["id"] in held_ids else "seen",
            "app": r.get("_app"),
        })

    payload = {"n": len(out),
               "n_seen": sum(1 for r in out if r["split"] == "seen"),
               "n_held": sum(1 for r in out if r["split"] == "held-out"),
               "note": "unique (screenshot, x, y)；距离容差评分，见 score_unique_bench.py",
               "rows": out}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[out] {OUT}")
    print(f"  唯一目标 {len(out)}（seen {payload['n_seen']} / held-out {payload['n_held']}）")
    from collections import Counter
    print("  图片尺寸:", Counter(tuple(r["image_size"]) for r in out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
