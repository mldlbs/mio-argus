# M443 结果：四类别权重衰减消融 **443-ok**——AdamW wd 0.01 vs 0.1（基线 Adam wd 0）；GPU 总 **535.48s（8.92 分钟）**；wd 0.1 在 GIMP/Scribus/Blender 最优，wd 0.01 在 Inkscape 最优

> 日期：2026-12-22（今日训练 33.7/600、采集 0 cap null）　预注册：`M443_PREREG.md`（443-ok = 4 类别 × 2 wd = 8 次训练全部完成，指标完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **535.48s = 8.92 分钟**；墙钟 539.5s）；今日训练预算 **42.6/600 分钟**、训练次数 **40**、采集 **0（cap null）**。

---

## 1. 结果（四类别 expanded 配对/固定留出 task%5==0；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0 lr3e-4 余弦 400 epochs batch32 clip5 GPU；AdamW wd 0.01/0.1 新训练，wd=0 基线来自 M437/M439 同配方 Adam；0 采集）

| 类别（单位） | wd | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | train_s |
|---|---:|---:|---:|---:|---:|---|---:|
| Inkscape v7 (svg_units) | 0 baseline | 2.4712 | 0.7054 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 108.84 |
| | **0.01** | **2.3700** | 0.7054 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 83.68 |
| | 0.1 | 2.8093 | 0.6977 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 83.94 |
| Scribus v1 (pt) | 0 baseline | 0.1832 | **1.0000** | 1.0000 | **1.0000** | 1.0 / 1.0 | 78.91 |
| | 0.01 | **0.1744** | 0.9351 | 1.0000 | 0.9000 | 1.0 / 0.9 | 70.80 |
| | 0.1 | 0.1772 | **1.0000** | 1.0000 | **1.0000** | 1.0 / 1.0 | 70.87 |
| Blender v1 (units) | 0 baseline | 0.0010 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 49.34 |
| | 0.01 | 0.0008 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 39.73 |
| | **0.1** | **0.0007** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 39.78 |
| GIMP v1 (px) | 0 baseline | 0.2292 | 0.9108 | 1.0000 | 0.8451 | 1.0 / 0.8 | 83.51 |
| | 0.01 | 0.2830 | 0.8662 | 1.0000 | 0.7746 | 1.0 / 0.8 | 73.37 |
| | **0.1** | **0.1875** | **0.9363** | 1.0000 | **0.9014** | 1.0 / **0.9** | 73.31 |

- **判定 443-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_wd{0.01,0.1}_m443.pt`；`results/computer_use/m443_weight_decay_ablation.json`）。
- **结论**：
  - **wd 0.1（AdamW）整体最佳**：GIMP 0.1875/0.9363/0.9014/no_op 0.9（全面优于基线）、Scribus 0.1772 且 exact/near 1.0、Blender 0.0007 最低 x MAE 且 exact/near 1.0；仅 Inkscape 变差（2.8093 vs 2.4712）；
  - **wd 0.01**：Inkscape 最优 2.3700（比基线 −0.1012）、Scribus x MAE 0.1744 最低但 exact/near 降至 0.9351/0.9、GIMP 明显变差 0.2830/0.8662/0.7746；
  - **默认配方可升级为 AdamW wd=0.1**（GIMP/Scribus/Blender 收益，Inkscape 保持 wd 0.01 或 Adam）。
- 8 次训练 GPU 535.48s（8.92 分钟）；今日累计训练 40 次 42.6 分钟。

## 2. 边界

- 离线固定留出集；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M444`：四类别 AdamW wd 0.1 多 seed 复现——seed 1/2，8 次训练；0 采集）

- 预注册草案：四类别 expanded 配对/固定留出；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，AdamW wd=0.1，seed 1 与 seed 2（seed0 来自 M443），lr3e-4 余弦 400 epochs batch32 clip5 GPU；各 4 类别 = 8 次训练（0 采集）；报告每类别 seed0/1/2 的 x MAE、dose exact/hit±1、near_target_exact、no_op 的 mean±std 与逐 seed 值；**判定 444-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_wd0.1_s{1,2}_m444.pt` + `results/computer_use/m444_wd01_multiseed.json` + `M444_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M443：四类别权重衰减消融 **443-ok**（AdamW wd 0.01 vs 0.1，8 次训练 GPU 535.48s=8.92 分钟；wd 0.1 在 GIMP 0.1875/0.9363/0.9014、Scribus 0.1772/1.0/1.0、Blender 0.0007/1.0/1.0 最优；wd 0.01 在 Inkscape 2.3700 最优但 GIMP 变差；0 采集）；下一步 M444 wd 0.1 多 seed 复现 |
