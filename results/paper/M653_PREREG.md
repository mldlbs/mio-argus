# M653 预注册（锁定）：扩增 521 样本标准无加权 MSE seed8 翻转等变策略训练 + GIMP seed60/61/62 留出离线评估（1 次训练 ~16 分钟；0 采集）

> 日期：2026-12-27（Sunday 非工作日训练已用 2/3、32.14 分钟；采集 0 cap null；本步 **1 次训练、0 采集**；墙钟 ≤40 分钟；距 last_run：执行时检查 ≥20 分钟）
> 背景：M643（旧 387 样本）与 M652（扩增 521 样本）的 `|y|` 加权 MSE seed6/seed7 均为负结果并停止；本步检验**扩增数据本身**（387→521，+34.6%；Scribus 179/Inkscape 184/Blender 158）能否在**标准无加权 MSE**（与 M609/M615 相同）下带来增益：seed8 在 521 样本上训练，其余协议完全同 M609/M615/M652（`Phase1DualFrameNet` 13.7M、Batch16、LR3e-4、400ep、在线水平翻转等变增强 p=0.5 标签取负、硬断言 n=521、无 gimp、帧存在）。
> - `experiments/computer_use/m653_expanded_mse_seed8_train.py`：损失 = `mean((pred−y)^2)`（无加权，同 M609/M615）；运行时预算闸门（本地日期 + AUTONOMY_STATE budget：non-workday runs≥3 或 weekday minutes+30>600 → blocked_by_budget 退出；python 并发检查排除自身/祖先）；`--check-gate` 只自测；checkpoint `policy_phase1_pixelshift_flip_m653_seed8_expanded_mse.pt`；参数 6×13.7M=82.2M <1e8 断言；
> - GIMP seed60/61/62 三套离线（各 20 任务，eval-only 不调参）平行评估：seed8_tta、five_12345_tta（基线复现）、five_23458_tta（seeds2,3,4,5,8）、five_12348_tta（seeds1,2,3,4,8）、six_012345_tta（复现）、six_123458_tta（seeds1–5,8）；视觉 px MAE/max、键当量、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；
> - 对照基线 five_12345（视觉 0.280/0.263/0.374 px、≤1 键 0.50/0.50/0.30、clamp MAE 0.70/0.50/0.80）和 M643/M652 加权损失负结果；**判定 653-ok = seed8 训练完成 + checkpoint + 三套评估 + JSON/MD + check_status_numbers 通过**；若闸门阻塞则不训练并如实记录；若扩增数据无加权仍无改善 → 记录边界等待预训练骨干/新任务族；不据 GIMP 选模型/调参；不宣称 H' 已解。

## 1. 判定（锁定）
- **653-ok**：训练完成 + checkpoint + 三套评估 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：被预算闸门阻塞或训练失败（如实记录）。

## 2. 边界
- 单次预注册变体、无超参搜索；GIMP 留出零训练/零调参；82.2M 10⁷–10⁸ 内；10¹⁰ 未测。
