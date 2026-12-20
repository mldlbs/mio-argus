# M389 结果：single-head v6 联合训练 **3d-ok / adopted_v6**——固定 M375 留出 x MAE **0.4061**（v5 1.3047）、near_target_exact **0.90**、no_op_precision 0.90；M386 转移（训练内）delta MAE 0.0406、符号 100%

> 日期：2026-12-20　预注册：`M389_PREREG.md`（3d-ok = 训练完成且固定 M375 留出 + M386 转移双评测完整产出；adopted_v6 = M375 x MAE ≤1.3047 或 M386 pre/post x MAE <6.1725×0.85 且 no-op |Δ|≤1 占比≥1.0）
> 成本：**0 采集、训练 1 次计 2.8 训练分钟**（GPU 165.03s / 总 ~171s）；今日训练预算 **14.8/600 分钟**、采集 **7（无上限）**。

---

## 1. 数据与训练（M375 v4 真实截图+扩展 near-target 配对 train 479；**M386 闭环 110 张 pre/post 真实图像**按 task target_x 配 orig+near offsets → 795 对；总训练 **1274 对**；固定留出仍为 M375 v4 task%5==0 173 对；无合成图像）

- 模型 `PixelPolicyInkscapeXOnly` **127,009 参数**；loss 1000·MSE(x/400)；seed 0、Adam lr 3e-4 余弦 400 epochs、batch 32、grad clip 5、GPU；训练 loss 23.46 → 0.00002；train 165.03s。
- 保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_single_head_v6_m389.pt` + `m389_single_head_v6_joint.json`。

## 2. 评测 ① 固定 M375 留出集（173 对 / 10 独立截图 / 6 tasks，未参与训练）

| 指标 | M385 single-head v5 | **M389 single-head v6** |
|---|---:|---:|
| x MAE（SVG 单位） | 1.3047 | **0.4061** |
| dose exact | 0.6243 | **0.9249** |
| dose hit±1 | 0.9249 | **1.0000** |
| **near_target_exact** | 0.5000 | **0.9000** |
| **no_op_precision / recall** | 0.5000 / 0.5000 | **0.9000 / 0.9000** |

（v6 逐 task/逐截图/距离分桶明细在 JSON `m375_holdout.per_task/per_screenshot/distance_bins`；near 与 no-op 从 0.5 提升到 0.9。）

## 3. 评测 ② M386 55 对 pre/post 转移（**训练内 in-sample**，仅作拟合/转移一致性检查）

| 指标 | M388（v5 模型） | **M389 v6（in-sample）** |
|---|---:|---:|
| pred_x_pre / post MAE（单位） | 6.5247 / 6.1725 | **0.0685 / 0.0476** |
| delta MAE | 4.6166 | **0.0406** |
| 符号一致率 | 1.0000 | **1.0000** |
| Pearson r | 0.9129 | **1.0000** |
| no-op \|Δ\|≤1 占比 / 平均\|Δ\| | 1.0 / 0.0 | **1.0 / 0.0** |

- 注意：M386 转移图像已并入 v6 训练，故评测②为训练内拟合（不可作为泛化证据）；泛化证据为①固定 M375 留出集（0.4061 / near 0.90 / no-op 0.90）。
- **判定 3d-ok / adopted_v6 = True**（M375 x MAE 0.4061 ≤1.3047）。0 采集；不宣称 live 成功（M390 单独验证）。

## 4. 下一步（`M390`：Sprint 3E 复测 live——v6 策略在 10 新任务 seed 4247；0 训练/0 采集）

- 预注册草案：`policy_single_head_v6_m389.pt`（127,009 参数，x_norm=400）；10 新 tasks seed 4247（排除 manifests v1–v4 + M386 closed-loop + seeds4242–4246 全部已有对）；同 M387 协议（392×248 输入、固定 `5` 视口、强化前台聚焦、中心红域+选中校验、同 dose 公式）；≤8 步、±2.0 容差；记录成功/步数/final err/失败分类（reset selection_failed / pred_x 偏差 / dose=0 死区）；**strong ≥8/10 且 10/10 reset/清理且无残留且 QGIS canonical；partial 6–7；fail ≤5**；0 训练/0 采集（不保存截图）；live 单独报告。
- 若 v6 live strong：更新 GOAL_MILESTONES/M5 report；若 reset 仍偶发失败，考虑修 reset 选中可靠性（如多点重试/窗口准备）后再复测。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M389：single-head v6 联合 M375(479)+M386(795)=1274 对训练 3d-ok/adopted；固定 M375 留出 x MAE 0.4061、dose exact 0.925、hit±1 1.0、near_target_exact 0.90、no_op_precision/recall 0.90（v5 1.3047/0.624/0.5）；M386 转移 in-sample delta MAE 0.0406/符号 1.0/no-op 1.0；训练 165.03s 计 2.8 分钟、0 采集；下一步 M390 live v6 seed4247 |
