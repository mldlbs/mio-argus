# M447 预注册（四类别 dense 配对 + AdamW wd 0.1 vs dense + Adam wd 0；8 次训练；0 采集）

> 日期：2026-12-22（今日训练 69.3/600 分钟；采集 0、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~14–15 分钟）；墙钟 ≤25 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景：M446 显示 dense 偏移扩展（expanded + 中间偏移）在 4/4 类别优于 expanded（Inkscape x MAE 2.0927 迄今最佳、GIMP 0.1911/0.9363/0.9014）；M443/M444 显示 AdamW wd 0.1 改善 GIMP/Blender。本步检验两收益是否可叠加：**dense + AdamW wd 0.1** vs **dense + Adam wd 0**（同配方重训对照），四类别 × 两优化器 = 8 次训练，固定留出/评估配对均用 expanded。
> `moves:` M5-V 配方组合：四类别 dense 配对 + AdamW wd 0.1 vs dense + Adam（8 次训练）。
> `expected_delta:` 四类别（Inkscape v7、Scribus v1、Blender v1、GIMP v1；同 M446 dense 配对/固定留出 task%5==0/expanded 评估配对）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0，lr3e-4 余弦 400 epochs batch32 grad clip5 GPU；比较 **dense + AdamW wd=0.1** 与 **dense + Adam wd=0**（后者同配方重训，并与 M446 dense 结果对照），各 4 类别 = 8 次训练（0 采集；只用既有真实 PNG）；留出评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall 与 train_s；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_dense_{adam,wd01}_m447.pt` + `results/computer_use/m447_dense_wd01_ablation.json` + `M447_RESULTS.md`；**判定 447-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时一次批量训练 ≤25 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **447-ok**：4 类别 × 2 优化器 = 8 次训练全部完成，指标完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线配方组合消融；0 live；0 采集；不重训 Florence。
