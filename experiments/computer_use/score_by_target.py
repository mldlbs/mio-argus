"""按「行」和按「唯一目标」两种口径给 grounding 预测打分。

原因：216 条清单只有 45 个唯一目标，最多的一个重复 12 次；行加权会把同一个目标
算 12 遍，让"只命中一个热门目标"的模型看起来有 5.6%。见
results/computer_use/BENCHMARK_UNIT_AUDIT.md。

用法：
    python experiments/computer_use/score_by_target.py --pred <predictions.json>
    # pred 格式支持两种：
    #   {"rows":[{"id":..., "points":[[x,y]]}]}          归一化坐标（audit_predictions）
    #   [{"rows":[{"id":..., "px":..., "py":...}]}]      像素坐标（eval_resolution）
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAN = ROOT / "artifacts/computer_use_inloop/audit_manifest.json"


def target_key(row):
    return tuple(round(v, 1) for v in row["rect_img"])


def load_preds(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(d, list):
        d = d[0]
    out = {}
    for r in d["rows"]:
        if "points" in r and r["points"]:
            out[r["id"]] = ("norm", r["points"][0][0], r["points"][0][1])
        elif "px" in r:
            out[r["id"]] = ("px", r["px"], r["py"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred", required=True)
    args = ap.parse_args()

    man = {r["id"]: r for r in json.loads(MAN.read_text(encoding="utf-8"))["rows"]}
    preds = load_preds(args.pred)

    per_row, per_tgt = {}, defaultdict(list)
    for rid, (kind, a, b) in preds.items():
        m = man.get(rid)
        if not m:
            continue
        W, H = m["image_size"]
        x, y = (a * W, b * H) if kind == "norm" else (a, b)
        x1, y1, x2, y2 = m["rect_img"]
        ok = x1 <= x <= x2 and y1 <= y <= y2
        per_row[rid] = ok
        per_tgt[target_key(m)].append(ok)

    n_row, n_tgt = len(per_row), len(per_tgt)
    row_rate = sum(per_row.values()) / max(n_row, 1)
    tgt_mean = sum(sum(v) / len(v) for v in per_tgt.values()) / max(n_tgt, 1)
    tgt_any = sum(1 for v in per_tgt.values() if any(v)) / max(n_tgt, 1)
    tgt_all = sum(1 for v in per_tgt.values() if all(v)) / max(n_tgt, 1)

    print(f"pred = {args.pred}")
    print(f"  按行      : {sum(per_row.values())}/{n_row} = {row_rate:.4f}")
    print(f"  按目标均值: {tgt_mean:.4f}（{n_tgt} 个唯一目标）")
    print(f"  目标命中率: {tgt_any:.4f}（至少中一次） / {tgt_all:.4f}（每次都中）")
    print(f"  → 行加权放大了 {row_rate / max(tgt_mean, 1e-9):.2f}×")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
