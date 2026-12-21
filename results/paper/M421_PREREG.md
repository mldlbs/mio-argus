# M421 预注册（GIMP 像素策略 v1 离线训练——single-head 127,009 参数；固定留出 task%5==0；扩展 near-target 配对；0 采集/1 次训练）

> 日期：2026-12-21（今日训练 1.9/600 分钟；采集 4、cap null；本步 **0 采集、1 次训练**（实际 GPU 时长记录，预计 ~1.5 分钟））；GPU RTX 3060；墙钟 ≤10 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行
> 背景：M420 建成 GIMP 3 像素任务 v1 数据集（collected-ok 30/30；46 步/46 张 392×248 唯一 PNG；1.0 px/键；容差 ±1.0；headless XCF offsets 外部校验）。本步在 v1 数据上训练 GIMP single-head 像素策略 v1（复用 M385 优选结构 `PixelPolicyInkscapeXOnly` 127,009 参数），固定留出 task%5==0（6 tasks），扩展 old+near 配对，报告 x MAE（px）、dose exact/hit±1、near_target_exact、no_op_precision/recall 及逐截图/task/距离分桶。
> `moves:` M5-V 主场景多样性：在第四非地图类别 GIMP 3 光栅编辑的 v1 数据上训练 single-head 像素策略，验证可复用数据引擎/策略结构跨 4 类应用。
> `expected_delta:` 数据 `artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json`（30 valid tasks/46 steps/46 PNG 392×248）；固定留出 task%5==0（6 tasks），其余 24 tasks 训练；每步样本生成目标配对：orig target_x + x_before±{6,12,18,24,30} + near Δx∈{−6,−4,−2,0,2,4,6}（∈[12,216]；去重；dose=clamp(round(target−x),−15,15)；is_near=|Δ|≤6）；模型 `PixelPolicyInkscapeXOnly` **127,009 参数**（392×248 RGB + target_x/400 → pred_x/400）；loss 1000·MSE(x/400)；seed 0、Adam lr 3e-4 余弦 400 epochs、batch 32、grad clip 5、GPU；保存 `artifacts/computer_use/m5v/sprint3_gimp_v1/policy_gimp_v1_m421.pt` + `results/computer_use/m421_gimp_policy_v1.json` + `M421_RESULTS.md`；评测固定留出集：x MAE（px）、dose exact/hit±1、**near_target_exact**、**no_op_precision/recall**、zero_true/pred、逐截图/逐 task/距离分桶（0,1-4,5-8,9-16,17-30）；**learnable = x MAE ≤1.0 px 且 dose exact ≥0.80；partial = x MAE ≤2.0 px 或 dose hit±1 ≥0.70；fail 其他**；0 采集；训练计 1 次（实际 GPU 秒数记录）。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时一次离线训练 ≤10 分钟（计实际 GPU 分钟），0 采集；固定留出 task%5==0 与扩展配对；只用 M420 真实截图（无合成图像）；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与模型
- M420 manifest 30 valid tasks/46 steps；holdout task%5==0（6 tasks）；train 24 tasks；扩展目标配对 orig + old ±{6,12,18,24,30} + near {−6,−4,−2,0,2,4,6} ∈[12,216]；标签 x_before/400 + signed dose（1.0 px/键，clamp ±15）。
- single-head `PixelPolicyInkscapeXOnly` 127,009 参数；1000·MSE(x/400)；seed0 lr3e-4 cosine 400 epochs batch32 grad clip5 GPU。

## 2. 判定（锁定）
- **learnable**：固定留出 x MAE ≤1.0 px 且 dose exact ≥0.80；
- **partial**：x MAE ≤2.0 px 或 dose hit±1 ≥0.70；
- **fail**：其他。

## 3. 边界
- 离线固定留出集；0 live；0 采集；不宣称 live/跨应用/成本；不重训 Florence。
