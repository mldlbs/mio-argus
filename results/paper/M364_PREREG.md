# M364 预注册：高分辨率像素策略 v8——输入 392×248 RGB（4× 像素），v5 同款 10 中心 292 样本（排除 E12），留出 E4（0 采集）

> 日期：2026-12-20（今日训练预算 4.0/600 分钟；采集 2/2 已满；本步 **0 采集、训练计 1.0 分钟**）；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：`M363` 证明 E12 极端中心数据污染回归（v7 E4 0.3814；v6 0.1279），v5（10 中心 292 样本、196×124）仍是最佳留出 E4（log MAE 0.0614、hit±2 0.76），但 M361 live 仅 6/10——精度不足以多步收敛（需 ≤~0.02）。本步换路：**提高输入分辨率到 392×248**（1956×1241 画布仅缩 5× 而非 10×，保留更多地图尺度线索），其余完全对照 v5（10 中心、292 样本、排除 E12、127,984 参数同架构、epochs 120、seed 0、无合成增广）。
> `moves:` M5-V1 主场景：提升像素尺度估计精度（v5 E4 log MAE 0.0614 → 目标 ≤0.03/hit 0.90）以打通 live 多步闭环。
> `expected_delta:` 训练样本：canonical 24 tasks/42 步 + E1–E3 15 图×5 targets=75 + E5–E11 35 图×5 targets=175 = **292 样本**（排除 E12）；留出 **E4**（5 图×5=25 组合）；输入 **392×248 RGB** + target factor；模型同 v5 小架构（4 conv 16-32-64-64 + AdaptiveAvgPool(4×4) + FC64 + log 回归 + 15 类 dose 头；127,984 参数）；epochs 120、batch 32、Adam 1e-3、GPU；指标：canonical val log MAE/dose、E4 log MAE、E4 log 头/cls 头 dose hit±2/±1/MAE；**learnable = canonical log MAE ≤0.10 且 E4 log MAE ≤0.03 且 E4 log 头 hit±2 ≥0.90；partial = E4 log MAE ≤0.0614 或 hit±2 ≥0.76；fail 其他**；0 采集；保存 `policy_v8.pt`+JSON。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟）；0 采集；仅用 sprint1 + sprint_multi_extent + sprint_multi_extent2 真实数据（排除 E12）；固定留出 E4、epochs=120、同架构（除输入分辨率外不调参）；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与划分
- Canonical：sprint1 54 步；train 24 tasks/42 步（task_idx%5!=0），val 6 tasks/12 步。
- Multi-extent：M357 E1–E3（15 图）+ M359 E5–E11（35 图，**排除 E12**）= 50 图×5 target factors=250 样本；加 canonical 42 = **292 样本**；
- 留出 **E4**（M357，5 图×5 targets=25 组合，不训练/不调参）。

## 2. 模型与训练
- 同 v5：Conv(3→16,5,s2,p2)+ReLU → Conv(16→32,3,s2,p1)+ReLU → Conv(32→64,3,s2,p1)+ReLU → Conv(64→64,3,s2,p1)+ReLU → AdaptiveAvgPool(4×4) → flatten+factor → Linear(1025,64)+ReLU → log_head+15 类 dose 头；127,984 参数；**IMG_W=392, IMG_H=248**；seed 0；Adam 1e-3；epochs 120；batch 32；GPU。

## 3. 离线评测
- Canonical val 12 步：log MAE、log 头/cls 头 dose hit±1/±2/MAE（vs 原动作）；
- 留出 E4 25 组合：log MAE、log 头/cls 头 dose hit±1/±2/MAE（vs oracle dose）；
- 判定锁定：**learnable** = canonical log MAE ≤0.10 且 E4 log MAE ≤0.03 且 E4 log 头 hit±2 ≥0.90；**partial** = E4 log MAE ≤0.0614 或 hit±2 ≥0.76；**fail/no-signal** 其他。

## 4. 边界
- 离线单留出 extent E4（25 组合），0 采集；不宣称 live 已成功（若 learnable，M365 用 392×248 输入重跑 live E4 评测）；不重训 Florence。
