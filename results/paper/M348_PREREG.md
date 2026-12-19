# M348 预注册：用 54 条 Sprint1 像素样本训练小像素策略 v0 并离线评测（M5-V1 像素策略第一步）

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 2/2 已满；本步 **0 采集、训练计 1.0 分钟**）；GPU RTX 3060 / torch 2.11+cu128 可用；训练墙钟 ≤10 分钟
> 背景：`M347` 产出了 30 tasks/54 步 QGIS 画布截图（1956×1241）+ 动作/scale（`artifacts/computer_use/m5v/sprint1/manifest.json`）。本步训练一个小像素策略 v0（≤10^8 参数）从截图推断当前缩放并输出滚轮动作，先离线评测 held-out tasks 是否有学习信号。
> `moves:` M5-V1 主场景（不依赖 UIA 的应用，像素为主）：训练小像素策略 v0（截图+目标数值 → 滚轮动作/当前缩放），离线 held-out 评测，迈出像素策略闭环第一步。
> `expected_delta:` 7,745→像素模型：参数量、训练/held-out 的 log-scale MAE、dose（log-scale 推导与 dose head）命中 ±2/±1、MAE、代理闭环成功率；**learnable = held-out dose hit±2 ≥0.70 且 log-scale MAE ≤0.10；partial = hit±2 ≥0.40 或 MAE ≤0.15；fail/no-signal = 其他**；0 采集、训练 ≤1.0 分钟；保存 checkpoint+JSON。
> `stop_rule:` 一次离线训练 ≤10 分钟（训练预算计 1.0 分钟）；0 采集；仅使用 `artifacts/computer_use/m5v/sprint1/` 数据；固定数据划分（held-out 6 tasks，不用于选模/调参）；固定 epoch 数一次评测，不按 held-out 调参重跑；保存结果/检查点；若 fail 记录实际并下一步改数据/表示；不重训 Florence。

## 1. 数据与划分
- 数据：`artifacts/computer_use/m5v/sprint1/manifest.json` 30 tasks/54 步；每步：PNG（画布截图）、action_scroll_units（1–15）、scale_before/after、target_scale。
- 划分：按 task 的确定性留出：每 5 个 task 取 1 个 → held-out 6 tasks（其所有步），train 24 tasks（其余步）；不按 held-out 调参。
- 输入：截图 resize 到 196×124 RGB（归一化 0–1）+ target factor（target_scale / base_scale=318059.1985，标量）。
- 标签：log(scale_before/base_scale)（当前缩放对数）与 action_scroll_units/15（归一化 dose）。

## 2. 模型与训练
- 小型 CNN：Conv(3→16,k5,s2)→Conv(16→32,k3,s2)→Conv(32→64,k3,s2)→Conv(64→64,k3,s2)→AdaptiveAvgPool(4×4)→FC64→两个头（log-scale 回归、dose 回归）；参数量 ≤10^8（预计 ~0.15M）；seed 0。
- 损失：MSE(log_scale_pred, log_label) + MSE(dose_pred, dose_label/15)；Adam lr 1e-3；固定 epochs=200；batch 8；GPU 可用则 CUDA；记录秒数。
- 推理动作：`dose_loghead = clamp(round((pred_log_cur - log(target_factor))/log(1.00833)), 1, 15)`（来自 M337 剂量-响应）；同时记录 dose head 结果。

## 3. 离线评测（held-out 6 tasks）
- log-scale MAE（相对 log 误差）。
- Dose 指标：MAE、命中 ±2 / ±1（log-head 推导 vs 真实 oracle action；以及 dose head）。
- 代理闭环：对每个 held-out task 按其轨迹截图顺序，从 sim_scale=base_scale 开始，逐图喂模型得 pred dose，`sim_scale = sim_scale / 1.00833^dose`；全部步后判定 |sim_scale−target|/target ≤0.03 为成功（代理指标，不代表 live 成功）。
- 判定（锁定）：**learnable** = held-out dose hit±2 ≥0.70 且 log-scale MAE ≤0.10；**partial** = hit±2 ≥0.40 或 log-scale MAE ≤0.15；**fail/no-signal** 其他。

## 4. 边界
- 仅 54 样本/同一地图 extent、单任务族（缩放）、离线评测；代理闭环非 live 证据；0 采集；不宣称策略/主场景达成。
