# M362 预注册：像素策略 v6 离线训练（扩容 CNN + 全部 11 真实训练中心含 E12；仅留出 E4；0 采集）

> 日期：2026-12-20（今日训练预算 2.0/600 分钟；采集 2/2 已满；本步 **0 采集、训练计 1.0 分钟**）；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：`M361` live 评测 v5 在留出 extent E4 起始视野 **partial 6/10**（f0.82/0.92/0.97 各 2/2 成功，f0.78/0.88 各 0/2；10/10 恢复）；成功目标均 3 步、失败 8 步且 err 0.076–0.332。根因：v5 离线 E4 log MAE 0.0614 ≈ 7.4 个 dose 单位，多步累积误差无法收敛到 ±3%。本步扩容模型（约 0.65M 参数，5 conv + GroupNorm）并把 **全部 11 个真实多 extent 中心（含此前留出的 E12）** 纳入训练，只留出 **整个 extent E4** 验证，目标将 E4 log MAE 压到 ≤0.02（log 头 hit±2 ≥0.90），为 M363 live 复测提供精度。
> `moves:` M5-V1 主场景：提高像素策略尺度回归精度以打通 live 多步闭环（v5 E4 log MAE 0.061 → v6 目标 ≤0.02）。
> `expected_delta:` 训练样本：canonical train 24 tasks/42 步 + E1–E3 15 图×5 targets=75 + E5–E12 40 图×5 targets=200 → **317 样本**（只用真实数据、无合成增广）；留出 **E4**（5 图×5 targets=25 组合）；模型 v6：5 层 conv（3→32→64→128→128）+ GroupNorm + ReLU + AdaptiveAvgPool(4×4) + FC128 + log 回归头 + 15 类 dose 头（约 0.65M 参数 ≤2M）；Adam 1e-3 + cosine，epochs 200，batch 32，GPU；指标：canonical val log MAE/dose、E4 log MAE（5 图×25 组合）、E4 log 头/cls 头 dose hit±2/±1/MAE；**strong-offline = canonical log MAE ≤0.10 且 E4 log MAE ≤0.02 且 E4 log 头 hit±2 ≥0.90；partial = E4 log MAE ≤0.05 或 hit±2 ≥0.76（v5 水平）；fail 其他**；0 采集；保存 `policy_v6.pt`+JSON。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟）；0 采集；仅用 sprint1 + sprint_multi_extent + sprint_multi_extent2 真实数据；固定留出 E4 与 epochs=200，不用 held-out 调参；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与划分
- Canonical：sprint1 54 步；train 24 tasks/42 步（task_idx%5!=0），val 6 tasks/12 步（task_idx%5==0）。
- Multi-extent 真实数据：M357 E1–E3（15 图）+ M359 E5–E12（40 图，含 E12）= **55 图**；每图 ×5 target factors [0.78,0.82,0.88,0.92,0.97]（dose=clamp(round((log_scale−ln(f))/ln(1.00833)),1,15)）→ 275 样本；加 canonical 42 = **317 样本**；
- 留出 **E4**（M357，5 图×5=25 组合），训练/调参不使用。

## 2. 模型与训练
- 模型 v6：Conv2d(3,32,5,s2,p2)+GN+ReLU → Conv2d(32,64,3,s2,p1)+GN+ReLU → Conv2d(64,128,3,s2,p1)+GN+ReLU → Conv2d(128,128,3,s2,p1)+GN+ReLU → Conv2d(128,128,3,s2,p1)+GN+ReLU → AdaptiveAvgPool(4×4) → flatten+target factor → Linear(2049,128)+ReLU → log_head Linear(128,1) + dose_head Linear(128,15)；GroupNorm groups=16；seed 0；
- Adam lr=1e-3，CosineAnnealingLR to 1e-4，epochs=200，batch=32，GPU；记录秒/参数量/训练曲线每 40 epoch。

## 3. 离线评测
- Canonical val 12 步：log MAE、log 头/cls 头 dose hit±1/±2/MAE（vs 原动作）；
- 留出 E4：5 图×5 targets=25 组合：log MAE、log 头/cls 头 dose hit±1/±2/MAE（vs oracle dose 由真 log_scale 与 target factor 算）；
- 判定锁定：**strong-offline** = canonical log MAE ≤0.10 且 E4 log MAE ≤0.02 且 E4 log 头 hit±2 ≥0.90；**partial** = E4 log MAE ≤0.05 或 hit±2 ≥0.76；**fail/no-signal** 其他。

## 4. 边界
- 离线留出单 extent E4（25 组合）；0 采集；不宣称 live 已成功（M363 live 10 tasks 复测）；不重训 Florence。
