# M446 预注册（四类别密集偏移扩展——expanded vs dense 配对；8 次训练；0 采集）

> 日期：2026-12-22（今日训练 56.0/600 分钟；采集 0、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~10–12 分钟）；墙钟 ≤20 分钟）
> 背景：M439 证明 expanded（orig+old+near）4/4 优于 orig-only；M445 显示 old 偏移是 dose 精度主要驱动、near 配对为补充。本步检验是否可通过**增加中间偏移**进一步扩展监督：**dense** = expanded + 额外中间偏移（Inkscape ±{10,12,14,18,20,22,26,28,30,36,40,44}；Scribus/GIMP ±{8,10,14,16,20,22,26,28}；Blender ±{5,7}；按 bounds 过滤去重）vs **expanded**（同 M437 配方重训对照），四类别 × 两配方 = 8 次训练，评估始终用 expanded 配对。
> `moves:` M5-V 数据引擎验证：四类别密集偏移扩展（expanded vs dense，8 次训练）。
> `expected_delta:` 四类别（Inkscape v7、Scribus v1、Blender v1、GIMP v1；同 M437 manifest/固定留出 task%5==0/expanded 评估配对）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0，Adam lr3e-4 余弦 400 epochs batch32 grad clip5 GPU；训练配对：**expanded**（orig+old+near）vs **dense**（expanded + 额外中间偏移，bounds 过滤去重），各 4 类别 = 8 次训练（0 采集；只用既有真实 PNG）；留出评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall 与 train_s；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_{expanded,dense}_m446.pt` + `results/computer_use/m446_dense_offset_ablation.json` + `M446_RESULTS.md`；**判定 446-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 一次批量训练 ≤20 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **446-ok**：4 类别 × 2 配方 = 8 次训练全部完成，指标完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线密集偏移消融；0 live；0 采集；不重训 Florence。
