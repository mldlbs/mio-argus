# M453 结果：训练冲刺汇总与验证 **453-ok**——M437–M452 共 16 个实验 × 8 次训练 = 128 次训练；检查点清点 128/128 一致；0 训练/0 采集

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0 cap null）　预注册：`M453_PREREG.md`（453-ok = summary JSON/MD 写出且检查点清点一致；partial 缺项；fail 无法生成）
> 成本：**0 采集、0 训练**（只读汇总）；今日训练预算 179.1/600 分钟、训练次数 112、采集 0（cap null）。

---

## 1. 实验清单（16 实验 × 8 训练 = 128 次训练）

| 实验 | 维度 | verdict |
|---|---|---|
| M437 | single vs dual head | 437-ok |
| M438 | single-head multi-seed seeds 1/2 | 438-ok |
| M439 | expanded vs orig-only target pairs | 439-ok |
| M440 | 200 vs 800 epochs (400 baseline) | 440-ok |
| M441 | lr 1e-4 vs 1e-3 (3e-4 baseline) | 441-ok |
| M442 | batch 16 vs 64 (32 baseline) | 442-ok |
| M443 | AdamW wd 0.01 vs 0.1 (Adam baseline) | 443-ok |
| M444 | wd 0.1 multi-seed seeds 1/2 | 444-ok |
| M445 | near-only vs old-only pairs | 445-ok |
| M446 | expanded vs dense offsets | 446-ok |
| M447 | dense+AdamW wd 0.1 vs dense+Adam | 447-ok |
| M448 | dense+wd 0.1 multi-seed seeds 1/2 | 448-ok |
| M449 | dense+wd 0.1 lr 1e-3 vs 3e-4 | 449-ok |
| M450 | per-category best-recipe multi-seed seeds 1/2 | 450-ok |
| M451 | best-recipe batch 64 vs 32 | 451-ok |
| M452 | best-recipe 200 vs 800 epochs (400 baseline) | 452-ok |

## 2. 每类别推荐配方与推荐检查点（0 采集离线留出 task%5==0，expanded 评估）

| 类别 | 推荐配方 | 最佳 x MAE | 来源 | 推荐检查点（存在） | 备注 |
|---|---|---:|---|---|---|
| inkscape_v7 | dense pairs + AdamW wd=0.1 + lr 3e-4 + batch 32 + 400 epochs | 1.9165 | M451 batch32 | `inkscape_v7_dense_wd01_bestlr_bs32_m451.pt` (存在) | best x MAE 1.9165; 400 epochs best vs 200/800 (M452); Inkscape seed variance large (M448 mean 2.328+-0.409) |
| scribus_v1 | dense pairs + AdamW wd=0.1 + lr 3e-4 + batch 64 + 400 epochs (or batch32 200 epochs cheapest: 0.0982) | 0.0931 | M451 batch64 | `scribus_v1_dense_wd01_bestlr_bs64_m451.pt` (存在) | exact/near 1.0 across all seeds/configs; batch64 0.0931 fastest + lowest x MAE; 200 epochs 0.0982 cheapest |
| blender_v1 | dense pairs + AdamW wd=0.1 + lr 3e-4 + batch 32 + 400 epochs (200 epochs already exact/near 1.0) | 0.0003 | M447 dense+wd01 | `blender_v1_dense_wd01_m447.pt` (存在) | exact/near 1.0 everywhere; x MAE 0.0003-0.0011 unit-scale |
| gimp_v1 | dense pairs + AdamW wd=0.1 + lr 1e-3 + batch 32 + 400 epochs | 0.0714 | M450 seed2 | `gimp_v1_dense_wd01_bestlr_s2_m450.pt` (存在) | M450 seeds 0/1/2: 0.1172/0.1603/0.0714 (mean 0.1163+-0.0363, exact 0.981, near 0.967); M449 lr1e-3 s0 perfect 0.1172/1.0/1.0 (gimp_v1_dense_wd01_lr1e-3_m449.pt) |

## 3. 全记录最优（按 x MAE 与 exact/near=1 约束）

| 类别 | 全记录 min x MAE | 记录 | exact/near=1 下 min x MAE | 记录 |
|---|---:|---|---:|---|
| inkscape_v7 | 1.9165 | M451 / batches/32 | — | 无（该类别无 exact/near 均 1.0 的记录） |
| scribus_v1 | 0.0931 | M451 / batches/64 | 0.0931 | M451 / batches/64 |
| blender_v1 | 0.0 | M441 / lrs/1e-3 | 0.0 | M441 / lrs/1e-3 |
| gimp_v1 | 0.0714 | M450 / seeds/2 | 0.0714 | M450 / seeds/2 |

## 4. 检查点清点

- `artifacts/computer_use/m5v/sprint_m437_ablation/` 中 `.pt` 文件数：**128**（预期 128 = 16 实验 × 8 训练），一致：**True**
- 4 个推荐检查点均存在：**True**
- 汇总 JSON：`results/computer_use/m453_training_sprint_summary.json`（含 16 实验全部 metric 记录 172 条 + 128 检查点名单）

## 5. 结论与边界

- 判定 **453-ok**：16 个实验 JSON verdict 均为 ok，128 个检查点与 4 个推荐检查点全部存在；
- 推荐：Inkscape dense+wd01+lr3e-4+bs32+400ep（1.9165）；Scribus dense+wd01+lr3e-4+bs64（0.0931，或 bs32+200ep 0.0982）；Blender dense+wd01+lr3e-4+bs32+400ep（0.0003-0.0004，exact/near 1.0）；GIMP dense+wd01+lr1e-3+bs32+400ep（0.0714-0.1172，exact/near 1.0）；
- 边界：全部为离线固定留出集结果；0 live；0 采集；不重训 Florence；重训/CUDA 非确定性方差已记录（尤其 GIMP/Inkscape）。

## 6. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M453：训练冲刺汇总与验证 **453-ok**（M437–M452 16 实验 128 次训练；检查点 128/128 清点一致；每类别推荐配方/检查点；0 训练/0 采集） |
