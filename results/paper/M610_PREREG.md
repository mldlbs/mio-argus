# M610 预注册（M609 收口 + seed-wise TTA / 两两集成只读消融；复用已存 3 checkpoint，0 训练/0 采集；报告 §6.3.15 + M486 §8）

> 日期：2026-12-25（今日训练 9 次/120.73 分钟，上限 600；采集 9、cap null；本步 **0 训练、0 采集**，只读文档 + 已有 checkpoint 离线推理消融；墙钟 ≤15 分钟；距 last_run 14.4 分钟 <20 分钟，按防抖动仅只读小工作）
> 背景：M609 首次正进展——3-seed 集成 + 翻转 TTA 在 GIMP 留出视觉 0.556 px/键当量 2.686/≤1 键 8/20=0.40/clamp hit±1 0.55/MAE 1.90（vs M574 1.015/4.766/0.20/0.25/3.55；仍低于 M565 手工 18/20=0.90）。需收口并做 seed-wise TTA 消融确认机制与最低成本配置：
> - `experiments/computer_use/m610_seedwise_tta_ablation.py`（只读推理；加载已存 seed0=M574、seed1/seed2=m609 三个 checkpoint；数据/评估同 M609 GIMP 留出 20 任务 + M565 px_per_key，eval-only 不调参）：计算 seed0/seed1/seed2 各自 plain 与 flip TTA（0.5*(f(x)−f(flip(x)))）；两两 TTA（0+1、0+2、1+2）；三个 TTA 集成（0+1+2，预期复现 M609 0.556 px）；以及 seed0 plain + seed2 TTA 等关键组合；报告视觉 px MAE/max、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp exact/hit±1/MAE + 每任务预测；输出 `results/computer_use/m610_seedwise_tta_ablation.json` + `M610_RESULTS.md`；
> - 文档：`M5_REAL_GUI_REPORT.md` §6.3.15（M609 结果表/机制/边界）、`M486_CLAIM_GAP_ANALYSIS.md` §8（首次正进展但未达 H'）、changelog v3.55、GOAL v3.28；**判定 610-ok = 消融 JSON + 文档 + check_status_numbers 通过**；0 训练/0 采集/不启动应用；不宣称 H' 已解。
> `moves:` H' 收口 + 机制分析：M609 结果文档化 + seed-wise TTA/两两集成只读消融（0 采集/0 训练）。
> `expected_delta:` 报告 §6.3.15 + M486 §8 更新 + m610 消融 JSON（各 seed plain/TTA/两两/TTA 组合指标与最优低成本配置）+ changelog v3.55 + GOAL v3.28 + M610_RESULTS.md；check_status_numbers 通过；判定 610-ok；0 训练/0 采集。
> `stop_rule:` 只读文档 + 已有 checkpoint/PNG 推理：0 训练、0 采集、不启动应用；不改既有结果 JSON；GIMP 仅评估不调参；≤15 分钟；若 TTA/集成复现结果不一致如实记录。

## 1. 判定（锁定）
- **610-ok**：消融 JSON + 报告/M486/GOAL/changelog 更新 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读消融 + 文档；0 训练/0 采集；GIMP 留出零调参；不宣称 H' 或任意界面已解。
