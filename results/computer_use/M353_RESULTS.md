# M353 结果：像素策略 v2（平移+尺度增强）离线 **partial（log 头显著提升）**——held-out log MAE **0.00828**、log-head hit±2 **1.0**、代理闭环 **6/6**

> 日期：2026-12-19　预注册：`M353_PREREG.md`（learnable = 主分类头 hit±2 ≥0.70 且 log MAE ≤0.10；partial = hit±2 ≥0.40（主/辅）或 log MAE ≤0.15；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU 7.4s / 总 ~11s）；今日训练预算 **7.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（训练 42 真步×8 增广=336 样本/24 tasks；held-out 6 tasks/12 真实步；127,984 参数；100 epochs）

| 指标 | Train | **Held-out（真实截图）** | v1（M349）held-out |
|---|---:|---:|---:|
| log-scale MAE | 0.00756 | **0.00828** | 0.0221 |
| 分类头 hit±2 / MAE | 0.6905 / — | **0.5833 / 3.417** | 0.5833 / 3.417 |
| log 头推导 hit±2 | **1.0** | **1.0** | 0.6667 |
| 代理闭环 cls / log | 0.458 / — | 1/6 / **6/6** | 1/6 / 5/6 |

- **预注册判定 partial**：主分类头 hit±2 仍 0.5833（<0.70）；但 log 头 held-out MAE 0.0221→**0.00828**、hit±2 0.667→**1.0**、代理闭环 log-head 5/6→**6/6**。
- 下一步 live 闭环用 **log 头**（与 M350/M351/M352 一致）：v2 预期改善偏移+广角 extents（v1 6/10）。
- 保存 `policy_v2.pt` + `m353_pixel_policy_v2.json`；0 采集；训练计数 train 7.0/600、runs 11、capability tracking runs=3。

## 2. 边界

- 离线 held-out 仍为 canonical 真实截图（未直接验证平移/新 extent）；训练增广平移为边缘复制近似；分类头未达标；不宣称跨 extent 已解决——M354 live 用 C/D extents 复测。

## 3. 下一步（`M354`：像素策略 v2 log 头在 C/D 偏移+广角 extents 上 live 像素-only 复测，10 tasks）

- 写 M354 预注册（0 训练/0 采集）：同 M352 协议与两个起始 extent C/D、5 targets（0.78–0.97）×2 extents=10 tasks；加载 `policy_v2.pt`；每 task ≤8 步（截图→196×124→模型 log 头→dose→画布中心 scroll→bridge scale ±3% 评测器）→恢复 canonical；判据 strong ≥8/10 & 10/10 恢复、partial 6–7、fail ≤5；与 v1 6/10（C 2/5、D 4/5）直接对比。
- 若 v2 ≥8/10 strong：跨 extent 泛化在 QGIS 画布任务上成立（像素-only，策略 127,984 参数）；随后 Sprint2 移植到非地图/Electron 应用。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M353：像素策略 v2 平移+尺度增强离线 partial（log 头 held-out MAE 0.00828、hit±2 1.0、代理闭环 6/6；分类头仍 0.5833）；训练 1.0 分钟、0 采集；下一步 M354 live 复测 C/D 偏移+广角 extents |
