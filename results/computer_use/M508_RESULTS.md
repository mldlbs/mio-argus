# M508 结果：Scribus 域外修复闭环收口 **508-ok**——报告 §6.2.13 + §1 摘要/M5-16（best live 120/120）+ M486 P2 更新；只读文档，0 训练/0 采集

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3 cap null）　预注册：`M508_PREREG.md`（508-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `results/paper/M5_REAL_GUI_REPORT.md` 新增 **§6.2.13 Scribus 域外修复闭环（M502→M505→M506→M507）**：诊断（旧右侧 x>203 x_MAE 6.601/exact 0.267/bias −6.601）→ 采集（15 任务/22 步/15 步 >203，189.3s）→ 训练（1714 对，280.87s；新右侧 exact 1.0/x_MAE 0.021；原留出 exact 1.0/x_MAE 0.111）→ live（同 seed31 20 任务 20/20 strong，30 步，254.5s；task13 1 步 exact、task18 2 步 exact）；合并 best-checkpoint live **120/120**（四类各 30/30；总步数 167）。
- §1 诚实口径摘要块（基于 M454–M507）与 M5-16 行同步更新（best live 120/120；Scribus 右侧修复闭环）；边界仍为 seed 生成单模板小样本。
- `results/paper/M486_CLAIM_GAP_ANALYSIS.md` §5 追加 M505–M508 闭环与 P2 剩余边界。
- `GOAL_MILESTONES.md` v2.25；报告 changelog v2.53；判定 **508-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步候选
- 维护健康检查（M454–M508 证据/环境/git/预算核验，含 QGIS canonical 与 push 重试）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M508：Scribus 域外修复闭环收口 **508-ok**（报告 §6.2.13 + §1/M5-16 + M486 P2；GOAL v2.25 + changelog v2.53；只读；0 训练/0 采集） |
