# M451 预注册（四类别最佳配方下 batch size 消融——batch 64 vs 32；8 次训练；0 采集）

> 日期：2026-12-22（今日训练 140.1/600 分钟；采集 0、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~15–17 分钟 GPU）；墙钟 ≤30 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景：M450 确认最终配方：dense 训练配对 + AdamW wd 0.1 + 每类别最佳 lr（Inkscape/Scribus/Blender 3e-4、GIMP 1e-3；GIMP 0.1163±0.0363 最佳，Scribus/Blender exact/near 1.0）。M442 显示 batch 64 更快且 Inkscape/GIMP near 更高；本步在 **最佳配方** 下比较 **batch 64 vs batch 32**（两者同配方重训对照），四类别 × 两 batch = 8 次训练，配对/留出/评估与 M446–M450 相同。
> `moves:` M5-V 吞吐调优：四类别最佳配方下 batch size 消融（batch 64 vs 32，8 次训练）。
> `expected_delta:` 四类别（Inkscape v7 lr3e-4、Scribus v1 lr3e-4、Blender v1 lr3e-4、GIMP v1 lr1e-3；同 M446 dense 训练配对/固定留出 task%5==0/expanded 评估配对）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，dense + AdamW wd=0.1 + 每类别最佳 lr，seed0 余弦 400 epochs grad clip5 GPU；比较 **batch 64** 与 **batch 32**（同配方重训对照），各 4 类别 = 8 次训练（0 采集；只用既有真实 PNG）；留出评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall 与 train_s；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_dense_wd01_bestlr_bs{64,32}_m451.pt` + `results/computer_use/m451_best_recipe_batch_ablation.json` + `M451_RESULTS.md`；**判定 451-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时一次批量训练 ≤30 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **451-ok**：4 类别 × 2 batch = 8 次训练全部完成，指标完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线 batch size 消融；0 live；0 采集；不重训 Florence。
