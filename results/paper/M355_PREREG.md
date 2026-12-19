# M355 预注册：像素策略 v3 离线训练（扩展 zoom-out 尺度增广 k∈[0.68,1.15] + 平移 ±12%）——修复 M354 scale-range OOD

> 日期：2026-12-19（今日训练预算 7.0/600 分钟；采集 2/2 已满；本步 **0 采集、训练计 1.0 分钟**）；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：`M354` v2 在 C/D 偏移+广角 extents live fail 5/10；根因=C/D 初始 log-scale 0.223–0.262 超出训练覆盖（原 5 档 −0.288..−0.051 + M353 增广仅到 ~+0.11），模型外推塌缩 ~0.08 → dose 15 过冲。本步把训练尺度增广扩到 **k∈[0.68,1.15]**（zoom-out k<1 resize+边缘复制填充，log' = log−ln k 最高 ≈+0.335，覆盖 C/D 初始 0.223–0.262）并保留平移 ±12%，0 采集。
> `moves:` M5-V1 像素策略训练：扩展训练 log-scale 覆盖到广角视野，修复 v2 跨 extent 失败（M354 5/10）的尺度外推根因。
> `expected_delta:` v3 参数/训练秒；held-out 真实截图（同 24/6 划分、不增广）log-scale MAE、分类头 hit±2/MAE、log 头 hit±2、代理闭环；**learnable = 主分类头 hit±2 ≥0.70 且 log MAE ≤0.10；partial = hit±2 ≥0.40（主/辅）或 log MAE ≤0.15；fail/no-signal 其他**；0 采集、训练 ≤1.0 分钟；保存 `policy_v3.pt` + JSON。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟）；0 采集；仅 Sprint1 数据；固定 24/6 划分与 epochs=120，不用 held-out 调参；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与增强
- 同 M349/M353 数据与划分：train 24 tasks（42 真步），held-out 6 tasks（12 真步，真实原图不增广）。
- 每训练真步 N_AUG=10 变体：
  - v0：原图（k=1, 平移 0）；
  - v1：纯平移（k=1, dx/dy 随机 ±12%，边缘复制填充）；
  - v2–v9：随机 k~Uniform(0.68,1.15) + 随机平移 dx/dy ±12%；k>1 中心裁剪 1/k 后 resize；k<1 resize k 倍后居中边缘复制填充；log_scale' = log_scale − ln(k)，dose 按 `(log_scale' − ln(factor))/ln(1.00833)` clamp 1–15 重算；平移不改标签。
- 输入 196×124 RGB + target factor；标签 log_scale 与 15 类 dose。

## 2. 模型与训练
- 同量级 CNN（127,984 参数 ≤10^8）：4 conv + pool(4×4) + FC64 + log 回归 + 15 类 dose 头；seed 0；Adam 1e-3；epochs=120；batch=32；GPU；记录秒/参数。

## 3. 离线评测（held-out 真实 12 步/6 tasks）
- log-scale MAE；分类头 hit±1/±2/MAE；log 头 hit±1/±2；代理闭环（cls/log）；
- 判定锁定：**learnable** = 主（分类头）hit±2 ≥0.70 且 log MAE ≤0.10；**partial** = hit±2 ≥0.40（主/辅）或 log MAE ≤0.15；**fail/no-signal** 其他。

## 4. 边界
- 离线增广 zoom-out 为缩小+边缘填充近似（真实广角地图渲染内容不同）；held-out 仍是 canonical 真实截图；未 live 验证；0 采集；下一步 M356 用 v3 在 C/D extents live 复测 10 tasks（对比 v1 6/10、v2 5/10）；若仍弱则次日采集真实多 extent 广角数据。
