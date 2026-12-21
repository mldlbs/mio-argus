# M412 预注册（Blender 像素策略 v1 离线训练——single-head 127,009 参数；固定留出 task%5==0；扩展 near-target 配对；0 采集/1 次训练）

> 日期：2026-12-21（今日训练 1.2/600 分钟；采集 3、cap null；本步 **0 采集、1 次训练**（实际 GPU 时长记录，预计 ~1.5 分钟））；GPU RTX 3060；墙钟 ≤10 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行
> 背景：M411 建成 Blender 3D 像素任务 v1 数据集（collected-ok 30/30；32 步/32 张 392×248 唯一 PNG；1.0 单位/数字；容差 ±0.25；headless `.blend location.x` 外部校验）。本步在 v1 数据上训练 Blender single-head 像素策略 v1（复用 M385 优选结构 `PixelPolicyInkscapeXOnly` 127,009 参数），固定留出 task%5==0（6 tasks），扩展 old+near 配对，报告 x MAE（单位）、dose exact/hit±1、near_target_exact、no_op_precision/recall 及逐截图/task/距离分桶。
> `moves:` M5-V 主场景多样性：在第三非地图类别 Blender 3D 的 v1 数据上训练 single-head 像素策略，验证可复用数据引擎/策略结构跨 3 类应用。
> `expected_delta:` 数据 `artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json`（30 valid tasks/32 steps/32 PNG 392×248）；固定留出 task%5==0（6 tasks），其余 24 tasks 训练；每步样本生成目标配对：orig target_x + x_before±{3,4,5,6,8} + near Δx∈{−2,−1,0,1,2}（∈[−8,8]；去重；dose=clamp(round(target−x),−8,8)；is_near=|Δ|≤2）；模型 `PixelPolicyInkscapeXOnly` **127,009 参数**（392×248 RGB + target_x/20 → pred_x/20）；loss 1000·MSE(x/20)；seed 0、Adam lr 3e-4 余弦 400 epochs、batch 32、grad clip 5、GPU；保存 `artifacts/computer_use/m5v/sprint3_blender_v1/policy_blender_v1_m412.pt` + `results/computer_use/m412_blender_policy_v1.json` + `M412_RESULTS.md`；评测固定留出集：x MAE（单位）、dose exact/hit±1、**near_target_exact**、**no_op_precision/recall**、zero_true/pred、逐截图/逐 task/距离分桶（0,1-2,3-4,5-8,9-12）；**learnable = x MAE ≤0.5 单位 且 dose exact ≥0.80；partial = x MAE ≤1.0 单位 或 dose hit±1 ≥0.70；fail 其他**；0 采集；训练计 1 次（实际 GPU 秒数记录）。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时一次离线训练 ≤10 分钟（计实际 GPU 分钟），0 采集；固定留出 task%5==0 与扩展配对；只用 M411 真实截图（无合成图像）；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与模型
- M411 manifest 30 valid tasks/32 steps；holdout task%5==0（6 tasks）；train 24 tasks；扩展目标配对 orig + old ±{3,4,5,6,8} + near {−2,−1,0,1,2} ∈[−8,8]；标签 x_before/20 + signed dose（1.0 单位/数字，clamp ±8）。
- single-head `PixelPolicyInkscapeXOnly` 127,009 参数；1000·MSE(x/20)；seed0 lr3e-4 cosine 400 epochs batch32 grad clip5 GPU。

## 2. 判定（锁定）
- **learnable**：固定留出 x MAE ≤0.5 单位 且 dose exact ≥0.80；
- **partial**：x MAE ≤1.0 单位 或 dose hit±1 ≥0.70；
- **fail**：其他。

## 3. 边界
- 离线固定留出集；0 live；0 采集；不宣称 live/跨应用/成本；不重训 Florence。
