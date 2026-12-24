# M569 预注册（M568 像素位移策略结果收口——报告 §6.3.6 + M486 §8 Option B 结论/下一步；只读文档；0 训练/0 采集）

> 日期：2026-12-24（今日训练 3 次/10.15 分钟，上限 600 分钟；采集 4、cap null；本步 **0 训练、0 采集**，只读文档更新；墙钟 ≤10 分钟）
> 背景：M568 在同一 129 样本协议/同一 13.7M 双帧架构下仅改输出为尺度不变归一化目标中心位移 `d_c_norm`（冻结 M550 通用检测器标签，无 oracle），400ep/3.79 分钟；GIMP 留出视觉 MAE 2.64 px（≈12.55 键）、≤1 键 1/20、clamp exact 0.20/hit±1 0.25/MAE 7.50（M555 key-dose 0.10/0.25/6.95）——未优于 M555，像素空间跨应用误差同量级但精度不足，瓶颈指向数据规模（选项 A）。需诚实收口并更新 M486 §8 Option B 结论/下一步。
> `moves:` H' Phase-2 Option B 收口：报告 §6.3.6 + M486 §8 更新（M568 结果/边界与转向选项 A 数据规模的下一步）；只读文档。
> `expected_delta:` `M5_REAL_GUI_REPORT.md` §6.3.6（M555 vs M568 表 + 训练应用明细 + 像素空间结论 + 瓶颈指向 A）；`M486_CLAIM_GAP_ANALYSIS.md` §8 更新 Option B 状态与下一步（选项 A 跨应用数据扩规模 / 或学习+通用反馈混合）；changelog v3.14；GOAL v2.87；`results/computer_use/M569_RESULTS.md`；**判定 569-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **569-ok**：报告 §6.3.6 + M486 §8 更新 + changelog v3.14 + GOAL v2.87 + M569_RESULTS + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档收口；0 训练/0 采集/0 推理。
