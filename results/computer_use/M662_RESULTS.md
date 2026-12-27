# M662 结果：小模型学习型探测/机制自适应策略 **662-ok（合成验收失败，未跑 GIMP live）**——tiny MLP <3k 参数（7→32→32→4，输出增益修正+delay/nonlin/boundary 辅助）训练 4000 合成 episodes（200ep 48.4s）；配对 1000 episodes 评估：base fixed/LS 100%/100%，learned **69.2%**（学到的修正引入噪声劣化）；holdout fixed 59.4%、LS 48.2%、learned **59.2%**（总键 32.7 略优于 fixed 35.0 但成功率未超 fixed，且 gain 误差中位 0.526 差）→ 未达“holdout 成功率 ≥max+0.02 或等成功率且少 1 键”判据；按预注册不跑 GIMP live，记录负结果并停止学习型探测路线（保留 M660 传统 template_match 19/20=0.95 非学习基线）

> 日期：2026-12-27（M661 计划；小模型 <1M 参数、无像素端到端、非 80M、无 RL、0 采集；GIMP 未训练/未调参）　预注册：`M662_PREREG.md`（662-ok = Part A 完成 + 按判据决定是否 Part B + JSON/MD + check_status_numbers）
> 成本：**0 采集、0 H' 正式训练**；tiny MLP 合成训练 48.4s（CPU/GPU 小模型）；总 50.2s；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/m662_probe_policy.pt`（gitignored）。

## 1. Part A 结果（`experiments/computer_use/m662_learned_probe_policy.py` → `results/computer_use/m662_learned_probe_policy.json`）

- 训练：M658 合成动力学（base 线性 + holdout 非线性 p 0.7–1.5/边界/延迟/缩放）4000 episodes（各半）；固定两探针协议 k=5、k=10；特征 7 维（d0、δ1、δ2、d_after、零响应标志×2、δ2/(2δ1)）；标签 log(g_true/g_ls)（±0.7）+ delay/nonlin/boundary 标志；ProbePolicy MLP 7→32→32→4，params <3k，Adam 1e-3，200 epochs，loss 0.317→0.044。
- 配对评估（每类 1000 episodes，固定 episodes 集）：

| 配置（synthetic，n=1000） | 固定探测成功率 | LS 在线成功率 | **学习型探测成功率** | 学习型总键均值 | 学习型 gain 误差中位 |
|---|---:|---:|---:|---:|---:|
| base（线性） | 1.000 | 1.000 | **0.692** | 29.11 | 0.0099 |
| holdout（机制留出） | 0.594 | 0.482 | **0.592** | 32.70（fixed 35.01、LS 34.11） | 0.5259 |

- **验收判据**：holdout 成功率 ≥ max(fixed,LS)+0.02（0.594+0.02=0.614）或成功率 ≥max 且总键 ≤min−1（≤33.01）：learned holdout 0.592 < 0.594 → **未通过**。
- **诚实结论**：
  1. 学习型增益修正 MLP 在 base 上反而把 100% 劣化到 69.2%（小模型修正噪声 + 两探针 k=5/10 的估计方差），holdout 上 59.2% 仅与 fixed 59.4% 持平、优于 LS 48.2%，但 gain 误差中位 0.526 明显差于固定/简单 LS——学习没有提供超越简单固定探测的机制自适应价值；
  2. 按预注册判据未通过 → **不跑 Part B GIMP live**（不拿学习模型替换 M660 被验证的 template_match+LS 0.95 控制器）；学习型探测路线在目前合成机制模型下记录为负结果并停止（不调参/不加网络/不做 RL/蒸馏）；
  3. M660 非学习基线仍为 GIMP live 最好结果 19/20=0.95（task14 视觉离群+red_not_detected）；学习策略最佳记录仍 five_12345 live 37/60=0.617；0 采集；GIMP 留出零训练/零调参；不宣称 H' 已解。

## 2. 下一步（`M663`：M662 收口 + 学习路线最终边界/窗口门控预训练微调计划——只读文档/待窗口；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.3.35（M662 表 + 学习型探测负结果 + 不跑 GIMP live 决定）+ `M486_CLAIM_GAP_ANALYSIS.md` §8（学习路线边界：端到端小模型 M659、合成对齐、学习型探测 M662 均未超越传统 template_match+LS 0.95；剩余学习方向仅预训练视觉塔微调（Florence DaViT 90M <10⁸，M658/M659 窗口门控计划）或大模型教师/新任务族；预注册 M663 窗口门控：微调 Florence-2-base DaViT 视觉塔 90M + 轻量相关性/空间头在合成 5000 + 训练域 387/521 上训练，GIMP 留出离线评估，验收合成 holdout ≤0.25px 且 GIMP ≤0.15px/≤1 键 ≥0.70；仅 00:00–07:00 窗口或新授权执行；否则保持待命记录边界）+ changelog v3.107；GOAL v3.80；`M663_RESULTS.md`；判定 663-ok = 文档更新 + check_status_numbers 通过；0 训练/0 采集。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-27 | v1.0 | M662：小模型学习型探测/机制自适应策略 **662-ok（合成验收失败）**（<3k 参数 MLP、4000 episodes 训练 48.4s；base fixed/LS 100%/100% vs learned 69.2%；holdout fixed 59.4%/LS 48.2%/learned 59.2% 总键 32.7、gain 误差 0.526；未达判据 → 不跑 GIMP live，停止学习型探测路线；保留 M660 19/20=0.95；0 采集） |
