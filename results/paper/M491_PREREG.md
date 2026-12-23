# M491 预注册（VLM few-shot 零结果收口——报告 §6.2.9 追加 M490 + M486 更新；只读文档；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，只读文档更新；墙钟 ≤10 分钟）
> 背景：M490 给每类 2 个 worked examples 的 Qwen3-VL-8B few-shot 在同 16 对上仍未改善（exact 0.0625、hit±1 0.125、MAE 14.56 vs 零样本 13.0）；需收口进报告并更新 M486 缺口分析。
> `moves:` 主命题 P0 收口：报告 §6.2.9 追加 M490 few-shot 对照 + M486 更新（few-shot 未改善、仍缺显式像素标定/10¹⁰ 级）；只读文档。
> `expected_delta:` `M5_REAL_GUI_REPORT.md` §6.2.9 追加 M490 对照行（同 16 对、每类 2 例：exact 0.0625、hit±1 0.125、MAE 14.56 键、分类 Inkscape 20.0/Scribus 15.5/Blender 6.25/GIMP 16.5；总 43.2s）；`M486_CLAIM_GAP_ANALYSIS.md` §5 注明 few-shot 未改善、仍缺显式标定/10¹⁰；changelog v2.36；`GOAL_MILESTONES.md` v2.08；`results/computer_use/M491_RESULTS.md`；**判定 491-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **491-ok**：报告 §6.2.9 追加、M486 更新、changelog v2.36、GOAL v2.08、M491_RESULTS 写出、check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档收口；0 训练/0 采集/0 推理。
