# M349 结果：像素策略 v1 离线改进 **partial（明显进步）**——held-out log-scale MAE 0.0221；log-head 推导 dose hit±2 **0.667**、代理闭环 **5/6**

> 日期：2026-12-19　预注册：`M349_PREREG.md`（learnable = held-out 分类头 hit±2 ≥0.70 且 log MAE ≤0.10；partial = hit±2 ≥0.40（主/辅）或 log MAE ≤0.15；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU 4.92s / 总 ~8s）；今日训练预算 **6.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（训练 42 真实步×6 增广=252 样本/24 tasks；held-out 6 tasks/12 真实步不增广；127,984 参数；80 epochs）

| 指标 | Train | **Held-out（真实截图）** |
|---|---:|---:|
| log-scale MAE | 0.02343 | **0.02209**（v0 0.04526 → 减半） |
| dose 分类头 hit ±2 / MAE | 0.6905 / — | **0.5833 / 3.417** |
| dose log-head 推导 hit ±2 | 0.6667 | **0.6667**（v0 0.333） |
| 代理闭环（cls / **log-head**） | 0.458 / — | 1/6 / **5/6** |

- **预注册判定 partial**：主（分类头）hit±2=0.5833 <0.70 → 未达 learnable；但 log MAE 0.0221（≤0.10）且 log-head hit±2 0.6667、代理闭环 log-head **5/6**——增广+分类头显著优于 v0（v0 hit±2 0.333/proxy 0/6）。
- 区分：分类头 15 类硬分类在 held-out 上不如 log 回归头推导 dose（cls proxy 1/6 vs log 5/6）；下一步 live 闭环将使用 **log 头预测当前尺度→按剂量-响应当前目标计算 dose**。
- 保存：`artifacts/computer_use/m5v/sprint1/policy_v1.pt`；结果 `m349_pixel_policy_v1.json`；0 采集。
- 训练计数：train_runs_today 10，training 6.0/600 分钟；capability_target_tracking runs=2。

## 2. 边界

- 离线 held-out（6 tasks、12 步、仅 5 个缩放档）+ 增广近似；代理闭环非 live；不宣称成功；0 采集。

## 3. 下一步（`M350`：像素策略 v1 **live 像素-only 闭环评测**，QGIS 画布，0 训练/0 采集）

- 写 M350 预注册：用 `policy_v1.pt`（log 头）在 QGIS pid 7508 画布做 live 像素-only 闭环：任务目标为 **未见 target factor** [0.78,0.82,0.88,0.92,0.97]（基准 scale 318059.2 ±?）×2 trials=10 tasks；每 task：`set_extent` 恢复 canonical 基线（仅评测器）→ 循环 ≤8 步：截图画布（1956×1241→196×124）→ 模型 log 头预测 log_scale → 由 `(pred_log - ln(target))/ln(1.00833)` 取整 clamp [1,15] 得 dose → 鼠标画布中心 roll（需先点击聚焦）→ 评测器用 bridge `canvas.scale` 检查是否在 ±3% 内（bridge 不作为策略输入）；终局 bridge scale 判定成功并 `set_extent` 恢复；**strong ≥8/10 成功且 10/10 恢复；partial 6–7；fail ≤5**；0 训练、0 采集（不保存截图数据；仅结果 JSON）。
- 若 live 成功：Sprint1 像素策略闭环打通（真实非 UIA 应用，像素+数值目标→动作→独立验证）；若失败：记录实际，再改（数据/模型/闭环方式）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M349：像素策略 v1（127,984 参数，增广+分类头）离线 partial——held-out log MAE 0.0221、log-head dose hit±2 0.667、代理闭环 5/6（v0 0.333/0/6）；训练 1.0 分钟、0 采集；下一步 M350 live 像素-only 闭环评测 |
