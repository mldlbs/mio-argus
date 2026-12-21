# M437 预注册（四类别批量训练消融冲刺：single-head vs dual-head × Inkscape/Scribus/Blender/GIMP；8 次训练；0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~6–10 分钟）；墙钟 ≤15 分钟）
> 背景：用户指出训练量偏低；M5-V 四类别数据/策略/live 已收口（120/120 live），但每类别此前只训练 1 个 single-head 模型。本步做批量训练消融：四类别固定留出集上各训练 **single-head（127,009 参数，1000·MSE）vs dual-head（129,024 参数，1000·MSE+CE）**，共 8 次训练，统一 seed0 / lr3e-4 / 余弦 400 epochs / batch32 / grad clip5 / GPU，报告每类别两头部指标与胜负。
> `moves:` M5-V 批量训练消融：在四类别固定留出集上批量训练 single vs dual head（8 次训练），提高训练吞吐并检验结构选择是否跨类别一致。
> `expected_delta:` 对四类别（Inkscape v5 manifest、Scribus v1、Blender v1、GIMP v1）各自：固定留出 task%5==0（6 tasks），训练 24 tasks；目标配对 orig + old offsets + near offsets（各自定义，dose=clamp(round((target−x)/step), −max_keys, max_keys)；Inkscape step2.0/max15/old±{8..48}/near±{0..6}/bounds[6,214]/x_norm400；Scribus step1.0/max15/old±{6..30}/near±{0..6}/[12,216]/x_norm400；Blender step1.0/max8/old±{3,4,6,8}/near±{0..2}/[−8,8]/x_norm20；GIMP step1.0/max15/old±{6..30}/near±{0..6}/[12,216]/x_norm400）；分别训练 `PixelPolicyInkscapeXOnly`（127,009 参数，loss 1000·MSE(x/x_norm)）与 `PixelPolicyInkscapeV2`（129,024 参数，loss 1000·MSE(x/x_norm)+CE(dose+15)），各 1 次 seed0 训练；在固定留出集评测：x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op_precision/recall、zero_true/pred；每类别比较 single vs dual（single 胜 = x MAE≤dual 且 near_target_exact≥dual）；保存 8 个检查点到 `artifacts/computer_use/m5v/sprint_m437_ablation/` + `results/computer_use/m437_four_category_ablation.json` + `M437_RESULTS.md`；**判定 437-ok = 8 次训练全部完成并产出完整指标**；0 采集；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 一次批量训练 ≤15 分钟（单次训练 ≤90 分钟），0 采集；只用四类别既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **437-ok**：4 类别 × 2 头部 = 8 次训练全部完成，指标完整并保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线批量消融；0 live；0 采集；不宣称 live/成本；不重训 Florence。
