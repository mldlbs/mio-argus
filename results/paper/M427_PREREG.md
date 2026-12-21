# M427 预注册（M5-V 跨类别结论与边界收口；blocking-instrument 文档/状态；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**；不启动 GUI/不联网）
> 背景：M426 跨类别零样本探针显示四类别 127k 像素策略为类别专用（within 归一化 x MAE 0.0001 / dose exact 1.0 vs cross 1.6155 / exact 0.1458）。该边界必须与 120/120 live 声明一起写入报告与状态，保持声明可追溯/可证伪。
> `moves:` M5-V 可证伪性收口：把跨类别专用性边界写入报告 §4 与状态，使 120/120 live 声明边界完整。
> `expected_delta:` 在 `M5_REAL_GUI_REPORT.md` §4 新增第 11 条（四类别 127k 策略分别训练、类别专用；M426 4×4 矩阵：within 归一化 x MAE 0.0001 / dose exact 1.0 vs cross 1.6155（0.141–7.019）/ dose exact 0.1458；Blender 目标跨类别全部 0.0；within 基线使用训练截图 8 张（非留出）说明；无零样本跨类别迁移）；追加变更记录 v1.76；`GOAL_MILESTONES.md` 追加 v1.48；`AUTONOMY_STATE.json` M5_V_main detail/attention 记录 M426 结论与边界；`check_status_numbers.py` 验证；保存 `M427_RESULTS.md`；0 训练/0 采集。
> `stop_rule:` 一次文档/状态收口 ≤5 分钟，0 训练/0 采集；仅 state/docs/results 文件；不启动 GUI/不联网/不改数据；运行 check_status_numbers 验证；不重训 Florence。

## 1. 判定（锁定）
- **consolidation-ok**：报告 §4 第 11 条 + v1.76 + GOAL v1.48 + 状态 detail/attention 更新 + `check_status_numbers.py` 通过 + 0 训练/0 采集。

## 2. 边界
- 仅文档/状态收口；无新实验/采集/训练；不重训 Florence。
