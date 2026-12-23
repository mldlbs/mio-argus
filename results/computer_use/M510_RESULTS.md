# M510 结果：最终 claim–evidence 缺口对账 **510-ok**——M486 追加 §6 最终对账表（P0–P3 状态与剩余边界）；只读文档，0 训练/0 采集

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3 cap null）　预注册：`M510_PREREG.md`（510-ok = 对账表写入且 check_status_numbers 通过）

## 1. 完成内容
- `results/paper/M486_CLAIM_GAP_ANALYSIS.md` 追加 **§6 最终对账（M509 后）** 表：
  - **P0**：本地 8B 级子线完成（零样本/few-shot/显式标定 exact 均 0.0625；MAE 13.0/14.56/12.375；差距非缺示例/标定）；残余 10¹⁰/更大样本；边界（4-bit、16 对、单 prompt）。
  - **P1**：前向 GPU 0.379–0.485ms（39,334–50,314×）；端到端 live 12.92–41.85s/task（前向占 0.0017–0.0051%）相对 8B 12.5s/task 1.03–3.35× → **端到端非 1/100**。
  - **P2**：best-checkpoint live **120/120**（四类各 30/30，167 步）+ v1 120/120；Scribus 域外失败经 M502→M505→M506→M507 闭环（旧右 x>203 exact 0.267→新 exact 1.0；同 20 任务 live 20/20）；剩余边界：单模板/无跨类零样本/旋转残余/5° null/KiCad probe/FreeCAD blocker/QGIS frozen/seed 小样本。
  - **P3**：报告 §1 诚实口径摘要（基于 M454–M507）完成；本表为最终对账快照。
- `GOAL_MILESTONES.md` v2.27；报告 changelog v2.55；判定 **510-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步候选
- 只读仓库/论文指针一致性核对（README/报告索引指向最新 §1 摘要与 GOAL 版本）；或维护健康检查。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M510：最终 claim–evidence 缺口对账 **510-ok**（M486 §6 表 P0–P3 + 剩余边界；GOAL v2.27 + changelog v2.55；只读；0 训练/0 采集） |
