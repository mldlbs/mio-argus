# M417 结果：M5-V 三类别 90/90 live + 推理成本整合收口 **consolidation-ok**

> 日期：2026-12-21（今日训练 1.9/600、采集 3 cap null）　预注册：`M417_PREREG.md`（consolidation-ok = 状态 `M5_V_main.status` 与 `categories` 更新 + 报告 M5-16 汇总行 + §4 边界更新 + GOAL_MILESTONES v1.38 + `check_status_numbers.py` 通过 + 0 训练/0 采集）
> 成本：**0 训练、0 采集**（仅文档/状态）；不启动 GUI/不联网。

---

## 1. 完成项

- `results/paper/AUTONOMY_STATE.json`（v640）：
  - `goal_metrics.m5_real_gui.M5_V_main.status` → **`achieved_three_non_map_categories_live_90_of_90_pixel_policies`**；
  - 新增结构化 `categories` 摘要：
    - **Inkscape v7 (M396)**：dataset v5 30 valid tasks/45 steps/45 PNG；policy `policy_single_head_v7_m396.pt` 127,009 参数；离线 partial（x MAE 2.1576 units、dose exact 0.7054、hit1 0.8062、near 0.625）；live **30/30 strong**（M397 17 步 + M398 16 步 + M399 near 10 步 = 43 步）；SVG `rect@x` 外部校验（2.0 SVG units/key，容差 ±2.0）；
    - **Scribus v1 (M405)**：dataset 30 valid tasks/46 steps/46 PNG；policy `policy_scribus_v1_m405.pt` 127,009 参数；离线 learnable（x MAE 0.1479 pt、dose exact 1.0、hit1 1.0、near 1.0、no_op 1.0/1.0）；live **30/30 strong**（M406 14 步 + M407 near 10 步 + M408 混合 12 步 = 36 步）；SLA `PAGEOBJECT XPOS−PAGEXPOS` 外部校验（1.0 pt/key，容差 ±1.0）；
    - **Blender v1 (M412)**：dataset 30 valid tasks/32 steps/32 PNG；policy `policy_blender_v1_m412.pt` 127,009 参数；离线 learnable（x MAE 0.0013 units、dose exact 1.0、hit1 1.0、near 1.0、no_op 1.0/1.0）；live **30/30 strong**（M413 12 步 + M414 11 步 + M415 near 11 步 = 34 步）；headless `.blend location.x` 外部校验（1.0 unit/digit，容差 ±0.25）；
    - **total**：90/90 live strong，113 步，3 类别，每策略 127,009 参数；
    - **cost_m416**：GPU batch1 median 0.3906/0.4887/0.4566 ms，CPU 1.0563/0.8396/0.8273 ms；vs 8B slow-arm 19,089 ms 快 48,871×/39,061×/41,807×（GPU）；参数量比 1/62,988（1.588×10⁻⁵）；条件说明（仅模型前向，不含截图/动作/校验/应用开销；8B 基线不同任务/观测配置，仅量级对照）。
- `results/paper/M5_REAL_GUI_REPORT.md`（v1.66）：新增 **M5-16** 行（三非地图类别 live 90/90 汇总 + M416 成本）；§4 新增第 10 条边界（任务族/容差/种子/成本口径/基线/分别训练非迁移）；变更记录追加 v1.66。
- `results/paper/GOAL_MILESTONES.md`：追加 **v1.38**（M5-V 三类别整合）。
- `experiments/paper/check_status_numbers.py`：**OK: 19 numbers and every cited file verified**（exit 0）。
- 0 训练 / 0 采集；不重训 Florence。

## 2. 边界

- 仅文档/状态收口；无新实验/数据；三类别策略分别训练（非单策略跨类别迁移）；成本仅模型前向；不重训 Florence。

## 3. 下一步（`M418`：第四非地图类别候选探针——GIMP 3 / FreeCAD / KiCad；blocking-instrument；0 训练/0 采集）

- 预注册草案：检查 `%LOCALAPPDATA%\Programs` 下 GIMP 3、FreeCAD 26.3、KiCad 可执行文件；选可验证文档最简单的候选（如 FreeCAD `.FCStd` zip `Document.xml`、GIMP PNG/XCF、KiCad `.kicad_pcb` 文本）；启动最小文档、安全处理首次启动模态（不登录/不联网）、确认窗口渲染、像素检测目标对象、执行简单像素/键盘动作、外部解析文档变化；**probe-ok = 窗口渲染 + 对象像素可检测 + 动作改变外部文档校验 + 无残留 + QGIS canonical；partial/fail 记录并转下一候选**；0 训练/0 采集；保存 `M418_RESULTS.md`+JSON。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M417：M5-V 三类别整合收口 **consolidation-ok**（状态 M5_V_main status/categories/cost_m416 更新；M5 报告 M5-16 + §4 边界第 10 条 v1.66；GOAL_MILESTONES v1.38；check_status_numbers OK；0 训练/0 采集）；下一步 M418 第四非地图类别候选探针 |
