# M568 结果：H' Phase-2 选项 B（尺度不变像素位移表示）**568-ok**——同 129 样本/同 13.7M 双帧架构仅改输出为归一化目标中心位移 `d_c_norm`；GIMP 留出视觉位移 MAE **2.64 px**（≈12.55 键），clamp ±15 key exact **0.20**/hit±1 **0.25**/MAE **7.50**（M555 key-dose：0.10/0.25/6.95）——未优于 M555，表示重构单独不能解决跨应用弱泛化；1 次训练（3.79 分钟）、0 采集

> 日期：2026-12-24（今日训练 2→3 次/6.36→10.15 分钟，上限 600 分钟；采集 4 cap null）　预注册：`M568_PREREG.md`（568-ok = 训练 + GIMP 留出 20 任务评估完成并保存 JSON/MD）
> 成本：**1 次训练（GPU 227.64s = 3.79 分钟，总墙钟 238.2s）**、**0 采集**、不启动应用；训练前 `nightly_audit --fast` crop_fit/label_health PASS。

## 1. 训练与评估（`experiments/computer_use/m568_phase2_pixel_shift_policy.py` → `results/computer_use/m568_phase2_pixel_shift_policy.json`）

- 协议：与 M552/M555 相同 129 样本（Inkscape 44/Scribus 45/Blender 40，GIMP 留出 refs 0，硬断言无 gimp）、同 `Phase1DualFrameNet` **13,699,585 参数**、seed0/Batch16/LR3e-4/400 epochs；**唯一改动 = 输出表示**：目标 `d_c_norm = c_target − c_current`（冻结 M550 边界忽略通用检测器在 current/target_template 帧计算，无人工标签/oracle），y = d_norm×100 MSE；loss 5.980→**0.2895**（末 10 epoch 0.15–0.29）。
- GIMP 留出 20 任务离线评估（px_per_key 用 M565 稳健 k=5 通用探测 0.198–0.261，非 GIMP 调参）：

| 指标 | M555（key-dose 输出） | **M568（像素位移输出）** |
|---|---:|---:|
| GIMP 留出 n | 20 | **20** |
| 视觉位移误差 MAE（图像 px） | — | **2.643 px**（max 5.223） |
| 视觉误差键当量 MAE（/px_per_key_task） | — | **12.55 键**（zero baseline 13.54 键） |
| 视觉 ≤1 键 成功率 | — | **1/20 = 0.05** |
| key MAE 未 clamp | — | **11.82 键** |
| clamp ±15 key exact / hit±1 / MAE | 0.10 / 0.25 / 6.95 | **0.20 / 0.25 / 7.50** |
| zero baseline clamp MAE | 11.4 | 11.4 |

- 训练应用（同口径，px_per_key 用 M561 通用值 Scribus 0.296/Inkscape 1.096/Blender 3.537）：Inkscape 视觉 MAE 0.77 px / 0.70 键 / ≤1 键 0.818 / key MAE clamp 0.614；Blender 1.54 px / 0.435 键 / 0.90 / 0.900；Scribus 2.72 px / 9.18 键 / 0.00 / 7.133（视觉 px 误差与 GIMP 2.64 px 同量级，但 px/key 小使键误差巨大）。精确率：Inkscape 0.614、Blender 0.550、Scribus 0.111。
- **诚实结论**：
  1. 输出改尺度不变像素位移后，模型在**图像像素空间**跨应用误差量级一致（训练 0.77–2.72 px vs GIMP 留出 2.64 px），说明像素位移表示确实比 key-dose 更跨应用可比；但**精度远不足**：GIMP 上 2.64 px ≈12.55 键，仅比 zero baseline 13.54 键好一点，≤1 键仅 1/20；
  2. clamp ±15 口径 exact 4/20（0.20）略高于 M555 2/20（0.10），hit±1 相同 0.25，MAE 7.50 略差于 6.95——**表示重构单独未改善 GIMP 留出总体表现**；预测有明显偏差（正位移任务多预测为负/接近 0，如 task2/12/16/20）；
  3. 与 M565 手工通用视觉伺服 18/20（≤1 键，审计 ≤1 px）差距仍大：**瓶颈在 129 样本的数据规模/跨应用多样性（选项 A）**，而不是仅输出表示；按预注册同一 129 样本协议下不再做额外超参搜索；
  4. 边界：GIMP 留出零训练/零调参；单模板 Task A；学习策略为 10⁷ 参数级（13.7M）非 10⁸/10¹⁰；不宣称 H' 或任意界面已解。

## 2. 下一步（`M569`：M568 结果收口——报告 §6.3.6 + M486 §8 Option B 结论/下一步；只读文档；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.3.6（M555 vs M568 表 + 训练应用明细 + 像素空间结论 + 选项 A 数据规模建议）、`M486_CLAIM_GAP_ANALYSIS.md` §8（Option B 已测：像素表示跨应用误差同量级但精度不足；下一步选项 A 扩跨应用数据/任务多样性或混合 M565 反馈的混合方案）、changelog v3.14、GOAL v2.87、`M569_RESULTS.md`；判定 569-ok = 文档更新且 check_status_numbers 通过；0 训练/0 采集。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M568：H' Phase-2 Option B 像素位移策略 **568-ok**（13.7M 同架构、129 样本、d_c_norm 输出、400ep/3.79min；GIMP 留出视觉 MAE 2.64 px≈12.55 键、≤1 键 1/20、clamp exact 0.20/hit1 0.25/MAE 7.50 vs M555 0.10/0.25/6.95；未优于 M555，瓶颈指向数据规模 A；1 训练 0 采集） |
