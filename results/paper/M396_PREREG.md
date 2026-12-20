# M396 预注册（显式全屏 v5 数据训练 single-head v7；固定 v5 留出集 + 扩展 near-target 配对；0 采集）

> 日期：2026-12-20（今日训练预算 14.8/600 分钟；采集 8、cap null；本步 **0 采集、训练计 1.0 分钟**（实际 GPU 时长记录））；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：M395 建立显式全屏 + `5` + red_area 视口校准 v5 数据集（30/30 有效、45 步、45 张 392×248 PNG、校准 30/30、选中 30/30 一次成功、dx exact 100%、labels 0 不匹配）。本步在 v5 数据上训练 single-head v7（同 M385 优选 127,009 参数结构），目标配对扩展 old+near（orig ±8..48 + near −6..6），固定留出 task%5==0，报告 x MAE、dose exact/hit±1、near_target_exact、no_op_precision/recall 及逐截图/逐 task/距离分桶。
> `moves:` M5-V 训练数据引擎：在显式可校验全屏视口 v5 数据上训练 single-head v7，替代隐式小窗几何依赖并为显式视口 live 评测（M397）做准备。
> `expected_delta:` 数据 `artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json`（30 valid tasks/45 steps）；task%5==0（6 tasks）固定留出，其余 24 tasks 训练；目标配对 orig + x_before±{8,16,24,32,48} + near Δx∈{−6,−4,−2,0,2,4,6}（∈[6,214]；标签严格 Oracle 公式）；模型 `PixelPolicyInkscapeXOnly` **127,009 参数**；loss 1000·MSE(x/400)；seed 0、Adam lr 3e-4 余弦 400 epochs、batch 32、grad clip 5、GPU；保存 `artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/policy_single_head_v7_m396.pt` + `results/computer_use/m396_single_head_v7_fullscreen_v5.json`；评测固定 v5 留出集扩展配对：x MAE（SVG 单位）、dose exact/hit±1、**near_target_exact**、**no_op_precision/recall**、zero_true/zero_pred、逐截图/逐 task/距离分桶（0,1-2,3-6,7-16,17-32,33-48）；**learnable = x MAE ≤1.0 单位 且 dose exact ≥0.80；partial = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；fail 其他**；0 采集；训练计 1.0 分钟。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟），0 采集；固定 v5 留出集 task%5==0 与扩展配对；只用 M395 真实截图（无合成图像）；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与模型
- M395 v5 manifest 30 valid tasks/45 steps；holdout task%5==0；扩展目标配对 old+near；标签 x_before/400 + signed dose。
- single-head `PixelPolicyInkscapeXOnly` 127,009 参数；1000·MSE(x/400)；seed0 lr3e-4 cosine 400 epochs batch32 grad clip5 GPU。

## 2. 判定（锁定）
- **learnable**：固定 v5 留出 x MAE ≤1.0 且 dose exact ≥0.80；**partial**：x MAE ≤2.0 或 hit±1 ≥0.70；**fail** 其他。
