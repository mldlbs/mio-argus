# M441 预注册（四类别学习率消融——lr 1e-4 vs 1e-3，基线 3e-4；8 次训练；0 采集）

> 日期：2026-12-22（今日训练 16.0/600 分钟；采集 0、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~10–12 分钟）；墙钟 ≤20 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景：M437–M440 已确认 single-head 127,009 参数、expanded 目标配对（orig+old+near）、400 epochs 默认最优（Inkscape/Blender 200 足够）；本步检验学习率敏感性：**lr 1e-4 vs lr 1e-3**（3e-4 基线来自 M437/M439），四类别 × 两 lr = 8 次训练，固定留出集相同。
> `moves:` M5-V 训练吞吐+配方验证：四类别学习率消融（1e-4 vs 1e-3，8 次训练）。
> `expected_delta:` 四类别（Inkscape v7、Scribus v1、Blender v1、GIMP v1；同 M437 manifest/expanded 配对/固定留出 task%5==0）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0，余弦 400 epochs batch32 grad clip5 GPU；对每类别分别训练 **lr 1e-4** 与 **lr 1e-3**（各 1 次 = 8 次训练；0 采集；只用既有真实 PNG）；留出评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall 与 train_s；与 lr 3e-4 基线（M437/M439 expanded seed0）对照；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_lr{1e-4,1e-3}_m441.pt` + `results/computer_use/m441_lr_ablation.json` + `M441_RESULTS.md`；**判定 441-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时一次批量训练 ≤20 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **441-ok**：4 类别 × 2 lr = 8 次训练全部完成，指标完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线学习率消融；0 live；0 采集；不重训 Florence。
