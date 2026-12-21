# M442 结果：四类别 batch size 消融 **442-ok**——batch 16 vs 64（基线 32）；GPU 总 **529.86s（8.83 分钟）**；batch 16 在 Scribus/Blender/GIMP x MAE 最优、Inkscape 略优，batch 64 更快且 Inkscape/GIMP exact/near 更高

> 日期：2026-12-22（今日训练 24.9/600、采集 0 cap null）　预注册：`M442_PREREG.md`（442-ok = 4 类别 × 2 batch = 8 次训练全部完成，指标完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **529.86s = 8.83 分钟**；墙钟 534.0s）；今日训练预算 **33.7/600 分钟**、训练次数 **32**、采集 **0（cap null）**。

---

## 1. 结果（四类别 expanded 配对/固定留出 task%5==0；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0 lr3e-4 余弦 400 epochs clip5 GPU；batch 16/64 新训练，batch 32 基线来自 M437/M439 同配方；0 采集）

| 类别（单位） | batch | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | train_s |
|---|---:|---:|---:|---:|---:|---|---:|
| Inkscape v7 (svg_units) | 16 | **2.4588** | 0.6977 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 90.27 |
| | 32 baseline | 2.4712 | 0.7054 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 108.84 |
| | 64 | 2.5122 | **0.8062** | 0.8062 | **0.7500** | 0.8571 / 0.7500 | 75.64 |
| Scribus v1 (pt) | 16 | **0.1788** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 76.29 |
| | 32 baseline | 0.1832 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 78.91 |
| | 64 | 0.2526 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 64.60 |
| Blender v1 (units) | 16 | **0.0003** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 42.49 |
| | 32 baseline | 0.0010 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 49.34 |
| | 64 | 0.0016 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 35.60 |
| GIMP v1 (px) | 16 | **0.2025** | 0.8790 | 1.0000 | 0.8028 | 1.0 / 0.8 | 78.57 |
| | 32 baseline | 0.2292 | 0.9108 | 1.0000 | 0.8451 | 1.0 / 0.8 | 83.51 |
| | 64 | 0.2353 | **0.9363** | 1.0000 | **0.9014** | 1.0 / **0.9** | 66.40 |

- **判定 442-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_bs{16,64}_m442.pt`；`results/computer_use/m442_batch_ablation.json`）。
- **结论**：
  - **batch 16 在 Scribus/Blender/GIMP 的 x MAE 最优、Inkscape 也略优于基线**（2.4588 vs 2.4712），但训练略慢于 64（因每 epoch 更新步数翻倍）；
  - **batch 64 训练最快**（每类别 ~15–25% 更快），且 **Inkscape exact 0.8062/near 0.75、GIMP exact 0.9363/near 0.9014/no_op 0.9 最高**，但 Scribus/Blender/GIMP x MAE 略逊；
  - **batch 32 仍均衡**；若追求 near/exact 可考虑 batch 64（且更快），若追求 x MAE 可用 batch 16。
- 8 次训练 GPU 529.86s（8.83 分钟）；今日累计训练 32 次 33.7 分钟。

## 2. 边界

- 离线固定留出集；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M443`：四类别权重衰减消融——weight_decay 0 vs 0.01（AdamW）；8 次训练；0 采集）

- 预注册草案：四类别 expanded 配对/固定留出；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 seed0 lr3e-4 余弦 400 epochs batch32 clip5 GPU；比较 **AdamW wd=0.01** 与 **wd=0.0（Adam 基线，来自 M437/M439）**，另跑 wd=0.01 与 wd=0.1 两配置 × 4 类别 = 8 次训练（0 采集）；报告留出 x MAE、dose exact/hit±1、near_target_exact、no_op prec/recall 与 train_s；**判定 443-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_wd{0,0.01}_m443.pt` + `results/computer_use/m443_weight_decay_ablation.json` + `M443_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M442：四类别 batch size 消融 **442-ok**（batch 16 vs 64，8 次训练 GPU 529.86s=8.83 分钟；batch 16 在 Scribus 0.1788、Blender 0.0003、GIMP x MAE 0.2025、Inkscape 2.4588 最优；batch 64 更快且 Inkscape exact 0.8062/near 0.75、GIMP exact 0.9363/near 0.9014 最高；0 采集）；下一步 M443 权重衰减消融 |
