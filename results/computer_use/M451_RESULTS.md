# M451 结果：四类别最佳配方 batch size 消融 **451-ok**——batch 64 vs 32；GPU 总 **1013.01s（16.88 分钟）**；batch 32 对 Inkscape（1.9165 迄今最低）/Blender 更好，batch 64 更快（~10%）且 Scribus 0.0931 迄今最低、GIMP exact/near 1.0

> 日期：2026-12-22（今日训练 140.1/600、采集 0 cap null）　预注册：`M451_PREREG.md`（451-ok = 4 类别 × 2 batch = 8 次训练全部完成，指标完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **1013.01s = 16.88 分钟**；墙钟 1018.8s）；今日训练预算 **157.0/600 分钟**、训练次数 **104**、采集 **0（cap null）**。

---

## 1. 结果（四类别 dense 训练配对/固定留出 task%5==0/**expanded 评估配对**；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，dense + AdamW wd=0.1 + 每类别最佳 lr（Inkscape/Scribus/Blender 3e-4、GIMP 1e-3），seed0 余弦 400 epochs clip5 GPU；batch 64/32 均同配方重训；0 采集）

| 类别（单位） | batch | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | train_s |
|---|---:|---:|---:|---:|---:|---|---:|
| Inkscape v7 (svg_units) | 64 | 2.7027 | 0.5969 | 0.8062 | 0.5000 | 0.6667 / 0.5000 | 177.33 |
| | **32** | **1.9165** | **0.6977** | 0.8140 | **0.6250** | 0.6250 / 0.6250 | 195.69 |
| Scribus v1 (pt) | **64** | **0.0931** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 127.72 |
| | 32 | 0.1117 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 141.44 |
| Blender v1 (units) | 64 | 0.0008 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 44.17 |
| | **32** | **0.0004** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 49.06 |
| GIMP v1 (px) | **64** | 0.1363 | **1.0000** | 1.0000 | **1.0000** | **1.0 / 1.0** | 132.37 |
| | 32 | **0.1260** | 0.9427 | 1.0000 | 0.9014 | 1.0 / 0.9 | 145.23 |

- **判定 451-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_dense_wd01_bestlr_bs{64,32}_m451.pt`；`results/computer_use/m451_best_recipe_batch_ablation.json`）。
- **结论**：
  - **batch 64 训练 ~10% 更快**（如 Inkscape 177 vs 196s、Scribus 128 vs 141s、GIMP 132 vs 145s）；
  - **batch 64**：Scribus x MAE **0.0931**（迄今最低，exact/near 1.0）、GIMP exact/near **1.0/1.0**（no_op 1.0/1.0，x MAE 0.1363）；但 Inkscape 明显变差（2.7027/0.5969/0.5）；
  - **batch 32**：Inkscape x MAE **1.9165**（迄今最低，exact 0.6977、near 0.625）、Blender 0.0004（exact/near 1.0）、GIMP x MAE 0.1260 但 exact 0.9427/near 0.9014；
  - 建议：**Inkscape 用 batch 32**；Scribus/GIMP 可用 batch 64（更快+exact/near 更高）；Blender 两者均可（exact/near 1.0）。
- 8 次训练 GPU 1013.01s（16.88 分钟）；今日累计训练 104 次 157.0 分钟。

## 2. 边界

- 离线固定留出集（评估 expanded 配对）；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M452`：四类别最佳配方轮数消融——200 vs 800 epochs；8 次训练；0 采集）

- 预注册草案：四类别 dense 训练配对/固定留出/expanded 评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，dense + AdamW wd=0.1 + 每类别最佳 lr（Inkscape/Scribus/Blender 3e-4、GIMP 1e-3），seed0 batch32 clip5 GPU；比较 **200 epochs** 与 **800 epochs**（400 epochs 基线来自 M447/M449/M451），各 4 类别 = 8 次训练（0 采集）；报告留出 x MAE、dose exact/hit±1、near_target_exact、no_op prec/recall 与 train_s；**判定 452-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_dense_wd01_bestlr_ep{200,800}_m452.pt` + `results/computer_use/m452_best_recipe_epoch_ablation.json` + `M452_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录，stop_rule ≤30 分钟）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M451：四类别最佳配方 batch size 消融 **451-ok**（batch 64 vs 32，8 次训练 GPU 1013.01s=16.88 分钟；batch 32 最优 Inkscape 1.9165 最低/Blender 0.0004；batch 64 更快且 Scribus 0.0931 最低、GIMP exact/near 1.0；0 采集）；下一步 M452 最佳配方轮数消融（200 vs 800 epochs） |
