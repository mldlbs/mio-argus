# M439 预注册（四类别目标扩展消融——expanded vs orig-only 目标配对；8 次训练；0 采集）

> 日期：2026-12-22（新预算日；训练 0/600、采集 0；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~9 分钟）；墙钟 ≤20 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景：M437/M438 已完成 single vs dual 消融与多 seed 复现（single-head 127,009 参数 3/4 类别占优、Scribus/Blender 稳定、GIMP 稳定、Inkscape 方差较大）。本步检验 Sprint 3 数据引擎核心假设：**目标配对扩展（orig+old+near）是否优于只用任务原目标（orig-only）**——四类别 × 两配方 = 8 次训练，固定留出集相同（均用 expanded 配对评估，保证可比）。
> `moves:` M5-V 训练吞吐+数据引擎验证：四类别目标扩展消融（expanded vs orig-only，8 次训练）。
> `expected_delta:` 四类别（Inkscape v7、Scribus v1、Blender v1、GIMP v1；同 M437 manifest/固定留出 task%5==0/expanded 评估配对）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0，lr3e-4 余弦 400 epochs batch32 grad clip5 GPU；训练配方：**expanded**（每步 orig + old + near 配对，同 M437）vs **orig-only**（每步只用任务原目标 1 个配对；留出评估仍用 expanded 配对）；每类别各 1 次 = 8 次训练（0 采集；只用既有真实 PNG）；报告每类别两配方的留出 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_{expanded,origonly}_m439.pt` + `results/computer_use/m439_target_expansion_ablation.json` + `M439_RESULTS.md`；**判定 439-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时一次批量训练 ≤20 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **439-ok**：4 类别 × 2 配方 = 8 次训练全部完成，指标完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线目标扩展消融；0 live；0 采集；不重训 Florence。
