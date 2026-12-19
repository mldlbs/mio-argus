# M349 预注册：像素策略 v1 离线改进（训练尺度抖动增强 + 15 类 dose 分类头；同一 held-out 划分）

> 日期：2026-12-19（今日训练预算 5.0/600 分钟；采集 2/2 已满；本步 **0 采集、训练计 1.0 分钟**）；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：`M348` 像素策略 v0（127k 参数）held-out log-scale MAE 0.045（有视觉信号）但 dose hit±2 仅 0.333、代理闭环 0/6 → partial；原因推测：训练样本仅 42 步/5 个离散缩放档。本步做离线改进：训练增广（中心裁剪/缩放 k∈[0.85,1.15]，修正 log-scale 标签）；dose 头改为 15 类分类（CE）；同一 held-out 24/6 task 划分与真实截图评测（不调参）。
> `moves:` M5-V1 像素策略训练：在 v0 有 log-scale 信号基础上改进 dose 映射（增广+分类头），目标 held-out dose hit±2 ≥0.70。
> `expected_delta:` v1 参数/训练秒；held-out log-scale MAE、dose（主：分类头 argmax+1；辅：log 头推导）hit±1/±2、MAE、代理闭环；**learnable = held-out 主 dose hit±2 ≥0.70 且 log-scale MAE ≤0.10；partial = hit±2 ≥0.40 或 log-scale MAE ≤0.15；fail/no-signal 其他**；0 采集、训练 ≤1.0 分钟；保存 checkpoint+JSON。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟）；0 采集；仅用 `artifacts/computer_use/m5v/sprint1/` 数据；固定 24/6 task 划分与固定 epochs，不用 held-out 调参；保存结果/检查点；若仍弱记录实际并计划次日采集更多样化数据；不重训 Florence。

## 1. 数据与增广
- 同一数据与划分：train 24 tasks（42 真实步），held-out 每 5 个 task 取 1（6 tasks/12 真实步）。
- 输入：196×124 RGB + target factor。标签：log(scale_before/base_scale)、及由 `dose=clamp(round((log_scale−log(target_factor))/ln(1.00833)),1,15)` 得 15 类 dose（1–15）。
- 训练增广（仅训练集，每真实步生成 6 个变体）：k∈[0.85,1.15] 随机（含 1.0 原图）；k>1 中心裁剪 1/k 后 resize 回 196×124；k<1 先 resize k 倍再居中贴合（边缘复制填充）；log_scale' = log_scale − ln(k)，dose 标签按上式重算；target_factor 不变。每 epoch 随机选变体（或预生成固定变体）。
- held-out 只用真实原图，不增广。

## 2. 模型与训练
- 同量级 CNN（≤10^8 参数，约 0.13M）：4 层 conv + adaptive pool(4×4) + FC64；两头：log-scale 回归（MSE）+ **15 类 dose 分类（CE）**；seed 0；Adam 1e-3；固定 epochs=80；batch 32；GPU；记录墙钟与参数量。

## 3. 离线评测（held-out 真实 12 步/6 tasks）
- log-scale MAE；
- 主 dose = 分类头 argmax+1；辅 dose = log 头公式；两者 hit±1/±2/MAE；
- 代理闭环（用主 dose 分类头按轨迹真实截图顺序模拟，从 base_scale 累乘 1/1.00833^dose，终局 ±3% 判成功；辅用 log 头）；
- 判定锁定：**learnable** = 主 dose hit±2 ≥0.70 且 log MAE ≤0.10；**partial** = hit±2 ≥0.40 或 log MAE ≤0.15；**fail/no-signal** 其他。

## 4. 边界
- 离线 54 样本/单 extent/增广为近似（标签修正按缩放模型）；代理闭环非 live；0 采集；不宣称策略/主场景达成。
