# M353 预注册：像素策略 v2 离线训练（平移 + 尺度增强；针对 M352 跨 extent partial 6/10）

> 日期：2026-12-19（今日训练预算 6.0/600 分钟；采集 2/2 已满；本步 **0 采集、训练计 1.0 分钟**）；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：`M352` v1 在偏移+广角 extents C/D 上 live partial 6/10（C 2/5、D 4/5；失败 8 步 err 0.0977–0.3878）；训练仅 canonical 单 extent 截图 → 平移/不同地理视野 OOD。本步离线对现有 54 张截图加**平移增强**（随机平移 ±12%）+尺度增强（k∈[0.85,1.15]）训练 v2，0 采集。
> `moves:` M5-V1 像素策略训练：通过平移+尺度增强提升跨 extent 泛化（M352 partial 6/10 → v2 期望改善，随后 M354 live 复测 C/D）。
> `expected_delta:` v2 参数/训练秒；held-out 真实截图（同 24/6 task 划分、不增广）log-scale MAE、dose 分类头 hit±2/MAE、log-head hit±2、代理闭环；**learnable = held-out 主（分类头）hit±2 ≥0.70 且 log MAE ≤0.10；partial = hit±2 ≥0.40（主/辅）或 log MAE ≤0.15；fail/no-signal 其他**；0 采集、训练 ≤1.0 分钟；保存 `policy_v2.pt` + JSON。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟）；0 采集；仅用 Sprint1 目录数据；固定 24/6 task 划分与固定 epochs=100，不用 held-out 调参；保存结果/检查点；若离线/后续 live 仍弱记录实际并计划；不重训 Florence。

## 1. 数据与增强（同 M349 数据/划分；仅训练增广）
- Train 24 tasks（42 真实步）；held-out 每 5 个 task 取 1（6 tasks/12 真实步，真实原图不增广）。
- 训练增广每步 N_AUG=8：变体 0=原图；其余 7 个：
  - 尺度 k ~ Uniform(0.85, 1.15)：k>1 中心裁剪 1/k 后 resize；k<1 resize 缩小后居中边缘复制填充；`log_scale' = log_scale − ln(k)`；dose 按 `(log_scale' − ln(factor))/ln(1.00833)` 重算 clamp 1–15；
  - 平移：在缩放后图上随机平移 dx∈[−0.12W,+0.12W]、dy∈[−0.12H,+0.12H]（边缘复制填充），**log_scale 与 dose 标签不变**（仅空间平移）。
- 输入 196×124 RGB + target factor；标签 log_scale 与 15 类 dose。

## 2. 模型与训练
- 同量级 CNN（127,984 参数，≤10^8）：4 conv + adaptive pool(4×4) + FC64 + log 回归头 + 15 类 dose 分类头；seed 0；Adam 1e-3；epochs=100；batch=32；GPU；记录秒/参数。

## 3. 离线评测（held-out 真实 12 步/6 tasks）
- 同 M349：log-scale MAE；分类头 hit±1/±2/MAE；log 头 hit±1/±2；代理闭环（cls/log）；
- 判定锁定：**learnable** = 主（分类头）hit±2 ≥0.70 且 log MAE ≤0.10；**partial** = hit±2 ≥0.40（主或辅）或 log MAE ≤0.15；**fail/no-signal** 其他。

## 4. 边界
- 仅 54 样本离线增广（平移边缘填充近似；真实新 extent 屏幕内容可能超出 canonical 边缘）；held-out 为 canonical 真实截图；代理闭环非 live；0 采集；不宣称跨 extent 已解决（M354 live 复测）。
