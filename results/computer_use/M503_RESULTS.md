# M503 结果：M502 Scribus 诊断收口 **503-ok**——报告 §6.2.12 + §1/M5-16 措辞 + M486 P2 更新；只读文档，0 训练/0 采集

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2 cap null）　预注册：`M503_PREREG.md`（503-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `results/paper/M5_REAL_GUI_REPORT.md` 新增 **§6.2.12 Scribus 右边界失败离线诊断（M502）**：既有 collection 46 步分布内 exact 1.0 / x_MAE 0.039 pt / sign 1.0；近右≥190 6/6；past-target 20/20 符号正确；184 条合成 target 探针全对（近右 24 条 x_MAE 0.05；target<x_before 近右 12/12、其余 80/80）；结论：M498 2 失败更像 x>203 域外外推，非分布内右边界系统偏差（未验证 live 截图，假设非因果）。
- §1 诚实口径摘要与 M5-16 行同步更新 Scribus 失败措辞（指向 M502 假设）；`M486_CLAIM_GAP_ANALYSIS.md` §5 追加 M502/M503。
- `GOAL_MILESTONES.md` v2.20；报告 changelog v2.48；判定 **503-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步候选
- 维护健康检查（P0/P1/P2 诊断/ P3 收口后环境/状态/git 核验；含 push 重试）；
- 可选 P2 修复（扩展 Scribus 右侧数据+外推样本训练，需采集+训练预算与预注册；或按人工审阅指示）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M503：M502 Scribus 诊断收口 **503-ok**（报告 §6.2.12 + §1/M5-16 + M486 P2；GOAL v2.20 + changelog v2.48；只读；0 训练/0 采集） |
