# M427 结果：M5-V 跨类别结论与边界收口 **consolidation-ok**

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M427_PREREG.md`（consolidation-ok = 报告 §4 第 11 条 + v1.76 + GOAL v1.48 + 状态 detail/attention 更新 + `check_status_numbers.py` 通过 + 0 训练/0 采集）
> 成本：**0 训练、0 采集**（仅文档/状态）；不启动 GUI/不联网。

---

## 1. 完成项

- `results/paper/M5_REAL_GUI_REPORT.md`（v1.76）：§4 新增第 11 条 **M5-V 跨类别边界（M426）**——四个 127k 像素策略分别训练、**类别专用**；跨类别零样本（每 policy × 每 target 类别 8 张真实 392×248 PNG）：within 归一化 x MAE 0.0001 / dose exact 1.0 vs cross 归一化 x MAE **1.6155**（0.141–7.019）/ dose exact **0.1458**（hit±1 同低；Blender 目标跨类别全部 0.0）→ **无零样本跨类别迁移**；within 基线使用训练截图（8 张，非留出）仅作对照；不主张单策略跨类别通用/跨类别共享像素表示；变更记录追加 v1.76。
- `results/paper/GOAL_MILESTONES.md`：追加 **v1.48**（M5-V 跨类别边界）。
- `results/paper/AUTONOMY_STATE.json`（v651）：`M5_V_main.detail` 与 `attention` 记录 M426 跨类别结论与边界；next_action 设为 M428（第五非地图类别候选探针 FreeCAD/KiCad）。
- `experiments/paper/check_status_numbers.py`：**OK: 19 numbers and every cited file verified**（exit 0）。
- 0 训练 / 0 采集；不重训 Florence。

## 2. 边界

- 仅文档/状态收口；无新实验/数据；跨类别结论基于 8 张/类别离线零样本；不重训 Florence。

## 3. 下一步（`M428`：第五非地图类别候选探针——FreeCAD 26.3 / KiCad；blocking-instrument；0 训练/0 采集）

- 预注册草案：检查 `%LOCALAPPDATA%\Programs\FreeCAD 26.3\bin`（`freecadcmd.exe`/`freecad.exe`）与 KiCad；选可验证文档最简单的候选（FreeCAD `.FCStd` zip `Document.xml`，headless `freecadcmd` Python Part Box 位于 x=start；或 KiCad `.kicad_pcb` 文本）；启动最小文档、安全处理首次启动模态（不登录/不联网）、确认窗口渲染、像素检测目标对象、执行简单像素/键盘动作、外部解析文档变化；**probe-ok = 窗口渲染 + 对象像素可检测 + 动作改变外部文档校验 + 无残留 + QGIS canonical 精确；partial/fail 记录并转下一候选**；0 训练/0 采集；保存 `M428_RESULTS.md`+JSON。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M427：M5-V 跨类别结论/边界收口 **consolidation-ok**（报告 §4 第 11 条 + v1.76；GOAL v1.48；状态 detail/attention 更新；check_status_numbers OK；0 训练/0 采集）；下一步 M428 第五非地图类别候选探针 |
