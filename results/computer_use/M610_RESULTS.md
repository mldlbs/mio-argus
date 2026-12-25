# M610 结果：M609 收口 + seed-wise TTA/两两集成只读消融 **610-ok**——TTA 对等变增强新种子最关键（seed1 6.45→1.07 px；seed2 3.52→1.92）；3 集成 TTA 精确复现 **0.556 px/2.686 键/≤1 键 0.40/clamp MAE 1.90**；2 模型 seed1+seed2 TTA 0.572 px/键 2.705/≤1 键 0.20/clamp hit±1 0.60/MAE 1.70（27.4M，4 前向）；0 训练/0 采集

> 日期：2026-12-25（今日训练 9 次/120.73 分钟 cap 600；采集 9 cap null）　预注册：`M610_PREREG.md`（610-ok = 消融 JSON + 文档 + check_status_numbers 通过）
> 成本：**0 训练、0 采集**；只读推理 1.20 秒（audit_env，3 个已有 checkpoint；GIMP 留出 eval-only 不调参）。

## 1. 只读消融（`experiments/computer_use/m610_seedwise_tta_ablation.py` → `results/computer_use/m610_seedwise_tta_ablation.json`）

- 复现检查：triple_tta 视觉 MAE **0.5563** = M609 报告 0.5563（match ✓）。
- GIMP 留出 20 任务（TTA = 0.5*(f(x)−f(flip(x)))，集成 = 成员预测平均）：

| 变体 | 成员/前向 | 视觉 MAE/max px | 键当量 MAE | ≤1 键率 | key MAE 未 clamp | clamp 精确/hit±1/MAE |
|---|---:|---:|---:|---:|---:|---:|
| seed0 plain (M574) | 1/1 | 1.015/3.509 | 4.766 | 0.20 | 5.411 | 0.15/0.25/3.55 |
| seed0 TTA | 1/2 | 0.815/2.418 | 3.929 | 0.20 | 4.068 | 0.20/0.40/2.70 |
| seed1 plain | 1/1 | 6.450/9.289 | 30.892 | 0.00 | 30.162 | 0.15/0.20/13.90 |
| **seed1 TTA** | 1/2 | **1.071**/2.090 | 5.073 | 0.05 | 4.468 | 0.20/0.20/2.85 |
| seed2 plain | 1/1 | 3.518/6.157 | 16.228 | 0.00 | 16.208 | 0.30/0.40/4.70 |
| **seed2 TTA** | 1/2 | **1.922**/3.819 | 9.024 | 0.05 | 9.569 | 0.40/0.50/2.60 |
| pair 0+1 TTA | 2/4 | 0.749/2.240 | 3.570 | 0.15 | 3.073 | 0.30/0.50/1.65 |
| pair 0+2 TTA | 2/4 | 1.070/2.259 | 5.064 | 0.05 | 5.331 | 0.30/0.45/2.45 |
| **pair 1+2 TTA** | 2/4 | **0.572**/1.239 | **2.705** | 0.20 | **2.888** | 0.40/**0.60**/**1.70** |
| **triple TTA (M609)** | 3/6 | **0.556**/1.365 | **2.686** | **0.40** | 2.966 | 0.40/0.55/**1.90** |
| 0 plain+1 TTA+2 TTA | 3/6 | 0.558/1.566 | 2.711 | 0.45 | 3.419 | 0.30/0.55/2.05 |
| 0 plain+2 TTA | 2/4 | 1.097/2.411 | 5.277 | 0.10 | 5.574 | 0.35/0.45/2.45 |

- **结论**：
  1. **TTA/等变对称化是关键**：翻转增强的新种子 plain 预测有严重系统偏差（6.45/3.52 px），TTA 后降至 1.07/1.92 px（clamp MAE 13.9→2.85、4.7→2.60）；seed0 也由 1.015→0.815 px；
  2. 集成进一步降低误差：3 集成 TTA 视觉 0.556 px/键 2.686，但 ≤1 键率（0.40）高于 pair 1+2 TTA（0.20）；pair 1+2 TTA 用 2 模型（27.4M、4 前向）达到 0.572 px/clamp hit±1 0.60/MAE 1.70，是低成本强候选；
  3. 仍低于手工通用 M565 18/20（≤1 键 0.90，非学习）；GIMP 留出零训练/零调参（仅只读消融，不用于调参；主配置仍按 M609 预定义 triple TTA）；训练 3 模型总 41.1M 在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 已解；
  4. 下一步：live GIMP 留出 20 任务评估（M609 triple TTA 一次性预测 + 通用 k=5/10 探测 px/key，尺度不变 ≤1 键判据/审计），或 pair 1+2 TTA 作对照（新预注册决定）；先冻结 triple TTA 主配置。

## 2. 文档收口

- `M5_REAL_GUI_REPORT.md` 新增 §6.3.15：M609/M610 结果表、机制（翻转等变 TTA 消偏 + 集成）、边界（仍低于 M565）、41.1M 参数边界。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M609–M610：首次学习策略正进展但未达 H'；下一步 live GIMP 验证。
- `GOAL_MILESTONES.md` v3.28；报告 changelog v3.55；判定 **610-ok**：`check_status_numbers` 通过。

## 3. 下一步（`M611`：M609 triple TTA 学习策略 live GIMP 留出 20 任务评估——通用 k=5/10 探测 px/key + 一次性预测按键 + 尺度不变 ≤1 键判据/审计；0 训练/0 采集；约 10 分钟 live）

- 预注册草案：实现 `m611_gimp_learned_ensemble_live.py`：打开 fresh GIMP seed60 XCF 20 任务（m551 setup/READ_CODE）；每任务：初始截图 + target_template → 冻结 M550 检测器得 c_cur,c_tgt；通用 k=5/10 稳健探测得 px_per_key（M565 协议，仅截图）；3 个 checkpoint（seed0/1/2）对当前截图+target_template 做 plain 与 TTA 预测（0.5*(f(x)−f(flip(x)))），平均得 d_pred → `keys = clamp(round(d_pred*392/px_per_key), ±30)`（覆盖 GIMP 任务最多 ~24 键；纯前馈一次动作，不使用反馈环多轮修正、失败不重试）→ 按对应方向键后 Ctrl+S → 重测 c_cur；成功判据=尺度不变 |c_cur−c_tgt|≤1.0*px_per_key/392（≤1 键）与 ≤0.5 键同时报告；headless read_offsets 仅结束审计 XCF 误差 px；记录 success/20、≤0.5 键、审计误差中位/max、pred_keys/px_per_key/耗时/残留/QGIS；**判定 611-live-ok = 20 任务执行并 JSON/MD 保存**；0 训练/0 采集；GIMP eval-only 不调参；kill criteria 成功 <5/20 记录边界不调参。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M610：M609 收口 + seed-wise TTA 消融 **610-ok**（TTA 关键：seed1 6.45→1.07、seed2 3.52→1.92 px；triple TTA 复现 0.556 px/2.686 键/≤1 键 0.40/MAE 1.90；pair 1+2 TTA 0.572 px/键 2.705/≤1 键 0.20/clamp hit1 0.60/MAE 1.70；报告 §6.3.15 + M486 §8；0 训练/0 采集） |
