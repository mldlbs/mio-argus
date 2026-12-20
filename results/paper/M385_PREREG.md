# M385 预注册（Sprint 3C 单头 vs 双头消融：M384 扩展 near-target 目标配对 + 固定 M375 留出集；0 采集，2 次训练计 2.0 分钟）

> 日期：2026-12-20 准备（防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，**0 训练、0 采集**；下一轮执行）
> 背景：M383 发现双头一致率仅 ~22%、分类头 exact 0.21–0.24；M384 已修复 near-target 覆盖（v4 38 张真实截图不变，配对 390→652，near 266，zero/±1/±2/±3 各 38 样本；3b-ok）。本步按用户 3C 要求在同一固定 M375 留出集上消融 **单头 x 回归** vs **双头 x+31 类 dose**，使用完整 old+near 目标配对，报告 near_target_exact、no_op_precision 及逐配对/逐截图/逐 task/距离分桶指标。
> `moves:` M5-V 训练数据引擎 Sprint 3C：验证修正监督目标定义后是否移除冗余 dose 分类头；固定留出集公平对比。
> `expected_delta:` 数据 M375 v4 真实截图 + M384 扩展目标配对（old orig±8..48 + near Δx∈{−6,−4,−2,0,2,4,6}，严格 Oracle 公式标签）；训练 21 tasks/28 steps（task%5!=0），固定留出 6 tasks/10 steps（task%5==0，均有效）；模型 A dual-head `PixelPolicyInkscapeV2`（129,024 参数，loss=1000·MSE(x_norm)+CE(31 类 dose)）；模型 B single-head 同 CNN+FC64 仅 x 头（**127,009 参数**，loss=1000·MSE(x_norm)）；两者 seed 0、Adam lr 3e-4 余弦 400 epochs、batch 32、grad clip 5、GPU；固定留出扩展配对评测：
> - 总体：x MAE（SVG 单位）、x 公式 dose exact / hit±1、**near_target_exact**（|Δx|≤6 子集 dose exact）、**no_op_precision**（预测 dose=0 中 true_dose=0 比例）与 no_op_recall（true_dose=0 中预测=0 比例）、zero_true/zero_pred 计数；
> - 逐配对样本 / 逐截图（10 留出截图）/ 逐 task（6 tasks）/ 距离分桶（|Δx|: 0, 1-2, 3-6, 7-16, 17-32, 33-48）指标；
> 判据：**3c-ok = 两模型同数据训练且完整对比表产出（含 near_target_exact/no_op_precision/逐截图/逐 task/距离分桶）**；偏好判定：single-head x MAE ≤ dual-head 且 single near_target_exact ≥ dual → `single_head_preferred`，否则 `dual_head_preferred`（并列按 single 优先）；**不宣称 live 成功**；保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_single_head_m385.pt`、`policy_dual_head_m385.pt` + `results/computer_use/m385_single_vs_dual_head_ablation.json`；0 采集、2 次训练计 2.0 训练分钟。
> `stop_rule:` 本轮仅准备/编译脚本，0 训练/0 采集；执行时一次离线消融 ≤10 分钟（2 次训练计 2.0 训练分钟），0 采集；固定留出集与扩展目标配对，不用 held-out 调参；只用 M375 真实截图（无合成图像）；保存结果/检查点；记录实际；不重训 Florence。

## 1. 模型
- dual：`PixelPolicyInkscapeV2`（conv16-32-64-64+AdaptiveAvgPool4×4+FC64+x_head+31类 dose_head；129,024 参数）；
- single：同 CNN+FC64+x_head，无 dose_head（127,009 参数）；两者输入 392×248 RGB + target_x/400；x 目标 x_before/400；评估 pred_x=pred_norm×400；dose 由公式 `clamp(round((target_x−pred_x)/2),−15,15)` 得出。

## 2. 评测定义
- near-target = |target_x−x_before|≤6；near_target_exact = 该子集 dose exact；
- no_op_precision = (# pred_dose=0 & true_dose=0)/(# pred_dose=0)；no_op_recall = (# pred=0 & true=0)/(# true_dose=0)；
- 逐截图/逐 task/距离分桶均独立列出，避免 105+ 配对样本被当作独立视觉泛化。

## 3. 判定（锁定）
- **3c-ok**：两模型训练完成且对比表完整；偏好按上述规则记录；否则 3c-fail；不宣称 live。
