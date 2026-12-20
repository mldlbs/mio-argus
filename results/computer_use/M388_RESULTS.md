# M388 结果：Sprint 3D 转移一致性审计 **audit-ok / signal-partial**——28 动作转移符号一致率 **100%**、Pearson r 0.913、delta MAE 4.62 单位；27 no-op 预测 Δ 全部为 0

> 日期：2026-12-20　预注册：`M388_PREREG.md`（audit-ok = 门禁全过且指标产出；signal-positive = 符号一致率≥0.70 且 delta MAE≤3.0 且 no-op |Δ|≤1 占比≥0.80；signal-partial = 符号一致率≥0.50 或 delta MAE≤6.0 或 no-op≥0.50）
> 成本：**0 训练、0 采集**（离线只读）；审计 ~1s；今日训练预算 **12.0/600 分钟**、采集 **7（无上限）**。

---

## 1. 结果（M386 闭环数据 55 对 pre/post：28 动作步 + 27 no-op；110 张 392×248 PNG；模型 M385 single-head `PixelPolicyInkscapeXOnly` 127,009 参数，x_norm=400；同一 target_x/400 输入分别跑 pre/post）

| 门禁 | 结果 |
|---|---|
| PNG 检查 | 110 张，损坏 0；pre/post 配对完整 |
| 动作 dx | 28/28 全部精确（±2d 误差≤0.01）；标签公式不匹配 0 |
| no-op dx | 27/27 dx=0；no-op pre/post 像素平均绝对差 **0.0**（完全同帧） |
| **verdict** | **audit-ok** |

| 动作转移指标（n=28） | 值 |
|---|---:|
| pred_x_pre vs x_before MAE（SVG 单位） | 6.5247 |
| pred_x_post vs x_after MAE | 6.1725 |
| `pred_delta` vs `dx_actual` delta MAE | **4.6166** |
| 符号一致率 | **1.0000（28/28）** |
| Pearson r（pred_delta vs dx_actual） | **0.9129** |
| 分组 dose≤3（n7） | delta MAE 2.128 / sign 1.0 |
| 分组 dose 4–8（n11） | delta MAE 3.592 / sign 1.0 |
| 分组 dose≥9（n10） | delta MAE 7.486 / sign 1.0 |

| no-op 转移（n=27） | 值 |
|---|---:|
| \|pred_delta\|≤1 占比 | **1.0000（27/27）** |
| 平均 \|pred_delta\| | **0.000** |
| pre/post 像素平均绝对差 | **0.000** |

- **信号判定：`signal-partial`**：方向信号完美（符号 28/28、r 0.913）、no-op 转移 100% 正确（同帧→Δ=0）；但绝对位置估计在 M386 新任务截图上有 ~6.2–6.5 单位偏差（远高于 M385 固定留出 1.3047），导致 delta 幅度 MAE 4.62 单位（>3.0 门槛，大 dose 组 7.49）。说明 M386 新截图/小偏移状态仍存在逐截图视觉泛化偏差；方向/状态变化本身可学。
- 0 训练/0 采集；无 GUI；无用户文件改动。

## 2. 边界

- 离线审计；M386 仅 55 对（28 动作+27 no-op，27 个有效 task）；pre/post 模型误差高，不宣称 live 提升；不重训 Florence。

## 3. 下一步（`M389`：用 M375 v4 + M386 闭环 pre/post 数据联合训练 single-head 策略 v6，固定 M375 留出集 + M386 转移一致性双评测；0 采集）

- 预注册草案（0 采集、1 次训练计 1.0 分钟）：
  - 数据：M375 v4 真实截图 + M384 扩展 near-target 配对（train 479/val 173）**加上** M386 闭环数据（27 选中 task：28 动作步 pre/post + 27 no-op pre/post = 110 张图像，每张标注真实 x（pre=x_before/post=x_after/noop=当前 x）与 task target_x；训练仅用 M386 中 task 全部进入训练池、**不进入固定 M375 留出集**）；配对目标 orig + near offsets（∈[6,214]）；
  - 模型 single-head `PixelPolicyInkscapeXOnly` 127,009 参数；loss 1000·MSE(x/400)；seed 0、lr 3e-4 余弦 400 epochs、batch 32、grad clip 5、GPU；
  - 评测：①固定 M375 留出集 173 对（x MAE、dose exact/hit±1、near_target_exact、no_op_precision/recall）；②M386 全部 55 对 pre/post 转移（pred_x_pre/post MAE、delta MAE、符号一致率、no-op |Δ|≤1 占比）；判据 **3d-ok = 训练完成且两套评测产出**；比较 v6 vs M385/M388：若 M375 x MAE ≤1.3047 或 M386 pre/post x MAE 明显下降且 no-op 保持 1.0 → 采用 v6 进入 live 复测（M390）；否则保留 M385 策略并转向 reset 选中可靠性/第二类别。
- 0 采集；随后 M390 视结果 live 复测（单独报告）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M388：M386 55 对 pre/post 转移一致性审计 audit-ok / signal-partial（28 动作转移符号 28/28=100%、Pearson 0.913、delta MAE 4.6166 单位；pre/post x MAE 6.52/6.17；27 no-op |Δ|≤1 100%、Δ=0、像素差 0）；0 训练/0 采集；下一步 M389 联合 M375+M386 训练 single-head v6 并双评测 |
