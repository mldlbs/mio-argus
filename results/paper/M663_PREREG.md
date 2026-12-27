# M663 预注册（M662 收口 + 预训练视觉塔微调窗口计划——报告 §6.3.35 + M486 §8 更新；只读文档；0 训练/0 采集）

> 日期：2026-12-27（今日训练 4/3 用户授权覆盖；采集 0 cap null；本步 **0 训练、0 采集**，只读文档；墙钟 ≤10 分钟；距 last_run 28 分钟）
> 背景：M662 小模型学习型探测/机制自适应策略合成验收失败（base fixed/LS 100%/100% vs learned 69.2%；holdout fixed 59.4%/LS 48.2%/learned 59.2%、总键 32.7、gain 误差中位 0.526），按预注册未跑 GIMP live，学习型探测路线停止；保留 M660 非学习 template_match+LS live 19/20=0.95 为最好结果，学习策略最佳仍 five_12345 live 37/60=0.617。需收口并设剩余学习方向（预训练视觉塔微调）窗口门控计划。
> - 只读更新 `M5_REAL_GUI_REPORT.md` §6.3.35（M662 表：训练/评估、base/holdout × fixed/LS/learned、验收失败决定）+ `M486_CLAIM_GAP_ANALYSIS.md` §8（学习路线总账：端到端 five_12345 0.617、M659 合成紧凑对齐网络失败、M662 学习型探测失败；非学习 M660 template_match+LS 19/20=0.95 最好；剩余学习方向仅预训练视觉塔微调（Florence DaViT 90M <10⁸）+轻量空间/相关性头，或大模型教师/新任务族；预注册 M664：仅本地 00:00–07:00 窗口或新授权执行；数据=合成 base 5000 + 训练域 387/521（绝不 GIMP）；冻结/微调 Florence DaViT 视觉塔 90M + 轻量相关性/空间头预测 d_norm（翻转等变增强+TTA）；评估 synth holdout 与 GIMP seed60/61/62 离线；验收 synth holdout ≤0.25 px 且 GIMP ≤0.15 px/≤1 键 ≥0.70；未达则停止预训练微调路线并记录边界）+ changelog v3.108；GOAL v3.81；`M663_RESULTS.md`；**判定 663-ok = 文档更新 + check_status_numbers 通过**；0 训练/0 采集。
> `moves:` H' 收口：M662 学习型探测负结果文档化 + 剩余学习方向窗口门控微调计划（只读文档）。
> `expected_delta:` 报告 §6.3.35 + M486 §8 更新 + changelog v3.108 + GOAL v3.81 + M663_RESULTS.md；check_status_numbers 通过；判定 663-ok；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **663-ok**：文档更新 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档；0 训练/0 采集；不宣称 H' 或任意界面已解。
