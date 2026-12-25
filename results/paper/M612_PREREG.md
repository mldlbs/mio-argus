# M612 预注册（M611 收口 + live-vs-offline 差异只读分析；报告 §6.3.16 + M486 §8；0 训练/0 采集）

> 日期：2026-12-25（今日训练 9 次/120.73 分钟，上限 600；采集 9、cap null；本步 **0 训练、0 采集**，只读文档 + 已有 JSON 统计分析；墙钟 ≤15 分钟）
> 背景：M611 live pure feedforward triple-TTA：≤1 键 5/20=0.25、≤0.5 键 4/20、审计中位 3 px/max 6 px、总键 297、455.8s；离线同权重 8/20=0.40 视觉 0.556 px。需收口并量化 live 与离线差异来源（probe 先按 5 键后状态预测、整数取整、检测器/标签尺度差异）。
> - 只读分析脚本 `experiments/computer_use/m612_live_vs_offline_gap_analysis.py`（仅读 M611/M610 JSON，不加载模型/不推理/不采集/不启动应用）：逐任务比较 live `d_pred/keys/audit_err/success` vs 离线 triple_tta `d_pred/pred_keys/err_px/err_keys/le1`；计算 `d_pred` 差与预期 probe 状态偏移（−sign(d_offline)*5*pkk/392，若 probe10 则 10）的残差、live/离线 ≤1 键集合差（overlap/only）、live 审计误差与总键误差/离线误差的相关；输出 `results/computer_use/m612_live_vs_offline_gap_analysis.json` + `M612_RESULTS.md`；
> - 文档：`M5_REAL_GUI_REPORT.md` §6.3.16（M611 live 表 + 差异分析 + 与离线/M565 对照 + 边界）+ `M486_CLAIM_GAP_ANALYSIS.md` §8（M609–M611 学习策略：离线 0.556 px/≤1 键 0.40；live 纯前馈 5/20=0.25；仍低于 M565 0.90；下一步混合学习先验+通用反馈闭环或进一步训练）；changelog v3.57；GOAL v3.30；**判定 612-ok = 差异分析 JSON + 文档 + check_status_numbers 通过**；0 训练/0 采集。
> `moves:` H' 收口：M611 live 结果文档化 + live/offline 差异只读量化（0 采集/0 训练）。
> `expected_delta:` 报告 §6.3.16 + M486 §8 更新 + m612 差异分析 JSON（probe 偏移残差/集合差/相关性）+ changelog v3.57 + GOAL v3.30 + M612_RESULTS.md；check_status_numbers 通过；判定 612-ok；0 训练/0 采集。
> `stop_rule:` 只读文档/已有 JSON 统计：0 训练、0 采集、不加载模型推理、不启动应用；不改既有结果 JSON；GIMP 不调参；≤15 分钟。

## 1. 判定（锁定）
- **612-ok**：差异分析 JSON + 文档更新 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读统计/文档；0 训练/0 采集；不宣称 H' 或任意界面已解。
