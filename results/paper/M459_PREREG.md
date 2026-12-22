# M459 预注册（最佳配方独立折验证——留出折 task%5==2 重训 4 类别；4 次训练，0 采集）

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0、cap null；本步 **0 采集、4 次训练**（实际 GPU 时长记录，预计 ~9 分钟 GPU）；墙钟 ≤25 分钟）
> 背景（纠偏）：M437–M452 的配方选择都基于同一固定留出折 task%5==0，存在选择偏差风险。本步用**推荐配方**（dense 配对 + AdamW wd=0.1 + 每类别最佳 lr：Inkscape/Scribus/Blender 3e-4、GIMP 1e-3；400 epochs batch32 clip5 GPU；seed0），但**留出折改为 task%5==2**（折0 任务全部回到训练集），在**未见过的折2** 上评估（expanded 评估配对），并与折0 结果（M451 同配方 batch32）对照，估计配方真实泛化，避免单一留出过拟合。
> `moves:` M5-V 纠偏：推荐配方独立折验证（task%5==2 留出，4 次训练，0 采集）。
> `expected_delta:` 四类别（Inkscape v7 lr3e-4、Scribus v1 lr3e-4、Blender v1 lr3e-4、GIMP v1 lr1e-3；dense 训练配对，折2 评估 expanded 配对）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，AdamW wd0.1，seed0 余弦 400 epochs batch32 grad clip5 GPU；折2 评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_fold2_bestlr_m459.pt` + `results/computer_use/m459_independent_fold_validation.json` + `M459_RESULTS.md`；**判定 459-ok = 4 次训练全部完成且折2 指标完整保存**；训练计 4 次（实际 GPU 总秒数记录）。
> `stop_rule:` 一次批量训练 ≤25 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；留出 task%5==2；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **459-ok**：4 类别 × 1 次（折2）训练全部完成，折2 指标与折0 对照完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线独立折验证；0 live；0 采集；不重训 Florence。
