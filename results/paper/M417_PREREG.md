# M417 预注册（M5-V 三类别 90/90 live + 推理成本整合收口；blocking-instrument 文档/状态；0 训练/0 采集）

> 日期：2026-12-21（今日训练 1.9/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**；不启动 GUI/不联网）
> 背景：M397–M415 已建成三个非地图类别像素策略并 live 各 30/30（Inkscape 30/30 + Scribus 30/30 + Blender 30/30 = 90/90，113 步，均 127,009 参数 + 外部校验反馈）；M416 测得本地模型前向 latency（GPU 0.39–0.49 ms / CPU 0.83–1.06 ms；仅模型前向条件）。当前 `AUTONOMY_STATE.json` 的 `goal_metrics.m5_real_gui.M5_V_main.status` 仍为旧 QGIS canvas 状态，报告缺少三类别汇总表。
> `moves:` M5-V 整合收口：把三非地图类别 90/90 live + 推理成本证据写入状态记分板与报告，修正过时状态。
> `expected_delta:` 更新 `AUTONOMY_STATE.json`：`goal_metrics.m5_real_gui.M5_V_main.status` = `achieved_three_non_map_categories_live_90_of_90_pixel_policies`，增加结构化 `categories` 摘要（Inkscape v7 M396：dataset v5 30/30 45 steps、policy offline partial x MAE 2.1576 units/dose exact 0.7054/hit1 0.8062/near 0.625、live 30/30 43 steps；Scribus v1 M405：dataset 30/30 46 steps、policy learnable x MAE 0.1479 pt/dose exact 1.0/hit1 1.0/near 1.0、live 30/30 36 steps；Blender v1 M412：dataset 30/30 32 steps、policy learnable x MAE 0.0013 units/dose exact 1.0/hit1 1.0/near 1.0、live 30/30 34 steps；合计 90/90 tasks 113 steps；cost M416 GPU 0.39–0.49 ms/CPU 0.83–1.06 ms model forward only；边界）；在 `M5_REAL_GUI_REPORT.md` 增加 M5-16 行与 §4 边界第 10 条（三类别 live 90/90 汇总表 + 成本口径边界）；`GOAL_MILESTONES.md` 追加 v1.38；保存 `M417_RESULTS.md`；运行 `check_status_numbers.py`；0 训练/0 采集。
> `stop_rule:` 一次文档/状态收口 ≤5 分钟，0 训练/0 采集；仅 state/docs/results 文件；不启动 GUI/不联网/不改数据；运行 check_status_numbers 验证；不重训 Florence。

## 1. 判定（锁定）
- **consolidation-ok**：状态 `M5_V_main.status` 与 `categories` 更新；报告 M5-16 汇总行 + §4 边界更新；GOAL_MILESTONES v1.38；`check_status_numbers.py` 通过；0 训练/0 采集。

## 2. 边界
- 仅文档/状态收口；无新实验/采集/训练；不重训 Florence。
