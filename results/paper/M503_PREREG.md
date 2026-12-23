# M503 预注册（M502 Scribus 失败诊断收口——报告 §6.2.12 + §1/M5-16 措辞 + M486 P2 更新；只读文档；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，只读文档更新；墙钟 ≤10 分钟）
> 背景：M502 离线诊断显示 Scribus best 策略在既有 collection 全部 46 步分布内 exact 1.0/x_MAE 0.039 pt、近右 6/6、past-target 20/20 符号正确、184 条合成探针全对；M498 2 次失败（起点 209/212、过冲 223/332）更像 x>203（训练 x_max≈203）域外外推；需收口进报告并更新边界措辞与 M486 P2。
> `moves:` 主命题 P2 收口：报告 §6.2.12 + §1/M5-16 措辞 + M486 P2（失败归因改为域外外推假设）；只读文档。
> `expected_delta:` `M5_REAL_GUI_REPORT.md` 新增 §6.2.12（M502 表 + 合成探针 + 结论/边界）；§1 摘要与 M5-16 行补充 M502 诊断；`M486_CLAIM_GAP_ANALYSIS.md` §5 追加 M502；changelog v2.48；`GOAL_MILESTONES.md` v2.20；`results/computer_use/M503_RESULTS.md`；**判定 503-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **503-ok**：报告 §6.2.12 + §1/M5-16 更新 + M486 更新 + changelog v2.48 + GOAL v2.20 + M503_RESULTS 写出 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档收口；0 训练/0 采集/0 推理。
