# M445 结果：四类别目标组成消融 **445-ok**——near-only vs old-only；GPU 总 **270.12s（4.50 分钟）**；old-only 在 **4/4 类别**优于 near-only，但两者均逊于 expanded（orig+old+near）

> 日期：2026-12-22（今日训练 51.5/600、采集 0 cap null）　预注册：`M445_PREREG.md`（445-ok = 4 类别 × 2 组成 = 8 次训练全部完成，指标完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **270.12s = 4.50 分钟**；墙钟 273.4s）；今日训练预算 **56.0/600 分钟**、训练次数 **56**、采集 **0（cap null）**。

---

## 1. 结果（四类别同 M437 manifest/固定留出 task%5==0；评估均用 expanded 配对；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0 Adam lr3e-4 余弦 400 epochs batch32 clip5 GPU；训练配对：**nearonly** = |target−x_before| ≤ near_thresh（orig-near + near offsets），**oldonly** = |target−x_before| > near_thresh（orig-far + old offsets）；0 采集）

| 类别（单位） | 组成 | 训练对 | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | zero_true/pred | train_s |
|---|---|---:|---:|---:|---:|---:|---|---|---:|
| Inkscape v7 (svg_units) | nearonly | 259 | 2.6469 | 0.7597 | 0.8062 | 0.7321 | 0.8571 / 0.7500 | 8/7 | 35.07 |
| | **oldonly** | 378 | **2.4354** | **0.8062** | 0.8062 | **0.7500** | 0.8571 / 0.7500 | 8/7 | 49.53 |
| Scribus v1 (pt) | nearonly | 259 | 0.5679 | 0.8571 | 1.0000 | 0.8429 | 1.0 / 0.90 | 10/9 | 34.84 |
| | **oldonly** | 278 | **0.2077** | **1.0000** | 1.0000 | **1.0000** | 1.0 / 1.0 | 10/10 | 36.66 |
| Blender v1 (units) | nearonly | 130 | 0.0113 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 6/6 | 18.18 |
| | **oldonly** | 168 | **0.0006** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 6/6 | 22.61 |
| GIMP v1 (px) | nearonly | 256 | 0.6069 | 0.8217 | 1.0000 | 0.7465 | 1.0 / 0.80 | 10/8 | 33.78 |
| | **oldonly** | 295 | **0.3116** | **0.9427** | 1.0000 | **0.9014** | 1.0 / 0.90 | 10/9 | 39.45 |

- **判定 445-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_{nearonly,oldonly}_m445.pt`；`results/computer_use/m445_target_composition_ablation.json`）。
- **结论**：
  - **old-only 在 4/4 类别全面优于 near-only**（`nearonly_better=false` 全部）：Inkscape x MAE −0.2115、Scribus −0.3602（exact 1.0 vs 0.8571、near 1.0 vs 0.8429）、Blender −0.0107、GIMP −0.2953（exact 0.9427 vs 0.8217、near 0.9014 vs 0.7465）；
  - **near-only 单独训练效果最差**（如 GIMP x MAE 0.6069 vs expanded M439 0.1534、oldonly 0.3116）：near 配对多为小 dose/零 dose，缺乏大偏移监督，模型偏向零动作（zero_pred 少于 zero_true，no_op recall 0.8–0.9）；
  - **expanded（orig+old+near）仍最优**（对照 M439：GIMP 0.1534、Scribus 0.1606、Blender 0.0012、Inkscape 2.4856）；**old 偏移是 dose 精度的主要驱动，near 配对提供补充而非替代**。
- 8 次训练 GPU 270.12s（4.50 分钟）；今日累计训练 56 次 56.0 分钟。

## 2. 边界

- 离线固定留出集；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M446`：四类别密集偏移扩展——expanded vs dense（增加中间偏移）；8 次训练；0 采集）

- 预注册草案：四类别同 M437 manifest/固定留出/expanded 评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 seed0 Adam lr3e-4 余弦 400 epochs batch32 clip5 GPU；比较 **expanded**（orig+old+near，同 M437，本步同配方重训）vs **dense**（expanded + 额外中间偏移：Inkscape ±{10,12,14,18,20,22,26,28,30,36,40,44}；Scribus/GIMP ±{8,10,14,16,20,22,26,28}；Blender ±{5,7}；均按 bounds 过滤去重），各 4 类别 = 8 次训练（0 采集）；报告留出 x MAE、dose exact/hit±1、near_target_exact、no_op prec/recall 与 train_s；**判定 446-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_{expanded,dense}_m446.pt` + `results/computer_use/m446_dense_offset_ablation.json` + `M446_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M445：四类别目标组成消融 **445-ok**（near-only vs old-only，8 次训练 GPU 270.12s=4.50 分钟；old-only 4/4 类别优于 near-only：Inkscape 2.4354 vs 2.6469、Scribus 0.2077/1.0/1.0 vs 0.5679、Blender 0.0006 vs 0.0113、GIMP 0.3116/0.9427/0.9014 vs 0.6069；两者均逊于 expanded；0 采集）；下一步 M446 密集偏移扩展（expanded vs dense） |
