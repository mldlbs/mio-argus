# M575 结果：M574 趋势检验收口 **575-ok**——报告 §6.3.8 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-25（今日训练 4 次/37.44 分钟 cap 600；采集 6 cap null）　预注册：`M575_PREREG.md`（575-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.8：M571（253 样本）vs M574（387 样本）对照——GIMP 留出像素位移 ≤1 键 0.05→0.20（4/20：task7/12/13/20）、hit±1 0.20→0.25、clamp MAE 3.80→3.55，视觉 MAE 1.031→1.015 px（max 2.421→3.509 变差）、键当量 4.754→4.766；key-dose 退化（exact 0.20→0.00、hit±1 0.25→0.00、MAE 3.15→3.85）而训练应用近完美（exact 0.712/0.800/0.742、hit±1 1.0、MAE 0.288/0.200/0.258）→ 训练应用过拟合/外观域差、趋势非单调；仍远低于 M565 18/20；GIMP 零训练/零调参；13.7M 非 10⁸/10¹⁰；不宣称 H'。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M574–M575 Option A 趋势检验结论/下一步（混合学习+通用反馈闭环 or 跨应用外观/布局多样性采集）。
- `GOAL_MILESTONES.md` v2.93；报告 changelog v3.20；判定 **575-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步（`M576`：混合方案 live 评估——M574 像素位移学习策略给初始位移 + M565 通用 k=5/10 探测与尺度不变反馈闭环，GIMP 留出 20 任务；0 训练/0 采集；~15 分钟 live）

- 预注册草案：实现 `experiments/computer_use/m576_gimp_hybrid_policy_feedback_live.py`：GIMP 留出 20 任务 fresh XCF（seed60）；加载冻结 `policy_phase1_pixelshift_seed62_m574.pt`（13.7M，audit_env torch），输入当前 392×248 截图 + target_template → 预测 d_c_norm；①冻结 M550 检测器得 c_cur,c_tgt；若 |c_tgt−c_cur|≤... 先走通用 k=5/10 稳健探测得 px_per_key（M565 协议，反馈仅截图；无 headless oracle）；`initial_keys = clamp(round(d_pred*392/px_per_key), ±15)` → 按该方向键 → Ctrl+S → 截图重测 c_cur（记录 learned_initial_keys / rounds）；②进入 M565 通用反馈闭环：若 |c_cur−c_tgt| ≤ 1.0*px_per_key/392 成功；否则按方向键 ≤15/轮（基于当前 px_per_key ± 重新探测 k=5/10 每 2 轮更新），最多 8 轮；成功判据尺度不变 ≤1 键（同时报 ≤0.5 键）；结束 read_offsets 仅审计 XCF 误差 px；记录 success/20、≤0.5 键数、审计误差中位/max、轮数/总按键数/初始键/耗时/px_per_key、残留 pid、QGIS canonical；对照 M565 纯通用伺服（18/20、审计≤1px、542.2s）与 M574 离线（≤1 键 4/20）；**判定 576-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；0 训练/0 采集；GIMP 留出评估-only 不调参；kill criteria 若 <10/20 或探测不稳 >30% 记录边界不调参。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M575：M574 收口 **575-ok**（报告 §6.3.8 + M486 §8 + GOAL v2.93 + changelog v3.20；只读；0 训练/0 采集） |
