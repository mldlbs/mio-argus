# M425 预注册（M5-V 四类别 120/120 live + 成本整合更新收口；blocking-instrument 文档/状态；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**；不启动 GUI/不联网）
> 背景：M397–M424 已建成四个非地图类别像素策略并 live 各 30/30（Inkscape 30/30 + Scribus 30/30 + Blender 30/30 + GIMP 30/30 = 120/120，150 步，均 127,009 参数 + 外部校验反馈）；M416 测得三类别本地模型前向 latency（GPU 0.39–0.49 ms / CPU 0.83–1.06 ms；仅模型前向）。当前 `AUTONOMY_STATE.json` 的 `M5_V_main.status` 仍为三类别 90/90，报告 M5-16 行仍为三类别。
> `moves:` M5-V 整合收口：把四非地图类别 120/120 live + 成本证据写入状态记分板与报告，修正过时状态。
> `expected_delta:` 更新 `AUTONOMY_STATE.json`：`goal_metrics.m5_real_gui.M5_V_main.status` = `achieved_four_non_map_categories_live_120_of_120_pixel_policies`；`categories` 增加 `gimp_v1_m421` 条目（dataset `sprint3_gimp_v1` 30 valid tasks/46 steps/46 PNG；policy `policy_gimp_v1_m421.pt` 127,009 参数，离线 learnable x MAE 0.3002 px、dose exact 0.879、hit1 1.0、near_target_exact 0.8028、no_op 1.0/0.8；live 30/30 37 步：M422 10/10 17 步 + M423 10/10 15 步 + M424 near 10/10 5 步；verifier headless XCF `probe_red` offsets 1.0 px/键，容差 ±1.0）；`total` 更新为 120/120 tasks、150 steps、4 categories、params 127,009；`cost_m416` 保持并注明仅三类别测量（GIMP 同为 127,009 参数结构，未单独测）；在 `M5_REAL_GUI_REPORT.md` 更新 M5-16 行为四类别 120/120（含 GIMP 数据/策略/live）+ §4 边界第 10 条更新（四类别/容差/GIMP near Δ=1 在容差内 0 步说明）；`GOAL_MILESTONES.md` 追加 v1.46；保存 `M425_RESULTS.md`；运行 `check_status_numbers.py`；0 训练/0 采集。
> `stop_rule:` 一次文档/状态收口 ≤5 分钟，0 训练/0 采集；仅 state/docs/results 文件；不启动 GUI/不联网/不改数据；运行 check_status_numbers 验证；不重训 Florence。

## 1. 判定（锁定）
- **consolidation-ok**：状态 `M5_V_main.status` 与 `categories.gimp_v1_m421`/`total` 更新；报告 M5-16 与 §4 边界更新；GOAL_MILESTONES v1.46；`check_status_numbers.py` 通过；0 训练/0 采集。

## 2. 边界
- 仅文档/状态收口；无新实验/采集/训练；不重训 Florence。
