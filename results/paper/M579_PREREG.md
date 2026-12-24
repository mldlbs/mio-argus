# M579 预注册（M578 塌缩收口 + 只读根因诊断——报告 §6.3.10 + M486 §8 更新 + checkpoint 只读前向分析；0 训练/0 采集/不启动应用）

> 日期：2026-12-25（今日训练 5 次/60.38 分钟，上限 600；采集 6、cap null；本步 **0 训练、0 采集**，只读文档+只读推理诊断；墙钟 ≤15 分钟；距 last_run 4.6 分钟 <20 分钟，按防抖动仅只读小工作）
> 背景：M578 `Phase1SpatialNet`（33.9M 孪生共享主干+展平坐标头）训练塌缩：loss ep20 后恒 5.95745，GIMP 留出视觉 2.85 px/键 13.54（=zero）/≤1 键 0/20/clamp MAE 11.4（=zero）；训练应用亦差。本步收口并只读诊断塌缩根因：加载 `policy_phase1_spatial_m578.pt`（audit_env torch，0 训练/不写 checkpoint），对 10 个训练样本（跨 3 应用/多 seed）+ 10 个 GIMP 留出任务做前向（CPU/GPU inference only），记录：`x_cur/x_tgt` sigmoid 坐标、pre-sigmoid logits、|x_tgt−x_cur|、d_pred×100、输出统计（是否两帧趋同/恒定）与特征范数（cur/tgt 特征），检验假设：共享头导致两帧坐标输出坍缩相等、sigmoid 饱和/初始化对称；输出 `results/computer_use/m579_spatial_collapse_diagnosis.json` + `M579_RESULTS.md`；同步更新 `M5_REAL_GUI_REPORT.md` §6.3.10（M574 vs M578 对照表 + 塌缩证据 + 负结果结论）、`M486_CLAIM_GAP_ANALYSIS.md` §8（空间架构尝试失败/修复条件：非共享空间头或显式帧差分特征）、changelog v3.24、GOAL v2.97；**判定 579-ok = 文档更新 + 诊断 JSON + check_status_numbers 通过**；0 训练/0 采集。
> `moves:` H' Phase-2 M578 收口 + 空间架构塌缩根因只读诊断。
> `expected_delta:` 报告 §6.3.10 + M486 §8 更新 + m579 诊断 JSON（x/logits/差值/特征统计 + 坍缩确认）+ changelog v3.24 + GOAL v2.97 + M579_RESULTS.md；**判定 579-ok**；0 训练/0 采集/0 应用启动。
> `stop_rule:` 只读文档/推理（0 训练、0 采集、不启动应用；仅用既有 checkpoint/PNG）；不改既有结果 JSON；≤15 分钟；诊断脚本仅前向不反传/不更新参数/不保存模型。

## 1. 判定（锁定）
- **579-ok**：文档更新 + 诊断 JSON + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读诊断；0 训练/0 采集；不宣称 H' 或任意界面已解。
