# M670 预注册（跨任务规格复验：冻结学习视觉 five_12345 TTA + M660 在线 LS 闭环，GIMP seed61/62 fresh-XCF 40 任务 eval-only live；0 训练/0 采集；不调参）

> 日期：2026-12-28（用户指示：只有达成目标才停；距 last_run 21.7 分钟；0 训练/0 采集；GIMP 留出仅评估不调参）
> 背景：M669 在 GIMP seed60 fresh-XCF 20 任务 live 达成 **20/20=1.00 ≤1 键**、审计 20/20 ≤1px（C1 met）。但仅单套任务规格。本步在**两套未见任务规格** seed61（`m623_gimp_seed61_eval_collection.json` 20 任务）与 seed62（`m632_gimp_seed62_eval_collection.json` 20 任务）上 fresh-XCF 复验同一冻结系统（five_12345 flip-TTA 集成 68.5M<10⁸ + M660 通用在线 LS 闭环，探测 k=5/10、LS 增益、最多 3 轮、clamp ±30），无任何训练/调参/筛选。
> - `experiments/computer_use/m670_cross_spec_live.py`（复用 M669 predictor/controller 代码）：按 specs 逐任务 fresh XCF、GIMP live、评测 `success_le1key`（|d_cur|≤g_hat）、`success_halfkey`（≤0.5 g_hat）、独立 XCF 审计误差 median/max/≤1px、总键、耗时、残留 pid、QGIS canonical 恢复。
> - **稳健性判据（预注册锁定）**：`670-live-ok` = 40 任务 live 完成 + JSON/MD + check_status_numbers 通过；**跨规格巩固判据**：combined 60 任务（M669 seed60 20/20 + 本步 40）`success_le1key_n ≥54/60`（≥0.90）且每套 spec ≥17/20（≥0.85）且审计 median ≤1.0px。若达标 → 记录跨规格稳健的 C1；若未达 → 如实记录单规格局限（不调参/不改控制器/不挑任务）。

## 1. 判定（锁定）
- **670-live-ok**：40 任务 live 完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：不可恢复失败。

## 2. 边界
- 0 训练/0 采集；GIMP 仅评估；冻结权重与控制器；只杀自己 GIMP pid；QGIS canonical 恢复；不宣称 10¹⁰ 已测或开放 GUI 打平。
