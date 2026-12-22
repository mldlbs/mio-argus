# M488 预注册（同任务大 VLM 零样本基线——Qwen3-VL-8B 4-bit，M5-V 四类别 × 4 对 = 16 对；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，blocking-instrument 离线推理；墙钟 ≤25 分钟）
> 背景：M486 指出最大缺口是同任务真实大模型基线；M487 确认本地 Qwen3-VL-8B-Instruct 4-bit 可用（权重 17.55GB、RTX 3060 空闲 11.79GB、transformers/bitsandbytes 就绪）。本步对 M5-V 四类别各取 **4 个固定留出（task%5==0）配对**（PNG + target 原生单位 + step/键信息），零样本问模型所需整数 dose（每键步长、±max_keys 截断），解析整数并报告每类/合计 dose exact、hit±1、|dose 误差| MAE（键）、无效输出数；对照 127k 像素策略离线参考。
> `moves:` 主命题 P0 同任务大 VLM 零样本基线（Qwen3-VL-8B 4-bit，16 对；0 采集）。
> `expected_delta:` 写出 `results/computer_use/m488_vlm_same_task_baseline.json` + `M488_RESULTS.md`：16 行（每行 category/task/step/png/target/x_before/true_dose/pred_raw/pred_dose/invalid/ms）与每类别/总 exact/hit±1/MAE/无效数、模型/加载/耗时；**判定 488-measurement-ok = 4 类别 × 4 对全部推理并保存 JSON**；0 训练/0 采集；本地离线模型、不联网。
> `stop_rule:` ≤25 分钟；0 训练/0 采集；仅本地模型 `Qwen/Qwen3-VL-8B-Instruct` 缓存（`TRANSFORMERS_OFFLINE=1`）；不启动应用；不重训 Florence；每行完成后写增量 JSON 防中断丢失。

## 1. 判定（锁定）
- **488-measurement-ok**：16 对全部推理并保存 JSON（含失败/无效输出记录）；
- **partial**：部分完成；**fail**：无法完成/无法加载模型。

## 2. 边界
- 零样本、无像素→原生单位标定提示（与 127k 策略学习到的映射不同，属零样本基线）；16 对小样本；单个时间点单模型；不宣称 10¹⁰ 级；模型前向条件。
