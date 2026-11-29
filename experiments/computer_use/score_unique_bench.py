"""无重复目标清单的评分器（距离容差，按 seen / held-out 分开报）。

清单由 build_unique_bench.py 生成：每个 (截图, x, y) 只出现一次。
因为源数据只给点、不给框，命中用**距离容差**，并报整条曲线而不是单个阈值。

用法：
    python experiments/computer_use/score_unique_bench.py --pred <eval_resolution 输出.json>
"""
import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "artifacts/computer_use_inloop/unique_bench.json"
TOLS = (0.005, 0.01, 0.02, 0.05)      # 归一化屏幕宽度的距离容差


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred", default="", help="留空则跑「常数点」基线")
    ap.add_argument("--const", default="", help="常数点 'x,y'（归一化），默认用清单目标中位")
    ap.add_argument("--bench", default=str(BENCH))
    args = ap.parse_args()

    bench = json.loads(Path(args.bench).read_text(encoding="utf-8"))
    rows = bench["rows"]

    preds = {}
    if args.pred:
        d = json.loads(Path(args.pred).read_text(encoding="utf-8"))
        d = d[0] if isinstance(d, list) else d
        for r in d["rows"]:
            preds[r["id"]] = (r["px"], r["py"])       # 图像像素

    gx = np.array([r["point_norm"][0] for r in rows])
    gy = np.array([r["point_norm"][1] for r in rows])
    if args.const:
        cx, cy = (float(v) for v in args.const.split(","))
    else:
        cx, cy = float(np.median(gx)), float(np.median(gy))

    def err_of(r):
        W, H = r["image_size"]
        if preds:
            px, py = preds[r["id"]]
            return ((px / W - r["point_norm"][0]) ** 2 +
                    (py / H - r["point_norm"][1]) ** 2) ** 0.5
        return ((cx - r["point_norm"][0]) ** 2 + (cy - r["point_norm"][1]) ** 2) ** 0.5

    errs = np.array([err_of(r) for r in rows])
    split = np.array([r["split"] for r in rows])

    tag = Path(args.pred).name if args.pred else f"constant({cx:.3f},{cy:.3f})"
    print(f"清单: {len(rows)} 个唯一目标（seen {int((split=='seen').sum())} / "
          f"held-out {int((split=='held-out').sum())}）")
    print(f"预测: {tag}")
    print(f"中位误差: {np.median(errs):.4f}（归一化）≈ {np.median(errs)*2560:.0f}px")
    print()
    print(f"{'容差':>6} {'≈屏幕px':>8} {'全部':>8} {'seen':>8} {'held-out':>9}")
    for t in TOLS:
        a = (errs < t).mean()
        s = (errs[split == "seen"] < t).mean()
        h = (errs[split == "held-out"] < t).mean()
        print(f"{t:>6.3f} {t*2560:>8.0f} {a:>8.3f} {s:>8.3f} {h:>9.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
