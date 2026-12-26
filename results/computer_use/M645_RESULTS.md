# M645 结果：M644 域偏移诊断收口 + 路线决策 **645-ok**——报告 §6.3.30 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null）　预注册：`M645_PREREG.md`（645-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.30：M644 训练域幅度诊断表（five_12345 训练域幅度比 1.0228/中位 1.0197、斜率 1.0294、corr 0.9997、g_ls 0.9770/g_amp 0.9782；分 app blender 0.997/inkscape 1.038/scribus 1.029；six 0.964/0.9997；seed5 0.918/0.954；GIMP 0.910 收缩为域偏移）+ 训练样本增益应用 GIMP 表（seed60 视觉 0.280→0.306/0.304、≤1 键 0.50→0.40、clamp MAE 0.70→0.80；seed61 0.263→0.279/0.278、0.50→0.55、0.50→0.45；seed62 0.374→0.415/0.412、0.30→0.30、0.80→0.85；三套不一致变差 → 停止零训练增益校正）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M644–M645 结论/下一步：M643 加权损失 seed6 训练仍为排队待执行（预注册/脚本/闸门就绪；今日 3/3 满，跨日预算重置后执行）；若仍无改善则记录边界等待预训练骨干/新任务族。
- `GOAL_MILESTONES.md` v3.62；报告 changelog v3.89；判定 **645-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M643` 排队：加权损失 seed6 训练 + GIMP seed60/61/62 留出离线评估；须本地日期跨日/预算重置后执行；1 次训练 ~12 分钟；0 采集）

- 预注册：`M642_PREREG.md`、`M643_PREREG.md`（已锁定）；脚本 `experiments/computer_use/m643_weighted_loss_seed6_train.py`（预算闸门 + 三套离线评估）；执行前检查本地日期与 budget（non-workday runs<3 / weekday minutes<600）、`nightly_audit --fast` PASS、无并发；若闸门仍 blocked_by_budget（今日 3/3）则**不训练**，如实记录阻塞并保持排队；跨日额度重置后运行训练（~12 分钟）并验证 checkpoint + `m643_weighted_loss_seed6_eval.json` 三套评估；对照 five_12345 基线（0.280/0.263/0.374 px、≤1 键 0.50/0.50/0.30、clamp MAE 0.70/0.50/0.80）；判定 643-ok = 训练 + checkpoint + 三套评估 + JSON/MD + check_status_numbers。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M645：M644 域偏移诊断收口 + 路线决策 **645-ok**（报告 §6.3.30 + M486 §8 + GOAL v3.62 + changelog v3.89；只读；0 训练/0 采集） |
