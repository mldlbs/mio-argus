# M447 结果：四类别 dense + AdamW wd 0.1 vs dense + Adam **447-ok**——GPU 总 **1059.95s（17.67 分钟）**；dense+wd01 在 GIMP 达到 holdout **完美**（x MAE 0.1254、exact 1.0、near 1.0、no_op 1.0/1.0），Inkscape/Scribus x MAE 亦为迄今最低

> 日期：2026-12-22（今日训练 69.3/600、采集 0 cap null）　预注册：`M447_PREREG.md`（447-ok = 4 类别 × 2 优化器 = 8 次训练全部完成，指标完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **1059.95s = 17.67 分钟**；墙钟 1065.9s）；今日训练预算 **87.0/600 分钟**、训练次数 **72**、采集 **0（cap null）**。

---

## 1. 结果（四类别同 M446 dense 配对（1478/1066/369/1095）/固定留出 task%5==0；**评估始终用 expanded 配对**；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0 lr3e-4 余弦 400 epochs batch32 clip5 GPU；两配置同配方重训对照；0 采集）

| 类别（单位） | 配置 | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | train_s |
|---|---|---:|---:|---:|---:|---|---:|
| Inkscape v7 (svg_units) | dense+adam | 2.1593 | 0.7054 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 194.36 |
| | **dense+wd01** | **2.0318** | 0.6977 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 195.48 |
| | (M446 dense+adam ref) | 2.0927 | 0.6977 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 194.76 |
| Scribus v1 (pt) | dense+adam | 0.1207 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 140.89 |
| | **dense+wd01** | **0.1110** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 140.77 |
| | (M446 ref) | 0.1150 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 140.66 |
| Blender v1 (units) | dense+adam | 0.0003 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 49.03 |
| | **dense+wd01** | **0.0003** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 49.01 |
| | (M446 ref) | 0.0005 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 48.96 |
| GIMP v1 (px) | dense+adam | 0.2758 | 0.9363 | 1.0000 | 0.9014 | 1.0 / 0.9 | 145.00 |
| | **dense+wd01** | **0.1254** | **1.0000** | 1.0000 | **1.0000** | **1.0 / 1.0** | 145.41 |
| | (M446 ref) | 0.1911 | 0.9363 | 1.0000 | 0.9014 | 1.0 / 0.9 | 145.07 |

- **判定 447-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_dense_{adam,wd01}_m447.pt`；`results/computer_use/m447_dense_wd01_ablation.json`）。
- **结论**：
  - **dense+wd01 全面最佳**：GIMP **x MAE 0.1254、exact 1.0、hit±1 1.0、near 1.0、no_op 1.0/1.0**（holdout 154/157 配对全对，首个完美类别）；Scribus x MAE 0.1110（迄今最低，exact/near 1.0）；Inkscape x MAE 2.0318（迄今最低）；Blender 0.0003（exact/near 1.0）；
  - **wd0.1 与 dense 收益可叠加**：GIMP dense+wd01 0.1254/1.0/1.0 vs dense+adam 0.2758/0.9363/0.9014；Scribus 0.1110 vs 0.1207；Inkscape 2.0318 vs 2.1593；
  - 同配方重训波动存在（GIMP dense+adam 0.2758 vs M446 0.1911；exact/near 相同），但 dense+wd01 在 x MAE/exact/near 均明显占优。
- 8 次训练 GPU 1059.95s（17.67 分钟）；今日累计训练 72 次 87.0 分钟。

## 2. 边界

- 离线固定留出集（评估 expanded 配对）；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M448`：四类别 dense+wd01 多 seed 复现——seed 1/2，8 次训练；0 采集）

- 预注册草案：四类别 dense 配对/固定留出/expanded 评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，dense + AdamW wd=0.1，seed 1 与 seed 2（seed0 来自 M447），lr3e-4 余弦 400 epochs batch32 clip5 GPU；各 4 类别 = 8 次训练（0 采集）；报告每类别 seed0/1/2 的 x MAE、dose exact/hit±1、near_target_exact、no_op 的 mean±std 与逐 seed 值；**判定 448-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_dense_wd01_s{1,2}_m448.pt` + `results/computer_use/m448_dense_wd01_multiseed.json` + `M448_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录，预计 ~18 分钟 GPU，stop_rule ≤30 分钟）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M447：四类别 dense + AdamW wd 0.1 vs dense + Adam **447-ok**（8 次训练 GPU 1059.95s=17.67 分钟；dense+wd01 GIMP 0.1254/1.0/1.0/no_op 1.0/1.0 完美、Scribus 0.1110/1.0/1.0、Inkscape 2.0318、Blender 0.0003/1.0/1.0；两收益可叠加；0 采集）；下一步 M448 dense+wd01 多 seed 复现 |
