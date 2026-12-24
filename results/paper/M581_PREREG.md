# M581 预注册（M580 收口 + H' Phase-2 学习策略边界总结/路线决策——报告 §6.3.11 + M486 §8 更新；只读文档；0 训练/0 采集）

> 日期：2026-12-25（今日训练 6 次/72.62 分钟，上限 600；采集 6、cap null；本步 **0 训练、0 采集**，只读文档更新；墙钟 ≤10 分钟；距 last_run 16 分钟 <20 分钟，按防抖动仅只读小工作）
> 背景：M580 `Phase1SpatialNetV2`（34.1M，6ch+LayerNorm+线性输出）训练正常（loss 13.09→0.125，训练应用视觉 0.58–1.38 px）但 GIMP 留出域外过拟合（输出恒定 d_pred≈−0.029 → 视觉 MAE 11.07 px、键当量 53.19、≤1 键 0/20、clamp MAE 13.9）。综合 M555–M580：Phase-2 学习策略在当前 3 应用同模板/合成外观数据与从零训练 10⁷–10⁸ 小网络条件下，GIMP 留出远未达标（最佳学习 M574：视觉 1.015 px≈4.77 键、≤1 键 4/20=0.20；M571 key MAE 3.15/exact 0.20），与 M565 手工通用反馈 18/20 差距大；需诚实收口并给出 Phase-2 结论与剩余方向。
> `moves:` H' Phase-2 收口：报告 §6.3.11 + M486 §8 更新（M574/M578/M580 对照 + Phase-2 学习策略总账/边界/剩余方向）；只读文档。
> `expected_delta:` `M5_REAL_GUI_REPORT.md` §6.3.11（M574 vs M578 vs M580 表 + Phase-2 结论：样本量/表示/架构三线均未达 H'，瓶颈指向预训练/外观多样性）+ `M486_CLAIM_GAP_ANALYSIS.md` §8（Phase-2 learned-policy verdict + 剩余方向条件）；changelog v3.26；GOAL v2.99；`results/computer_use/M581_RESULTS.md`；**判定 581-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **581-ok**：报告 §6.3.11 + M486 §8 更新 + changelog v3.26 + GOAL v2.99 + M581_RESULTS + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档收口；0 训练/0 采集/0 推理。
