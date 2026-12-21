# M442 预注册（四类别 batch size 消融——batch 16 vs 64，基线 32；8 次训练；0 采集）

> 日期：2026-12-22（今日训练 24.9/600 分钟；采集 0、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~10–12 分钟）；墙钟 ≤20 分钟）
> 背景：M437–M441 已确认 single-head 127,009 参数、expanded 目标配对（orig+old+near）、400 epochs、lr 3e-4 为默认合理配方（GIMP 可考虑 lr 1e-3；Inkscape/Blender 200 epochs 足够）。本步检验 batch size 敏感性：**batch 16 vs batch 64**（32 基线来自 M437/M439），四类别 × 两 batch = 8 次训练，固定留出集相同。
> `moves:` M5-V 训练吞吐+配方验证：四类别 batch size 消融（16 vs 64，8 次训练）。
> `expected_delta:` 四类别（Inkscape v7、Scribus v1、Blender v1、GIMP v1；同 M437 manifest/expanded 配对/固定留出 task%5==0）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0，lr3e-4 余弦 400 epochs grad clip5 GPU；对每类别分别训练 **batch 16** 与 **batch 64**（各 1 次 = 8 次训练；0 采集；只用既有真实 PNG）；留出评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall 与 train_s；与 batch 32 基线（M437/M439 expanded seed0）对照；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_bs{16,64}_m442.pt` + `results/computer_use/m442_batch_ablation.json` + `M442_RESULTS.md`；**判定 442-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 一次批量训练 ≤20 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **442-ok**：4 类别 × 2 batch = 8 次训练全部完成，指标完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线 batch size 消融；0 live；0 采集；不重训 Florence。
