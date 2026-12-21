# M439 结果：四类别目标扩展消融 **439-ok**——expanded（orig+old+near）在 **4/4 类别**全面优于 orig-only；GPU 总 **287.20s（4.79 分钟）**

> 日期：2026-12-22（今日训练 0/600、采集 0 cap null）　预注册：`M439_PREREG.md`（439-ok = 4 类别 × 2 配方 = 8 次训练全部完成，指标完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **287.20s = 4.79 分钟**；墙钟 290.6s；orig-only 每次仅 ~4–6s，expanded 每次 ~40–84s）；今日训练预算 **4.8/600 分钟**、训练次数 **8**、采集 **0（cap null）**。

---

## 1. 结果（四类别同 M437/M438 manifest/固定留出 task%5==0；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0 lr3e-4 余弦 400 epochs batch32 clip5 GPU；训练配对：**expanded** = orig+old+near（同 M437），**origonly** = 每步仅任务原目标 1 个配对；**留出评估均用 expanded 配对**保证可比；0 采集）

| 类别（单位） | 配方 | 训练对 | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | zero_true/pred | train_s |
|---|---|---:|---:|---:|---:|---:|---|---|---:|
| Inkscape v7 (svg_units) | **expanded** | 637 | **2.4856** | **0.5969** | **0.8062** | **0.5000** | 0.5714 / 0.5000 | 8/7 | 83.64 |
| | origonly | 37 | 4.2730 | 0.3876 | 0.7209 | 0.2500 | 0.3333 / 0.2500 | 8/6 | 5.57 |
| Scribus v1 (pt) | **expanded** | 537 | **0.1606** | **1.0000** | **1.0000** | **1.0000** | 1.0 / 1.0 | 10/10 | 70.52 |
| | origonly | 34 | 0.9012 | 0.5909 | 0.9416 | 0.3571 | 0.75 / 0.30 | 10/4 | 5.56 |
| Blender v1 (units) | **expanded** | 298 | **0.0012** | **1.0000** | **1.0000** | **1.0000** | 1.0 / 1.0 | 6/6 | 39.52 |
| | origonly | 26 | 0.1720 | 0.9412 | 1.0000 | 0.9333 | 1.0 / 1.0 | 6/6 | 3.52 |
| GIMP v1 (px) | **expanded** | 551 | **0.1534** | **0.9427** | **1.0000** | **0.9014** | 1.0 / 0.90 | 10/9 | 73.30 |
| | origonly | 36 | 1.2137 | 0.6115 | 0.8726 | 0.3803 | 0.6667 / 0.40 | 10/6 | 5.57 |

- **判定 439-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_{expanded,origonly}_m439.pt`；`results/computer_use/m439_target_expansion_ablation.json`）。
- **结论**：**expanded 目标配对在 4/4 类别全面优于 orig-only**（`expanded_better=true` 全部）：
  - Inkscape：x MAE −1.7874、exact +0.2093、near +0.25；
  - Scribus：x MAE −0.7406、exact +0.4091、near +0.6429；
  - Blender：x MAE −0.1708、exact +0.0588、near +0.0667；
  - GIMP：x MAE −1.0603、exact +0.3312、near +0.5211。
  - orig-only 因每类别仅 26–37 个训练配对，严重欠拟合（GIMP x MAE 1.21 vs 0.15；Scribus 0.90 vs 0.16）；**Sprint 3 目标扩展（orig+old+near）假设得到直接训练对照支持**。
- 8 次训练 GPU 287.20s（4.79 分钟）；今日累计训练 8 次 4.8 分钟。

## 2. 边界

- 离线固定留出集（expanded 评估配对）；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M440`：四类别训练轮数消融——200 vs 800 epochs（expanded single-head seed0）；8 次训练；0 采集）

- 预注册草案：四类别 expanded 配对/固定留出；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 seed0 lr3e-4 余弦、batch32 clip5 GPU；比较 **200 epochs** 与 **800 epochs**（当前 400 epochs 为 M437/M439 基线），各 4 类别 = 8 次训练（0 采集）；报告留出 x MAE、dose exact/hit±1、near_target_exact、no_op prec/recall 与 train_s；**判定 440-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_exp{200,800}_m440.pt` + `results/computer_use/m440_epoch_ablation.json` + `M440_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M439：四类别目标扩展消融 **439-ok**（expanded vs orig-only，8 次训练 GPU 287.20s=4.79 分钟；expanded 4/4 类别全面占优：Inkscape x MAE 2.4856 vs 4.273、Scribus 0.1606 vs 0.9012、Blender 0.0012 vs 0.172、GIMP 0.1534 vs 1.2137；near 全面更高；0 采集）；下一步 M440 轮数消融（200 vs 800 epochs） |
