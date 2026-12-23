# M501 预注册（M500 显式标定基线收口——报告 §6.2.9 追加 + §1 摘要 + M486 P0 更新；只读文档；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，只读文档更新；墙钟 ≤10 分钟）
> 背景：M500 给出显式像素→原生单位标定 prompt 的 Qwen3-VL-8B 同任务基线（16 对 exact 0.0625、hit±1 0.1875、MAE 12.375 键 vs 零样本 13.0/few-shot 14.56；exact 未改善）；需收口进报告 §6.2.9、§1 摘要与 M486 P0 状态。
> `moves:` 主命题 P0 收口：报告 §6.2.9 追加 M500 对照（标定表+结果）+ §1 VLM 行 + M486 P0 更新（标定基线已完成、残余 10¹⁰/更大样本）；只读文档。
> `expected_delta:` `M5_REAL_GUI_REPORT.md` §6.2.9 追加 M500 显式标定块（类别 a,b,R²,MAE 表 + 16 对 exact 0.0625/hit±1 0.1875/MAE 12.375 表 + 对照零/few-shot + 边界）；§1 VLM 行更新；`M486_CLAIM_GAP_ANALYSIS.md` §5 追加 M500；changelog v2.46；`GOAL_MILESTONES.md` v2.18；`results/computer_use/M501_RESULTS.md`；**判定 501-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **501-ok**：报告 §6.2.9 追加 + §1 更新 + M486 更新 + changelog v2.46 + GOAL v2.18 + M501_RESULTS 写出 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档收口；0 训练/0 采集/0 推理。
