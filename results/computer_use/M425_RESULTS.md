# M425 结果：M5-V 四类别 120/120 live + 成本整合更新收口 **consolidation-ok**

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M425_PREREG.md`（consolidation-ok = 状态 `M5_V_main.status` 与 `categories.gimp_v1_m421`/`total` 更新 + 报告 M5-16 与 §4 边界更新 + GOAL_MILESTONES v1.46 + `check_status_numbers.py` 通过 + 0 训练/0 采集）
> 成本：**0 训练、0 采集**（仅文档/状态）；不启动 GUI/不联网。

---

## 1. 完成项

- `results/paper/AUTONOMY_STATE.json`（v649）：
  - `goal_metrics.m5_real_gui.M5_V_main.status` → **`achieved_four_non_map_categories_live_120_of_120_pixel_policies`**；
  - `categories` 新增 **`gimp_v1_m421`**：dataset `sprint3_gimp_v1` 30 valid tasks/46 steps/46 PNG；policy `policy_gimp_v1_m421.pt` 127,009 参数，离线 learnable x MAE 0.3002 px / dose exact 0.879 / hit1 1.0 / near_target_exact 0.8028 / no_op 1.0/0.8（8/10 留出截图 exact 1.0、2/10 弱）；live **30/30 strong**（M422 17 步 + M423 15 步 + M424 near 5 步 = 37 步）；verifier headless GIMP XCF `probe_red` offsets（1.0 px/key，容差 ±1.0）；
  - `total` 更新：**120/120 tasks live strong、150 步、4 类别、每策略 127,009 参数**；
  - `cost_m416` 保持并注明仅三类别测量（Inkscape/Scribus/Blender，同 127,009 参数结构；GIMP 未单独测）。
- `results/paper/M5_REAL_GUI_REPORT.md`（v1.74）：**M5-16** 行更新为四非地图类别 live 120/120（含 GIMP 30/30、GIMP 离线指标与 2/10 弱截图、M416 成本口径）；§4 边界第 10 条更新为四类别（容差 Inkscape ±2.0 / Scribus ±1.0 / Blender ±0.25 / GIMP ±1.0；GIMP near Δ=1 在容差内 0 步成功；成本仅三类别模型前向；四类别分别训练非跨类别迁移；GIMP 2/10 留出截图弱）；变更记录追加 v1.74。
- `results/paper/GOAL_MILESTONES.md`：追加 **v1.46**（M5-V 四类别整合）。
- `experiments/paper/check_status_numbers.py`：**OK: 19 numbers and every cited file verified**（exit 0）。
- 0 训练 / 0 采集；不重训 Florence。

## 2. 边界

- 仅文档/状态收口；无新实验/数据；四类别策略分别训练（非单策略跨类别迁移）；成本仅三类别模型前向；GIMP 2/10 留出截图弱；不重训 Florence。

## 3. 下一步（`M426`：四类别像素策略跨类别零样本泛化探针；blocking-instrument；0 训练/0 采集）

- 预注册草案：offline inference only（0 训练/0 采集；不启动 GUI/不联网）：四个 127k 策略（Inkscape M396 x_norm400、Scribus M405 x_norm400、Blender M412 x_norm20、GIMP M421 x_norm400）分别在**其它类别**的真实 392×248 PNG（每类别取 manifest 前 8 张 + 对应 target_x）上前向预测 pred_x；计算 4×4 跨类别矩阵 x MAE（单位/像素/pt 需归一化或报告各自尺度）/dose exact/hit±1 或失败模式，与各自同类别留出基线对照；结论：像素策略是否类别专用（跨类别零样本显著退化）或存在共享表示；保存 `results/computer_use/m426_cross_category_generalization.json` + `M426_RESULTS.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M425：M5-V 四类别整合收口 **consolidation-ok**（状态 M5_V_main status=achieved_four_non_map_categories_live_120_of_120_pixel_policies + categories.gimp_v1_m421 + total 120/120 150 步；M5 报告 M5-16 + §4 边界第 10 条 v1.74；GOAL_MILESTONES v1.46；check_status_numbers OK；0 训练/0 采集）；下一步 M426 跨类别零样本泛化探针 |
