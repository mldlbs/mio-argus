# M557 预注册（H' Phase-1 同协议 Qwen3-VL-8B 4-bit 留出 GIMP 20 任务基线——current+target 双图输入→统一整数 dose；0 训练/0 采集；blocking-instrument 离线）

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**，blocking-instrument 离线推理；墙钟 ≤25 分钟，预计 ~1–2 分钟）
> 背景：M555 13.7M 小策略在留出 GIMP 20 任务（离线单步 dose）exact 0.10/hit±1 0.25/MAE 6.95（零 dose 11.4）；需同输入协议本地大模型对照：`Qwen/Qwen3-VL-8B-Instruct` 4-bit（系统 Python transformers 5.15.1，离线缓存；**8B 非 10¹⁰**）。输入 = M551 GIMP 留出 20 任务的 current pre 图 + target_template 图（392×248）；prompt 仅说明“图1 当前、图2 目标模板；左右方向键水平移动；输出 −15..15 有符号整数按键数”，**不提供应用 ID、数字坐标、单位或步长**（与 M555 小策略图像输入协议对齐）；解析整数并 ±15 截断；dose exact/hit±1/MAE 对照 true dose（M551 审计标签仅评分）、零 dose 基线 11.4 与 M555（0.10/0.25/6.95）；输出 `results/computer_use/m557_qwen3vl_gimp_holdout_baseline.json` + `M557_RESULTS.md`；changelog v3.02；GOAL v2.74；**判定 557-measurement-ok = 20 对全部推理并保存 JSON**；0 训练/0 采集。
> `moves:` H' Phase-1 同协议对照：本地 Qwen3-VL-8B 4-bit 在留出 GIMP 20 任务上的离线基线（0 采集/0 训练，blocking-instrument）。
> `expected_delta:` 20 对预测 + 总/逐任务 exact/hit±1/MAE + 与 M555/零 dose 对照 + 耗时；m557 JSON + M557_RESULTS；changelog v3.02；GOAL v2.74；**判定 557-measurement-ok**；0 训练/0 采集。
> `stop_rule:` ≤25 分钟离线推理；0 训练/0 采集；仅本地 Qwen3-VL-8B 缓存（TRANSFORMERS_OFFLINE=1/HF_HUB_OFFLINE=1，系统 python transformers 5.15.1）；不联网；不重训 Florence；GIMP 仅作冻结评估；每组增量写 JSON；中断保存部分。

## 1. 判定（锁定）
- **557-measurement-ok**：20/20 对推理完成并保存 JSON（失败/无效如实记录）；
- **partial**：部分；**fail**：无法加载模型/推理失败。

## 2. 边界
- 本地 8B（4-bit）非 10¹⁰；20 对小样本；单 prompt 零样本；同双图输入但 VLM 文本提示仍与 CNN 像素输入不完全等价（无应用/单位信息）；GIMP 留出仅评估未调参；不宣称 10¹⁰ 能力上限或 H' 全貌。
