# M511 结果：只读文档指针一致性核对 **511-ok**——README 综合报告段 + READER_MAP §8 顶部补齐 M5 最新诚实口径指针；只读/最小编辑，0 训练/0 采集

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3 cap null）　预注册：`M511_PREREG.md`（511-ok = 审计/指针修复写入且 check_status_numbers 通过）

## 1. 审计发现与最小修复
- `README.md` 研究/综合报告段只指向 `docs/REPORT.md`，无 M5 主报告指针 → 加“M5 真实 GUI 主报告（最新诚实口径）”指针行（§1 摘要：127,009 参数、双套 live 120/120、Scribus 修复闭环、前向 39k–50k× vs 端到端非 1/100、VLM 1/16 exact 与边界；M486 §6 对账 + GOAL）。
- `results/paper/READER_MAP.md` §8 标题仍为 2026-12-17 旧范围（M218–M248）→ 在 §8 顶部加“2026-12-23 最新指针（M454–M510）”块（M5-V 四应用 127,009 参数；§6.2.9 VLM 基线、§6.2.10 成本口径、§6.2.11–§6.2.13 扩样与 Scribus 修复闭环、best live 120/120；M486 §6 对账、GOAL）。
- `docs/REPORT.md` / `results/paper/PROJECT_STATUS.md` / `H_STATUS_REPORT.md` 为历史汇总/冻结页，不含 M5 引用；不改写历史文件（其日期/冻结注释已标明范围）。
- `M5_REAL_GUI_REPORT.md` changelog v2.56；`GOAL_MILESTONES.md` v2.28；判定 **511-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读核对 + 最小文档指针编辑；未改结果 JSON/数据表；0 训练/0 采集/0 推理。

## 3. 下一步候选
- 维护健康检查（环境/git/预算/证据核验）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M511：只读文档指针一致性核对 **511-ok**（README + READER_MAP 指针更新；报告 v2.56 + GOAL v2.28；只读/最小编辑；0 训练/0 采集） |
