# M416 结果：三类别 127k 像素策略本地推理成本/latency **measurement-ok**——GPU 单步前向 median **0.39–0.49 ms**、CPU **0.83–1.06 ms**；对 8B slow-arm 19,089 ms 快 **18,000–49,000×**（仅模型前向）

> 日期：2026-12-21（今日训练 1.9/600、采集 3 cap null）　预注册：`M416_PREREG.md`（blocking-instrument；measurement-ok = 三策略 GPU/CPU batch1 median/p95/mean 与 batch8 吞吐全部产出 + 比值与参数量比记录；fail = 检查点/数据缺失或测量异常）
> 成本：**0 训练、0 采集**；离线测量 **3.2s**；今日训练预算 **1.9/600 分钟**、采集 **3（无上限）**。

---

## 1. 结果（torch 2.11.0+cu128；NVIDIA GeForce RTX 3060；固定真实 392×248 PNG：每策略取各自 manifest 前 8 张（Inkscape M395 v5、Scribus M404 v1、Blender M411 v1）；batch1 warmup 20 + 计时 200 次（GPU 每步 cuda.synchronize）；batch8 warmup 10 + 计时 50 次）

| 策略（均 **127,009 参数**） | 设备 | batch1 median ms | p95 ms | mean ms | batch8 每样本 ms | vs 8B slow-arm 19,089 ms | vs 8B 12.5 s/task |
|---|---|---:|---:|---:|---:|---:|---:|
| Inkscape v7 (M396) | **GPU** | **0.3906** | 0.8081 | 0.4499 | 0.1042 | **48,871×** | 32,002× |
| Inkscape v7 (M396) | CPU | 1.0563 | 1.2918 | 1.0524 | 1.0322 | 18,072× | 11,834× |
| Scribus v1 (M405) | **GPU** | **0.4887** | 0.9682 | 0.5481 | 0.1046 | **39,061×** | 25,578× |
| Scribus v1 (M405) | CPU | 0.8396 | 1.2349 | 0.9374 | 1.2004 | 22,736× | 14,888× |
| Blender v1 (M412) | **GPU** | **0.4566** | 0.9786 | 0.5081 | 0.1011 | **41,807×** | 27,376× |
| Blender v1 (M412) | CPU | 0.8273 | 1.2452 | 0.9440 | 1.1605 | 23,074× | 15,109× |

- **参数量比**：127,009 vs ~8×10⁹ = **1 / 62,988**（≈1.59×10⁻⁵）。
- **预注册判定 measurement-ok**：三策略 GPU/CPU batch1 median/p95/mean 与 batch8 吞吐全部产出；比值与参数量比已记录；结果 `results/computer_use/m416_inference_cost.json`。
- **条件边界（必须与数字同时引用）**：仅**模型前向推理**（batch1 单张 392×248 前向）；**不含**截图采集/缩放预处理、键鼠动作、外部校验（SLA/.blend/SVG 解析）、应用启动/保存等待。因此该比值只适用于"策略前向"成本，不等同端到端任务耗时（实际 live 任务含应用启动/保存/校验：Inkscape ~10–17s/task、Scribus ~10–12s/task、Blender ~33–36s/task，主要由应用与验证器开销主导）。8B 基线为既有同会话 Qwen3-VL-8B 4-bit slow-arm median 19,089 ms（M135）与 M5_LATENCY 12.5 s/task（不同任务/观测配置，仅作量级对照）。

## 2. 边界

- 仅模型前向离线测量；0 训练/0 采集；不宣称端到端总成本；不重训 Florence。

## 3. 下一步（`M417`：M5-V 三类别 90/90 live + 推理成本整合——状态与报告收口；0 训练/0 采集）

- 预注册草案：blocking-instrument 文档/状态收口（0 训练/0 采集）：更新 `AUTONOMY_STATE.json` `goal_metrics.m5_real_gui.M5_V_main.status` 为三非地图类别 90/90 live（Inkscape 30/30 + Scribus 30/30 + Blender 30/30，113 步，均 127,009 参数像素策略 + 外部校验），结构化记录三类别 dataset/policy/live/cost 摘要；在 `M5_REAL_GUI_REPORT.md` 增加 M5-V 三类别汇总表（数据/策略离线/live/成本）与边界；`GOAL_MILESTONES.md` 追加 v1.37；运行 `check_status_numbers.py` 验证；0 训练/0 采集；不启动 GUI/不联网。
- 之后可选：第四类别探针（GIMP/FreeCAD/KiCad）或联合多类别策略实验。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M416：三类别 127k 像素策略推理成本/latency **measurement-ok**（GPU batch1 median 0.39–0.49 ms、CPU 0.83–1.06 ms；batch8 每样本 ~0.10 ms GPU；vs 8B slow-arm 19,089 ms 快 18,000–49,000×；参数量比 1/62,988；仅模型前向条件说明；0 训练/0 采集；3.2s）；下一步 M417 M5-V 三类别整合收口 |
