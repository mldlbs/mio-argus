# M515 预注册（报告关键数字 ↔ 结果 JSON 只读自动交叉审计；0 训练/0 采集/0 推理）

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**，只读审计；墙钟 ≤10 分钟）
> 背景：最终报告 §1/§6.2 含大量精确数字；M515 写只读脚本从既有 JSON/checkpoint 元数据直接重算/核对核心断言（live 成功数/步数、扩样合计、VLM 基线 exact/MAE、前向/端到端成本、Scribus 修复对照、参数量 127,009），防转录错误。
> `moves:` 主命题 P3 交付：自动化只读交叉审计报告关键数字与底层 JSON（0 采集）。
> `expected_delta:` `experiments/paper/m515_claim_number_audit.py` + `results/computer_use/m515_claim_number_audit.json` + `results/computer_use/M515_RESULTS.md`：逐项核对结果（audit-ok/不一致如实列出）；changelog v2.60；GOAL v2.32；`check_status_numbers` 通过；**判定 515-audit-ok = 所有核对项与 JSON 值一致（或如实列不一致）且 check_status_numbers 通过**；0 训练/0 采集/0 推理。
> `stop_rule:` 只读 JSON/checkpoint 元数据（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **515-audit-ok**：核对项全部 PASS（或如实记录不一致）+ changelog v2.60 + GOAL v2.32 + M515_RESULTS 写出 + check_status_numbers 通过；
- **partial**：有缺项；**fail**：无法完成。

## 2. 边界
- 只读数字交叉审计（不重跑实验/不推理）；0 训练/0 采集。
