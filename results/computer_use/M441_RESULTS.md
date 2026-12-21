# M441 结果：四类别学习率消融 **441-ok**——lr 1e-4 vs 1e-3（基线 3e-4）；GPU 总 **534.87s（8.91 分钟）**；3e-4 对 Inkscape 仍最优，1e-3 在 GIMP 的 exact/near/no_op 更好、Blender x MAE 0.0，1e-4 普遍更差

> 日期：2026-12-22（今日训练 16.0/600、采集 0 cap null）　预注册：`M441_PREREG.md`（441-ok = 4 类别 × 2 lr = 8 次训练全部完成，指标完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **534.87s = 8.91 分钟**；墙钟 539.0s）；今日训练预算 **24.9/600 分钟**、训练次数 **24**、采集 **0（cap null）**。

---

## 1. 结果（四类别 expanded 配对/固定留出 task%5==0；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0 余弦 400 epochs batch32 clip5 GPU；lr 1e-4/1e-3 新训练，lr 3e-4 基线来自 M437/M439 同配方；0 采集）

| 类别（单位） | lr | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | train_s |
|---|---:|---:|---:|---:|---:|---|---:|
| Inkscape v7 (svg_units) | 1e-4 | 3.0501 | 0.6047 | 0.8062 | 0.5000 | 0.5714 / 0.5000 | 83.72 |
| | **3e-4 baseline** | **2.4712** | **0.7054** | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 108.84 |
| | 1e-3 | 3.4575 | 0.6899 | 0.6899 | 0.6250 | 0.7143 / 0.6250 | 83.62 |
| Scribus v1 (pt) | 1e-4 | 0.3629 | 0.8766 | 1.0000 | 0.8000 | 1.0 / 0.8 | 70.75 |
| | 3e-4 baseline | 0.1832 | **1.0000** | 1.0000 | **1.0000** | 1.0 / 1.0 | 78.91 |
| | 1e-3 | **0.1698** | 0.9351 | 1.0000 | 0.9000 | 1.0 / 0.9 | 70.84 |
| Blender v1 (units) | 1e-4 | 0.0021 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 39.68 |
| | 3e-4 baseline | 0.0010 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 49.34 |
| | **1e-3** | **0.0000** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 39.69 |
| GIMP v1 (px) | 1e-4 | 0.2906 | 0.8790 | 1.0000 | 0.8028 | 1.0 / 0.8 | 73.33 |
| | 3e-4 baseline | 0.2292 | 0.9108 | 1.0000 | 0.8451 | 1.0 / 0.8 | 83.51 |
| | 1e-3 | 0.2483 | **0.9363** | 1.0000 | **0.9014** | 1.0 / **0.9** | 73.24 |

- **判定 441-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_lr{1e-4,1e-3}_m441.pt`；`results/computer_use/m441_lr_ablation.json`）。
- **结论**：
  - **lr 1e-4 普遍更差**（四类别 x MAE/near 均低于基线；Scribus 0.3629 vs 0.1832、Inkscape 3.0501 vs 2.4712、GIMP 0.2906 vs 0.2292）；
  - **lr 1e-3 分化**：Inkscape 变差（3.4575 vs 2.4712）、Scribus x MAE 略低（0.1698）但 exact/near 降至 0.9351/0.9、Blender x MAE 0.0（完美）、**GIMP 提升**（exact 0.9363 vs 0.9108、near 0.9014 vs 0.8451、no_op recall 0.9 vs 0.8）；
  - **默认 lr 3e-4 仍合理**（Inkscape/Scribus 最优或接近最优）；**GIMP 可考虑 lr 1e-3**（near/exact 更高）。
- 8 次训练 GPU 534.87s（8.91 分钟）；今日累计训练 24 次 24.9 分钟。

## 2. 边界

- 离线固定留出集；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M442`：四类别 batch size 消融——batch 16 vs 64（基线 32）；8 次训练；0 采集）

- 预注册草案：四类别 expanded 配对/固定留出；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 seed0 lr3e-4 余弦 400 epochs clip5 GPU；比较 **batch 16** 与 **batch 64**（32 基线来自 M437/M439），各 4 类别 = 8 次训练（0 采集）；报告留出 x MAE、dose exact/hit±1、near_target_exact、no_op prec/recall 与 train_s；**判定 442-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_bs{16,64}_m442.pt` + `results/computer_use/m442_batch_ablation.json` + `M442_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M441：四类别学习率消融 **441-ok**（lr 1e-4 vs 1e-3，8 次训练 GPU 534.87s=8.91 分钟；1e-4 普遍更差；3e-4 对 Inkscape 2.4712/0.7054 最优、Scribus 0.1832/1.0/1.0 最优；1e-3 在 GIMP 0.2483/0.9363/0.9014 提升、Blender x MAE 0.0；0 采集）；下一步 M442 batch size 消融（16 vs 64） |
