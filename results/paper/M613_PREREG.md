# M613 预注册（H' 混合端到端 live：M609 triple-TTA 学习先验 + M565 通用反馈闭环；GIMP 留出 20 任务；0 训练/0 采集；~10 分钟 live）

> 日期：2026-12-25（今日训练 9 次/120.73 分钟，上限 600；采集 9、cap null；本步 **0 训练、0 采集**，1 次 live 评测；墙钟 ≤30 分钟）
> 背景：M611 纯前馈 triple-TTA live ≤1 键 5/20=0.25（审计中位 3 px），M612 显示差距主因整数取整/一次性开环（1–3 键残差）；手工通用反馈 M565 18/20（≤1 键、审计 ≤1 px）、M576（M574 先验+反馈）18/20（28 轮、360 键）。本步测试更强学习先验（M609 triple-TTA，离线视觉 0.556 px）在通用反馈闭环内是否有净收益：
> - `experiments/computer_use/m613_gimp_learned_prior_generic_feedback_live.py`：fresh GIMP seed60 XCF 20 任务（eval-only 不调参）；每任务：初始截图 + target_template → 冻结 M550 检测器得 c_cur,c_tgt；通用 k=5/10 探测得 px_per_key（M565 协议，仅截图）；3 模型 triple-TTA 由探测后当前截图+target_template 预测 d_pred → `init_keys = clamp(round(d_pred*392/px_per_key), ±15)`，按方向键 → Ctrl+S → 重测 c_cur（记录 learned initial keys）；然后进入 M565 通用反馈闭环：若 `|c_cur−c_tgt| ≤ 1.0*px_per_key/392` 成功；否则 `remaining = clamp(round((c_tgt−c_cur)*392/px_per_key), ±15)`（0 时取方向 ±1）→ 按方向键 → Ctrl+S → 截图重测，最多 8 轮；成功判据=尺度不变 ≤1 键（同时报 ≤0.5 键）；反馈环仅用截图+冻结 M550 检测器；结束 `read_offsets` 仅审计 XCF 误差 px；记录 success/20、≤0.5 键、审计误差中位/max、初始学习键中位/总、反馈轮数、总按键、px_per_key、耗时、残留 pid、QGIS canonical；
> - **对照**：纯通用 M565（18/20、42 轮、308 键、542.2s）、M576（M574 先验+反馈 18/20、28 轮、360 键、587.2s）、M611 纯前馈（5/20、297 键、455.8s）；
> - **判定 613-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；kill criteria：成功 <10/20 或探测不稳 >30% → 记录边界，不在 GIMP 调参；0 训练/0 采集；桌面已探测 OK、无残留、QGIS canonical ok；新 scratch `m613_live_xcf`/`m613_shots`。
> `moves:` H' 混合端到端 live：M609 triple-TTA 学习先验 + M565 通用反馈闭环，GIMP 留出 20 任务（0 采集/0 训练）。
> `expected_delta:` m613 JSON + M613_RESULTS.md：混合 live 成功/20（≤1 键、≤0.5 键）、审计误差、初始键/反馈轮数/总键/耗时 vs M565 18/20 与 M576 18/20 与 M611 5/20；判定 613-live-ok；GOAL v3.31；changelog v3.58；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练、0 采集；仅自有 GIMP pid 清理；恢复/核验 QGIS canonical；不重训 Florence；反馈环仅截图+冻结 M550 检测器，headless XCF read 仅结束审计；GIMP 仅评估不调参；中断保存部分 JSON；桌面需可用。

## 1. 判定（锁定）
- **613-live-ok**：20/20 任务执行并保存 JSON/MD（成功/失败如实）；
- **partial**：部分执行；**fail**：无法执行。

## 2. 边界
- 混合=学习先验+通用反馈（非纯学习策略）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；41.1M 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
