# M449 预注册（四类别 dense+wd01 下学习率消融——lr 1e-3 vs 3e-4；8 次训练；0 采集）

> 日期：2026-12-22（今日训练 104.7/600 分钟；采集 0、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~18 分钟 GPU）；墙钟 ≤30 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景：M448 确认 dense 配对 + AdamW wd 0.1 为综合最佳配方（x MAE 均值 4/4 最低或持平；Scribus/Blender 全 exact/near 1.0）。M441 显示在 expanded+Adam 下 lr 1e-3 对 GIMP 有利；本步在 **dense+wd01** 下比较 **lr 1e-3 vs lr 3e-4**（3e-4 基线 seed0 来自 M447），四类别 × 两 lr = 8 次训练，配对/留出/评估与 M446/M447 相同（dense 训练配对、expanded 留出评估）。
> `moves:` M5-V 配方调优：四类别 dense+wd 0.1 下学习率消融（1e-3 vs 3e-4，8 次训练）。
> `expected_delta:` 四类别（Inkscape v7、Scribus v1、Blender v1、GIMP v1；同 M446 dense 训练配对/固定留出 task%5==0/expanded 评估配对）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，AdamW wd=0.1，seed0 余弦 400 epochs batch32 grad clip5 GPU；比较 **lr 1e-3** 与 **lr 3e-4**（dense+wd01 seed0 基线来自 M447），各 4 类别 = 8 次训练（0 采集；只用既有真实 PNG）；留出评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall 与 train_s；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_dense_wd01_lr{1e-3,3e-4}_m449.pt` + `results/computer_use/m449_dense_wd01_lr_ablation.json` + `M449_RESULTS.md`；**判定 449-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时一次批量训练 ≤30 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **449-ok**：4 类别 × 2 lr = 8 次训练全部完成，指标完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线学习率消融；0 live；0 采集；不重训 Florence。
