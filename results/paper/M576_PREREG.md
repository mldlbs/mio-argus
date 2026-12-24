# M576 预注册（H' Phase-2 混合方案 live 评估：冻结 M574 像素位移学习策略给初始位移 + M565 通用 k=5/10 探测与尺度不变反馈闭环；GIMP 留出 20 任务；0 训练/0 采集；~15 分钟 live）

> 日期：2026-12-25（今日训练 4 次/37.44 分钟，上限 600；采集 6、cap null；本步 **0 训练、0 采集**，1 次 live 评测；墙钟 ≤30 分钟）
> 背景：M574 学习策略单独在 GIMP 留出弱（像素位移 ≤1 键 4/20=0.20、视觉 MAE 1.01 px）；M565 纯手工通用视觉伺服 18/20（≤1 键、审计 ≤1 px）。本步检验混合：冻结 M574 像素位移策略（`policy_phase1_pixelshift_seed62_m574.pt`，13.7M，audit_env torch）由当前 392×248 截图 + target_template 预测 `d_c_norm` 作为**初始动作**，随后 M565 通用反馈闭环修正。协议：fresh GIMP seed60 XCF 20 任务（`experiments/computer_use/m576_gimp_hybrid_policy_feedback_live.py`）：①打开后截图，冻结 M550 检测器得 c_cur；c_tgt=target_template 检测中心；②向目标方向按 k=5 键探测 → d5；若 d5<0.6 图像像素再按 5 键（累计 10）测 d10；`px_per_key=d5/5 或 d10/10`（M565 稳健探测，反馈仅截图、无 headless oracle）；③用探测后当前截图+target_template 送冻结 M574 模型预测 `d_pred` → `initial_keys=clamp(round(d_pred*392/px_per_key), ±15)`；若 |c_cur−c_tgt|≤ tol 已成功则不施初始动作；否则按 initial_keys 方向键 → Ctrl+S → 截图重测 c_cur（记录 learned_initial_keys/预测/动作后误差）；④进入 M565 通用反馈环：`tol1=1.0*px_per_key/392`；若 |c_cur−c_tgt|≤tol1 成功；否则 `remaining=clamp(round((c_tgt−c_cur)*392/px_per_key), ±15)` 按键 → Ctrl+S → 截图重测，最多 8 轮；成功判据=尺度不变 ≤1 键（同时报 ≤0.5 键）；结束 `read_offsets` 仅审计 XCF 误差 px；记录 success_le1key/≤0.5 键、审计误差中位/max、初始键、轮数、总按键数、px_per_key、耗时、残留 pid、QGIS canonical；对照纯 M565（18/20、审计 ≤1 px、542.2s）与 M574 离线（≤1 键 4/20）；**判定 576-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；kill criteria：成功 <10/20 或探测不稳定 >30% → 记录边界，不在 GIMP 调参；反馈环禁止使用 headless XCF read/oracle；GIMP 仅评估不调参；0 训练/0 采集。
> `moves:` H' Phase-2 混合方案：冻结学习策略初始位移 + 通用视觉反馈闭环，GIMP 留出 20 任务 live 评估（0 采集/0 训练）。
> `expected_delta:` m576 JSON + M576_RESULTS.md：混合 live 成功/20（≤1 键）、≤0.5 键数、审计误差 px、初始键/轮数/总键数/px_per_key/耗时/环境核验；对比 M565 纯通用 18/20 与 M574 单独 4/20；判定 576-live-ok；GOAL v2.94；changelog v3.21；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练、0 采集；临时/scratch 仅 `artifacts/computer_use/m5v/`；仅终止自有 GIMP pid；恢复/核验 QGIS canonical；不重训 Florence；反馈环不得用 headless XCF read/oracle；GIMP 仅评估不调参；中断保存部分 JSON；桌面会话需可用。

## 1. 判定（锁定）
- **576-live-ok**：20/20 任务执行并保存 JSON/MD（成功/失败如实）；
- **partial**：部分执行；**fail**：无法执行。

## 2. 边界
- 混合＝学习策略（13.7M 非 10⁸/10¹⁰）+ 通用反馈；非纯学习策略，不替代 H' 学习策略评估；单模板 Task A/高饱和对象；GIMP 零训练/零调参；不宣称任意界面或 H' 已解。
