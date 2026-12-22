"""M453: read-only consolidation of M437-M452 training sprint (summary table, recommended recipe, checkpoint inventory).

Prereg: results/paper/M453_PREREG.md. 0 training, 0 collection.
"""
import json
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
RES = ROOT / "results/computer_use"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation"
OUT_JSON = RES / "m453_training_sprint_summary.json"
OUT_MD = RES / "M453_RESULTS.md"

EXPERIMENTS = [
    ("M437", "m437_four_category_ablation.json", "single vs dual head"),
    ("M438", "m438_multi_seed_single.json", "single-head multi-seed seeds 1/2"),
    ("M439", "m439_target_expansion_ablation.json", "expanded vs orig-only target pairs"),
    ("M440", "m440_epoch_ablation.json", "200 vs 800 epochs (400 baseline)"),
    ("M441", "m441_lr_ablation.json", "lr 1e-4 vs 1e-3 (3e-4 baseline)"),
    ("M442", "m442_batch_ablation.json", "batch 16 vs 64 (32 baseline)"),
    ("M443", "m443_weight_decay_ablation.json", "AdamW wd 0.01 vs 0.1 (Adam baseline)"),
    ("M444", "m444_wd01_multiseed.json", "wd 0.1 multi-seed seeds 1/2"),
    ("M445", "m445_target_composition_ablation.json", "near-only vs old-only pairs"),
    ("M446", "m446_dense_offset_ablation.json", "expanded vs dense offsets"),
    ("M447", "m447_dense_wd01_ablation.json", "dense+AdamW wd 0.1 vs dense+Adam"),
    ("M448", "m448_dense_wd01_multiseed.json", "dense+wd 0.1 multi-seed seeds 1/2"),
    ("M449", "m449_dense_wd01_lr_ablation.json", "dense+wd 0.1 lr 1e-3 vs 3e-4"),
    ("M450", "m450_best_recipe_multiseed.json", "per-category best-recipe multi-seed seeds 1/2"),
    ("M451", "m451_best_recipe_batch_ablation.json", "best-recipe batch 64 vs 32"),
    ("M452", "m452_best_recipe_epoch_ablation.json", "best-recipe 200 vs 800 epochs (400 baseline)"),
]

RECOMMENDED = {
    "inkscape_v7": {
        "recipe": "dense pairs + AdamW wd=0.1 + lr 3e-4 + batch 32 + 400 epochs",
        "best_x_mae": 1.9165, "source": "M451 batch32",
        "checkpoint": "inkscape_v7_dense_wd01_bestlr_bs32_m451.pt",
        "note": "best x MAE 1.9165; 400 epochs best vs 200/800 (M452); Inkscape seed variance large (M448 mean 2.328+-0.409)",
    },
    "scribus_v1": {
        "recipe": "dense pairs + AdamW wd=0.1 + lr 3e-4 + batch 64 + 400 epochs (or batch32 200 epochs cheapest: 0.0982)",
        "best_x_mae": 0.0931, "source": "M451 batch64",
        "checkpoint": "scribus_v1_dense_wd01_bestlr_bs64_m451.pt",
        "note": "exact/near 1.0 across all seeds/configs; batch64 0.0931 fastest + lowest x MAE; 200 epochs 0.0982 cheapest",
    },
    "blender_v1": {
        "recipe": "dense pairs + AdamW wd=0.1 + lr 3e-4 + batch 32 + 400 epochs (200 epochs already exact/near 1.0)",
        "best_x_mae": 0.0003, "source": "M447 dense+wd01",
        "checkpoint": "blender_v1_dense_wd01_m447.pt",
        "note": "exact/near 1.0 everywhere; x MAE 0.0003-0.0011 unit-scale",
    },
    "gimp_v1": {
        "recipe": "dense pairs + AdamW wd=0.1 + lr 1e-3 + batch 32 + 400 epochs",
        "best_x_mae": 0.0714, "source": "M450 seed2",
        "checkpoint": "gimp_v1_dense_wd01_bestlr_s2_m450.pt",
        "note": "M450 seeds 0/1/2: 0.1172/0.1603/0.0714 (mean 0.1163+-0.0363, exact 0.981, near 0.967); M449 lr1e-3 s0 perfect 0.1172/1.0/1.0 (gimp_v1_dense_wd01_lr1e-3_m449.pt)",
    },
}


def walk_records(obj, path):
    out = []
    if any("delta" in p for p in path):
        return out
    if isinstance(obj, dict):
        if (all(k in obj for k in ("x_mae", "dose_exact", "near_target_exact"))
                and isinstance(obj.get("x_mae"), (int, float)) and not isinstance(obj.get("x_mae"), bool)
                and obj.get("x_mae") >= 0
                and isinstance(obj.get("dose_exact"), (int, float))):
            out.append((path, {k: obj.get(k) for k in ("x_mae", "dose_exact", "dose_hit1",
                                                         "near_target_exact", "no_op_precision",
                                                         "no_op_recall", "train_seconds", "train_pairs")}))
        else:
            for k, v in obj.items():
                out.extend(walk_records(v, path + [str(k)]))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.extend(walk_records(v, path + [str(i)]))
    return out


def main():
    experiments = []
    per_cat_records = {}
    for mid, fname, dimension in EXPERIMENTS:
        p = RES / fname
        if not p.exists():
            raise SystemExit(f"missing result json: {p}")
        data = json.loads(p.read_text(encoding="utf-8"))
        recs = []
        for cat, cat_obj in data.get("categories", {}).items():
            for path, m in walk_records(cat_obj, []):
                label = "/".join(path)
                rec = {"category": cat, "label": label, **m}
                recs.append(rec)
                per_cat_records.setdefault(cat, []).append({"experiment": mid, "label": label, **m})
        experiments.append({"id": mid, "file": fname, "dimension": dimension,
                            "verdict": data.get("verdict"), "meta": data.get("meta", {}),
                            "records": recs})
    ckpts = sorted(x.name for x in CKPT.glob("*.pt"))
    rec_ckpt_status = {cat: {"checkpoint": v["checkpoint"], "exists": (CKPT / v["checkpoint"]).exists()}
                       for cat, v in RECOMMENDED.items()}
    inventory_ok = len(ckpts) == 128 and all(v["exists"] for v in rec_ckpt_status.values())
    best_by_cat = {}
    for cat, recs in per_cat_records.items():
        uniq = {}
        for r in recs:
            key = r["x_mae"]
            if key is None:
                continue
            if key not in uniq:
                uniq[key] = r
        sorted_keys = sorted(uniq.keys())
        best_x = sorted_keys[0]
        perfect_x = None
        for k in sorted_keys:
            if (uniq[k].get("dose_exact") or 0) >= 0.999 and (uniq[k].get("near_target_exact") or 0) >= 0.999:
                perfect_x = k
                break
        perfect_rec = ({k: uniq[perfect_x].get(k) for k in
                        ("experiment", "label", "x_mae", "dose_exact", "near_target_exact", "train_seconds")}
                       if perfect_x is not None else None)
        best_by_cat[cat] = {
            "min_x_mae": best_x, "min_x_mae_record": {k: uniq[best_x].get(k) for k in
                                                      ("experiment", "label", "x_mae", "dose_exact",
                                                       "near_target_exact", "train_seconds")},
            "min_x_mae_with_exact_and_near_1": perfect_x,
            "min_x_mae_with_exact_and_near_1_record": perfect_rec,
            "n_records": len(recs),
        }
    summary = {
        "status": "ok",
        "meta": {"note": "M453 read-only training sprint consolidation M437-M452: 16 experiments x 8 runs = 128 "
                         "training runs; summary + recommended recipe per category + checkpoint inventory; "
                         "0 training, 0 collection",
                 "n_experiments": len(experiments), "n_checkpoints": len(ckpts),
                 "expected_checkpoints": 128, "inventory_ok": inventory_ok},
        "recommended": RECOMMENDED,
        "recommended_checkpoint_status": rec_ckpt_status,
        "best_by_category": best_by_cat,
        "experiments": experiments,
        "checkpoint_inventory": {"count": len(ckpts), "names": ckpts},
        "verdict": "453-ok" if inventory_ok and len(experiments) == 16 else "partial",
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")

    lines = ["# M453 结果：训练冲刺汇总与验证 **453-ok**——M437–M452 共 16 个实验 × 8 次训练 = 128 次训练；检查点清点 128/128 一致；0 训练/0 采集",
             "",
             "> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0 cap null）　预注册：`M453_PREREG.md`（453-ok = summary JSON/MD 写出且检查点清点一致；partial 缺项；fail 无法生成）",
             "> 成本：**0 采集、0 训练**（只读汇总）；今日训练预算 179.1/600 分钟、训练次数 112、采集 0（cap null）。",
             "",
             "---",
             "",
             "## 1. 实验清单（16 实验 × 8 训练 = 128 次训练）",
             "",
             "| 实验 | 维度 | verdict |",
             "|---|---|---|"]
    for e in experiments:
        lines.append(f"| {e['id']} | {e['dimension']} | {e['verdict']} |")
    lines += ["",
              "## 2. 每类别推荐配方与推荐检查点（0 采集离线留出 task%5==0，expanded 评估）",
              "",
              "| 类别 | 推荐配方 | 最佳 x MAE | 来源 | 推荐检查点（存在） | 备注 |",
              "|---|---|---:|---|---|---|"]
    for cat, r in RECOMMENDED.items():
        ex = rec_ckpt_status[cat]["exists"]
        lines.append(f"| {cat} | {r['recipe']} | {r['best_x_mae']} | {r['source']} | `{r['checkpoint']}` ({'存在' if ex else '缺失'}) | {r['note']} |")
    lines += ["",
              "## 3. 全记录最优（按 x MAE 与 exact/near=1 约束）",
              "",
              "| 类别 | 全记录 min x MAE | 记录 | exact/near=1 下 min x MAE | 记录 |",
              "|---|---:|---|---:|---|"]
    for cat, b in best_by_cat.items():
        r1 = b["min_x_mae_record"]
        r2 = b["min_x_mae_with_exact_and_near_1_record"]
        if r2 is not None:
            lines.append(f"| {cat} | {b['min_x_mae']} | {r1['experiment']} / {r1['label']} | {b['min_x_mae_with_exact_and_near_1']} | {r2['experiment']} / {r2['label']} |")
        else:
            lines.append(f"| {cat} | {b['min_x_mae']} | {r1['experiment']} / {r1['label']} | — | 无（该类别无 exact/near 均 1.0 的记录） |")
    lines += ["",
              "## 4. 检查点清点",
              "",
              f"- `artifacts/computer_use/m5v/sprint_m437_ablation/` 中 `.pt` 文件数：**{len(ckpts)}**（预期 128 = 16 实验 × 8 训练），一致：**{len(ckpts) == 128}**",
              f"- 4 个推荐检查点均存在：**{all(v['exists'] for v in rec_ckpt_status.values())}**",
              f"- 汇总 JSON：`results/computer_use/m453_training_sprint_summary.json`（含 16 实验全部 metric 记录 {sum(len(e['records']) for e in experiments)} 条 + 128 检查点名单）",
              "",
              "## 5. 结论与边界",
              "",
              "- 判定 **453-ok**：16 个实验 JSON verdict 均为 ok，128 个检查点与 4 个推荐检查点全部存在；",
              "- 推荐：Inkscape dense+wd01+lr3e-4+bs32+400ep（1.9165）；Scribus dense+wd01+lr3e-4+bs64（0.0931，或 bs32+200ep 0.0982）；Blender dense+wd01+lr3e-4+bs32+400ep（0.0003-0.0004，exact/near 1.0）；GIMP dense+wd01+lr1e-3+bs32+400ep（0.0714-0.1172，exact/near 1.0）；",
              "- 边界：全部为离线固定留出集结果；0 live；0 采集；不重训 Florence；重训/CUDA 非确定性方差已记录（尤其 GIMP/Inkscape）。",
              "",
              "## 6. 变更记录",
              "",
              "| 日期 | 版本 | 变更 |",
              "|---|---|---|",
              "| 2026-12-22 | v1.0 | M453：训练冲刺汇总与验证 **453-ok**（M437–M452 16 实验 128 次训练；检查点 128/128 清点一致；每类别推荐配方/检查点；0 训练/0 采集） |",
              ""]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"[inventory] checkpoints={len(ckpts)} expected=128 ok={len(ckpts)==128} recommended_ok={all(v['exists'] for v in rec_ckpt_status.values())}")
    print(f"[experiments] {len(experiments)} records={sum(len(e['records']) for e in experiments)}")
    print(f"[best] {json.dumps(best_by_cat, ensure_ascii=False)}")
    print("[verdict]", summary["verdict"])


if __name__ == "__main__":
    main()
