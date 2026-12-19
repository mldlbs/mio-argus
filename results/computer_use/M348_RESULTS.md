# M348 结果：小像素策略 v0 离线训练 **partial**（127k 参数；held-out log-scale MAE 0.045 有信号，但 dose hit±2 仅 0.333、代理闭环 0/6）

> 日期：2026-12-19　预注册：`M348_PREREG.md`（learnable = held-out dose hit±2 ≥0.70 且 log-scale MAE ≤0.10；partial = hit±2 ≥0.40 或 log-scale MAE ≤0.15；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU RTX 3060 墙钟 5.99s / 总 ~10s）；今日训练预算 **5.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（Sprint1 数据 42 train steps/24 tasks，12 held-out steps/6 tasks；输入 196×124 RGB+target factor；200 epochs，batch 8，Adam 1e-3）

| 指标 | Train (24 tasks,42 步) | **Held-out (6 tasks,12 步)** |
|---|---:|---:|
| log-scale MAE | 0.04673 | **0.04526** |
| dose(log-head→dose) MAE | 3.048 | **2.833** |
| dose hit ±1 / ±2 | 0.333 / 0.333 | **0.333 / 0.333** |
| dose(head) hit ±2 | — | 0.0833 |
| 代理闭环（按轨迹截图顺序模拟） | 0.25 | **0.0 (0/6)** |
| Loss (epoch 1→200) | 0.354→0.0688 | — |

- **预注册判定 partial**：held-out log-scale MAE 0.045 ≤0.15（有视觉缩放信号，相对尺度误差 ~4.5%），但 dose hit±2=0.333（<0.40）且 MAE 2.83；未达 learnable。
- **分析**：log-scale MAE 0.045 对应约 0.045/ln(1.00833)≈5.4 个滚轮单位的误差；因为图像只有 5 个离散缩放档（0.75–0.95）且仅 42 训练步，127k CNN 能粗略回归尺度但不足以稳定映射到 ±2 dose；todo: 尺度分类/直接 dose 分类头、尺度抖动数据增强、更多档位/任务；代理闭环 0/6 说明 v0 还不能 live 闭环。
- 保存：checkpoint `artifacts/computer_use/m5v/sprint1/policy_v0.pt`；结果 `results/computer_use/m348_pixel_policy_v0.json`；0 采集；仅本地数据。
- 训练计数：train_runs_today 9、training 1.0 分钟（评估型之外首次 capability 目标训练 **M5-V1 像素策略 v0**，可记入 `capability_target_tracking` runs=1）。

## 2. 边界

- 离线评测、54 样本/单 extent/5 档缩放；代理闭环不是 live 证据；模型未在 live QGIS 上测试；不宣称策略能力；0 采集。

## 3. 下一步（`M349`：像素策略 v1 离线改进：尺度抖动增强 + dose 分类头/直接回归，held-out 不变）

- 写 M349 预注册（0 采集、训练 ≤1.0 分钟）：
  1. 保持同一 24/6 task 划分与 held-out 真实截图评测（不调 held-out）；
  2. 训练增强：对训练截图随机中心裁剪+resize 缩放 k∈[0.85,1.15]（模拟中间缩放，label log_scale−ln k；target factor 保持对应）/或仅训练增广；held-out 不增广；
  3. 模型 v1：dose 头改为 15 类分类（CE）或 log-scale 回归 + 分类辅助；同一 CNN 或略大（≤10^8）；固定 epochs；
  4. 评测 held-out：hit±2（由分类/回归推导）、log-scale MAE、代理闭环；判据：learnable = hit±2 ≥0.70 且 log-scale MAE ≤0.10；partial = hit±2 ≥0.40；fail 其他；保存 v1 checkpoint/JSON；若仍弱则记录 blocker 并计划次日（采集额度重置）采集更多样化任务数据/调任务。
- 0 采集；训练预算再计 ≤1.0 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M348：小像素策略 v0（127,074 参数）离线训练，held-out log-scale MAE 0.045（有信号）但 dose hit±2 0.333、代理闭环 0/6 → partial；训练 1.0 分钟、0 采集；下一步 M349 v1 增强+分类头 |
