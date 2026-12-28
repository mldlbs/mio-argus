# M669 预注册（冻结学习视觉 five_12345 TTA + M660 通用在线 LS 系统辨识闭环：GIMP seed60 fresh-XCF 20 任务 eval-only live；目标 ≤1 键 ≥18/20=0.90 超 M565 手工；0 训练/0 采集）

> 日期：2026-12-28（用户指示：只有达成目标才停；本步 **0 训练、0 采集**；GIMP 留出仅评估不调参；工作日训练预算已用 1 次 21.35/600 分钟）
> 背景：M660 非学习 template_match 视觉 + 在线 LS 系统辨识闭环 live **19/20=0.95**；学习最佳 five_12345 翻转等变 TTA 两轮纯学习 live 37/60=0.617（离线视觉 0.280/0.263/0.374 px）。视觉定位与闭环控制可分：将冻结学习视觉预测器 five_12345 TTA（5 seeds × 13.7M = 68.5M <10⁸；仅在非 GIMP 训练域数据训练；GIMP 零训练/零调参）替换 template_match，接入 M660 的**通用**在线 LS 系统辨识闭环（探测 k=5/10、LS 增益更新、最多 3 轮、clamp ±30），验证 10⁸ 学习策略 + 环境反馈能否在 GIMP holdout 上达到/超过 M565 手工 18/20=0.90。
> - `experiments/computer_use/m669_learned_vision_m660_online_live.py`：
>   - 任务：GIMP seed60 20 任务规格（`m551_phase1_gimp_collection.json`，fresh XCF 由 `generate_all_xcfs` 生成，同 M660）；eval-only live；0 采集。
>   - 视觉预测器（冻结）：checkpoints seed1–5（`policy_phase1_pixelshift_flip_m609_seed1/2.pt`、`..._m615_seed3/4.pt`、`..._m621_seed5.pt`）；输入 `[current screenshot RGB, target_template RGB]` resize 392×248；每成员翻转等变 TTA `0.5*(m(x) − m(flip x))/SCALE(100)` → d_norm；5 成员均值 ×392 → d_px（正=目标在右）；不训练、不调参。
>   - 控制器（冻结，完全复用 M660）：初始测 d0 → 方向 sign(d0) → 探测 k=5；若 |delta1|<0.6 px 再探 5（k=10）；LS g_hat = Σk·delta/Σk²（需 >1e-3）；最多 3 轮：若 |d_cur|≤g_hat 停止，否则 keys=clamp(round(d_cur/g_hat),±30)（0 时取方向 ±1）→ 截图重测 → LS 更新 g_hat；每步输入截图+budget 探测/移动。
>   - 指标（同 M660 协议）：主指标 `success_le1key`（结束无错误且 |d_cur|≤g_hat，≤1 键）、`success_halfkey`（≤0.5 g_hat）、审计独立读 XCF（headless `read_offsets`）误差 median/max/≤1px 计数、总键数、总耗时、残留 pid、QGIS canonical 恢复验证。
>   - **目标/判定**：`669-live-ok` = 20 任务 live 完成 + JSON/MD + check_status_numbers 通过；**C1 达成判据（主）**：`success_le1key_n ≥ 18/20`（≥0.90，≥M565 手工 18/20）且 `audit_error_px_median ≤ 1.0`（与 M660 同标准；同时如实报告 audit ≤1px 数）。若 <18/20 → 记录负边界（不调参/不改控制器/不选任务）；不宣称 10¹⁰ 打平或 H' 已解。

## 1. 判定（锁定）
- **669-live-ok**：20 任务 live 评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：加载/执行不可恢复失败。

## 2. 边界
- 0 训练/0 采集；GIMP 仅评估（fresh XCF）；冻结学习视觉 + 冻结通用控制器；只杀自己 GIMP pid；QGIS canonical 恢复验证；不宣称 10¹⁰ 已测或 H' 已解。
