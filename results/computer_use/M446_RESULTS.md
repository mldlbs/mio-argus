# M446 结果：四类别密集偏移扩展 **446-ok**——expanded vs dense；GPU 总 **797.03s（13.28 分钟）**；dense 在 **4/4 类别**按规则优于 expanded（Inkscape x MAE 2.0927 为迄今最佳、Scribus 0.1150、Blender 0.0005、GIMP exact/near 0.9363/0.9014）

> 日期：2026-12-22（今日训练 56.0/600、采集 0 cap null）　预注册：`M446_PREREG.md`（446-ok = 4 类别 × 2 配方 = 8 次训练全部完成，指标完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **797.03s = 13.28 分钟**；墙钟 801.8s；dense 训练对约为 expanded 的 1.24–2.3×，故耗时约 2×）；今日训练预算 **69.3/600 分钟**、训练次数 **64**、采集 **0（cap null）**。

---

## 1. 结果（四类别同 M437 manifest/固定留出 task%5==0；**评估始终用 expanded 配对**；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0 Adam lr3e-4 余弦 400 epochs batch32 clip5 GPU；训练配对：**expanded** = orig+old+near（同 M437 配方重训）vs **dense** = expanded + 额外中间偏移（Inkscape ±{10,12,14,18,20,22,26,28,30,36,40,44}；Scribus/GIMP ±{8,10,14,16,20,22,26,28}；Blender ±{5,7}；bounds 过滤去重）；0 采集）

| 类别（单位） | 配方 | 训练对 | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | train_s |
|---|---|---:|---:|---:|---:|---:|---|---:|
| Inkscape v7 (svg_units) | expanded | 637 | 2.4713 | 0.7054 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 83.60 |
| | **dense** | 1478 | **2.0927** | 0.6977 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 194.76 |
| Scribus v1 (pt) | expanded | 537 | 0.1158 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 70.78 |
| | **dense** | 1066 | **0.1150** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 140.66 |
| Blender v1 (units) | expanded | 298 | 0.0016 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 39.79 |
| | **dense** | 369 | **0.0005** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 48.96 |
| GIMP v1 (px) | expanded | 551 | 0.2841 | 0.8790 | 1.0000 | 0.8028 | 1.0 / 0.8 | 73.41 |
| | **dense** | 1095 | **0.1911** | **0.9363** | 1.0000 | **0.9014** | 1.0 / **0.9** | 145.07 |

- **判定 446-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_{expanded,dense}_m446.pt`；`results/computer_use/m446_dense_offset_ablation.json`）。
- **结论**：
  - **dense 4/4 类别满足 `dense_better`（x MAE ≤ expanded 且 near ≥ expanded）**：Inkscape x MAE −0.3786（2.0927 为四类别实验迄今最佳 x MAE）、Scribus −0.0008（0.1150 亦为最佳，exact/near 1.0）、Blender −0.0011（0.0005 最佳，exact/near 1.0）、GIMP x MAE −0.0930、exact +0.0573、near +0.0986、no_op recall 0.9；
  - **成本**：dense 训练对 1.24–2.3×，训练时间约 2×（+~7 分钟/批）；
  - **与 M443/M444 wd 0.1 相比**：dense（Adam wd=0）在 Inkscape x MAE 2.0927 明显优于 wd0.1（2.79±0.37），GIMP dense 0.1911/0.9363/0.9014 与 wd0.1（0.1867±0.0474/0.9384/0.9014）相当。
- 8 次训练 GPU 797.03s（13.28 分钟）；今日累计训练 64 次 69.3 分钟。

## 2. 边界

- 离线固定留出集（评估 expanded 配对）；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M447`：四类别 dense 配对 + AdamW wd 0.1 vs dense + Adam wd 0；8 次训练；0 采集）

- 预注册草案：四类别 dense 配对（同 M446）/固定留出/expanded 评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 seed0 lr3e-4 余弦 400 epochs batch32 clip5 GPU；比较 **dense + AdamW wd=0.1** 与 **dense + Adam wd=0**（后者复用 M446 dense 结果，另重训一次保证同 seed 对照），各 4 类别 = 8 次训练（0 采集）；报告留出 x MAE、dose exact/hit±1、near_target_exact、no_op prec/recall 与 train_s；**判定 447-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_dense_{adam,wd01}_m447.pt` + `results/computer_use/m447_dense_wd01_ablation.json` + `M447_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M446：四类别密集偏移扩展 **446-ok**（expanded vs dense，8 次训练 GPU 797.03s=13.28 分钟；dense 4/4 优于 expanded：Inkscape 2.0927 vs 2.4713、Scribus 0.1150 vs 0.1158、Blender 0.0005 vs 0.0016、GIMP 0.1911/0.9363/0.9014 vs 0.2841/0.879/0.8028；dense 训练时间约 2×；0 采集）；下一步 M447 dense+AdamW wd0.1 消融 |
