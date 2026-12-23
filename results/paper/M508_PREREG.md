# M508 预注册（Scribus 域外修复闭环收口——报告 §6.2.13 + §1/M5-16 行 + M486 P2 更新；只读文档；0 训练/0 采集）

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**，只读文档更新；墙钟 ≤10 分钟）
> 背景：M502 诊断（旧策略右侧 x>203 exact 0.267/x_MAE 6.60）→ M505 采集右侧 15 任务 → M506 组合训练（280.87s；新右 exact 1.0/x_MAE 0.022，原留出 exact 1.0）→ M507 同 M498 seed31 20 任务 live **20/20**（30 步，254.5s；task13/18 均 0 误差修复），合并 best-checkpoint live 达 **120/120**；需收口进报告并更新摘要/M5-16/M486。
> `moves:` 主命题 P2 收口：报告 §6.2.13 + §1 摘要/M5-16 行（best live 120/120）+ M486 P2 状态；只读文档。
> `expected_delta:` `M5_REAL_GUI_REPORT.md` 新增 §6.2.13（M502→M505→M506→M507 闭环表 + 边界）；§1 摘要（基于 M454–M507；best live 120/120 四类各 30/30）与 M5-16 行更新；`M486_CLAIM_GAP_ANALYSIS.md` §5 追加 P2 Scribus 失败闭环/剩余边界；changelog v2.53；`GOAL_MILESTONES.md` v2.25；`results/computer_use/M508_RESULTS.md`；**判定 508-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **508-ok**：报告 §6.2.13 + §1/M5-16 更新 + M486 更新 + changelog v2.53 + GOAL v2.25 + M508_RESULTS 写出 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档收口；0 训练/0 采集/0 推理。
