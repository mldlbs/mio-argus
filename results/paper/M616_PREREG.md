# M616 预注册（M615 路线 A 收口 + 结论/下一步——报告 §6.3.18 + M486 §8 更新；只读文档；0 训练/0 采集）

> 日期：2026-12-26（今日训练 2/3 次（周六非工作日）、22.99 分钟；采集 0、cap null；本步 **0 训练、0 采集**，只读文档；墙钟 ≤10 分钟；距 last_run 4.8 分钟 <20 分钟，按防抖动仅只读小工作）
> 背景：M615 新训 seed3/4 并组成 5×13.7M=68.5M 集成+翻转 TTA：主配置 five 01234 TTA GIMP 留出视觉 0.388 px/键当量 1.894/≤1 键 0.35/clamp hit±1 0.70/clamp MAE 1.35（vs triple 0.556/2.686/0.40/0.55/1.90，连续误差 −30% 但 ≤1 键略降）；seed 方差大：seed3 TTA 0.243 px/≤1 键 0.50/MAE 0.70、seed4 TTA 0.999 px、quad 1234 TTA 0.294 px/≤1 键 0.40/MAE 0.95；post-hoc 观察不用于选模型；仍低于 M565 0.90。需收口并定下一步。
> - 只读更新 `M5_REAL_GUI_REPORT.md` §6.3.18（M615 表 + 连续 vs 阈值指标 + seed 方差 + 主配置 five TTA + 与 triple/M565 对照 + 边界）+ `M486_CLAIM_GAP_ANALYSIS.md` §8（路线 A 结论：集成扩至 68.5M 持续降低连续误差但 ≤1 键阈值未突破、seed 方差大；下一步候选：预注册 live 纯前馈验证主配置 five TTA（不按 GIMP 选模型）、更多样训练/正则、或预训练骨干需下载/新任务族/边界）；changelog v3.61；GOAL v3.34；`M616_RESULTS.md`；**判定 616-ok = 文档更新 + check_status_numbers 通过**；0 训练/0 采集。
> `moves:` H' 收口：M615 路线 A 文档化与下一步决策（主配置 five TTA live 验证优先；只读文档）。
> `expected_delta:` 报告 §6.3.18 + M486 §8 更新 + changelog v3.61 + GOAL v3.34 + M616_RESULTS.md；check_status_numbers 通过；判定 616-ok；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **616-ok**：文档更新 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档；0 训练/0 采集；不宣称 H' 或任意界面已解。
