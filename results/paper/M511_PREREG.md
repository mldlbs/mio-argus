# M511 预注册（只读文档指针一致性核对——README/READER_MAP 指向最新 M5 报告摘要与最终对账；只读/最小文档编辑；0 训练/0 采集）

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**，只读核对 + 最小文档指针修复；墙钟 ≤10 分钟）
> 背景：M510 完成最终 claim–evidence 对账后，检查顶层入口文档是否与报告 §1 诚实摘要/§6.2/最终对账一致。已初查：`README.md` 研究段只指向 `docs/REPORT.md`（无 M5 指针）；`results/paper/READER_MAP.md` §8 仍只写 M218–M248 旧范围，缺少 M454–M510 最新主命题（127,009 参数、best live 120/120、端到端非 1/100、同任务 8B 基线 1/16 exact、Scribus 修复闭环）。本步仅加指针/摘要块，不动数据表。
> `moves:` 主命题交付：只读核对 + 最小文档指针修复（README/READER_MAP 指向 M5 报告 §1/§6.2/§6 与 GOAL）；0 采集。
> `expected_delta:` `README.md` 综合报告段加 M5 主报告/GOAL 指针行；`results/paper/READER_MAP.md` §8 顶部加 2026-12-23 最新指针摘要块；`M5_REAL_GUI_REPORT.md` changelog v2.56；`GOAL_MILESTONES.md` v2.28；`results/computer_use/M511_RESULTS.md`；`check_status_numbers.py` 通过；**判定 511-ok = 审计/指针修复写入且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读/最小文档编辑（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **511-ok**：README/READER_MAP 指针更新 + changelog v2.56 + GOAL v2.28 + M511_RESULTS 写出 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 文档指针核对/最小编辑；0 训练/0 采集/0 推理。
