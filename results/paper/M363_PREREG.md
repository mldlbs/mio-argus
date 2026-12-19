# M363 预注册：控制变量消融——小架构像素策略 v7（v5 的 127,984 参数 CNN，120 epochs）用全部 11 个真实中心 317 样本训练，留出 E4（0 采集）

> 日期：2026-12-20（今日训练预算 3.0/600 分钟；采集 2/2 已满；本步 **0 采集、训练计 1.0 分钟**）；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：`M362` v6（扩容 655,376 参数 5-conv + GroupNorm，317 样本含 E12，留出 E4）离线 **fail_no_signal**：canonical 极佳 0.0054/1.0，但留出 E4 从 v5 的 0.0614/0.76 退化到 0.1279/0.60。需分离两个变量：**容量过拟合** vs **新增数据（E12 等）**。本步保持 v5 小架构（4 conv 16/32/64/64 + pool(4×4) + FC64 + log 头 + 15 类 dose 头；127,984 参数），仅把训练集扩到全部 11 中心（canonical 42 + E1–E3 75 + E5–E12 200 = 317 样本），留出仅整个 extent E4；epochs 仍 120；无合成增广。
> `moves:` M5-V1 主场景：控制变量判断跨 extent 泛化的瓶颈是容量还是数据；若小架构 + 11 中心明显优于 v5（0.0614/0.76）且接近 live 收敛所需，则继续；否则按 §5 换路（检索/回归混合或等次日采集做 leave-one-extent-out 选配）。
> `expected_delta:` 训练 317 样本、127,984 参数、epochs 120、batch 32、Adam 1e-3、GPU；评测 canonical val 12 步 log MAE/dose、留出 E4 25 组合 log MAE 与 log 头/cls 头 dose hit±2/±1/MAE；**learnable-small = canonical log MAE ≤0.10 且 E4 log MAE ≤0.05 且 E4 log 头 hit±2 ≥0.80（优于 v5 0.0614/0.76，接近 live 收敛所需）；partial = E4 log MAE ≤0.0614 或 hit±2 ≥0.76（与 v5 持平或略好）；fail 其他（尤其退化）**；0 采集、训练 ≤1.0 分钟；保存 `policy_v7.pt`+JSON。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟）；0 采集；仅用 sprint1 + sprint_multi_extent + sprint_multi_extent2 真实数据；固定留出 E4 与 epochs=120、架构不变（不调参）；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与划分
- 训练：canonical 24 tasks/42 步 + E1–E3 15 图×5 targets=75 + E5–E12 40 图×5 targets=200 → **317 样本**（每图 target factors [0.78,0.82,0.88,0.92,0.97]；dose=clamp(round((log_scale−ln(f))/ln(1.00833)),1,15)）。
- 留出：**整个 extent E4**（M357，5 图×5 targets=25 组合；不参与训练/调参）。
- 输入：196×124 RGB + target factor；标签 log_scale 与 15 类 dose。

## 2. 模型与训练
- v5 小架构：Conv(3→16,5,s2,p2)+ReLU → Conv(16→32,3,s2,p1)+ReLU → Conv(32→64,3,s2,p1)+ReLU → Conv(64→64,3,s2,p1)+ReLU → AdaptiveAvgPool(4×4) → flatten+factor → Linear(1025,64)+ReLU → log_head(64→1) + dose_head(64→15)；127,984 参数；seed 0；Adam 1e-3；epochs 120；batch 32；GPU。

## 3. 离线评测
- Canonical val 12 步：log MAE、log 头/cls 头 dose hit±1/±2/MAE。
- 留出 E4（25 组合）：log MAE、log 头/cls 头 dose hit±1/±2/MAE（vs oracle dose）。
- 判定锁定：**learnable-small** = canonical log MAE ≤0.10 且 E4 log MAE ≤0.05 且 E4 log 头 hit±2 ≥0.80；**partial** = E4 log MAE ≤0.0614 或 hit±2 ≥0.76；**fail/no-signal** 其他。

## 4. 边界
- 离线；0 采集；0 live；不宣称跨 extent 已成立；不重训 Florence。
