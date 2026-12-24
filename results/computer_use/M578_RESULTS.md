# M578 结果：空间坐标感知架构 `Phase1SpatialNet`（孪生共享主干 + 展平坐标头，33.9M 参数）**578-train-ok** 但**训练塌缩负结果**——loss 从 ep1 15.27 降至 ep20 5.957 后 380 epoch 完全停滞；GIMP 留出视觉 MAE **2.85 px**（vs M574 1.01）、键当量 **13.54**（≈zero baseline 13.54）、≤1 键 **0/20**、clamp MAE 11.4（=zero 基线）；1 训练/22.94 分钟、0 采集

> 日期：2026-12-25（预算日 2026-12-25：训练 4→5 次、37.44→60.38 分钟，上限 600；采集 6、cap null）　预注册：`M578_PREREG.md`（578-train-ok = 训练 + checkpoint + GIMP 评估完整 + JSON/MD）
> 成本：**1 次训练（1376.24s = 22.94 分钟；总墙钟 1384.4s = 23.07 分钟）**、**0 采集**、不启动应用；开训前 `nightly_audit --fast` crop_fit/label_health PASS；样本硬断言无 gimp；参数量断言 1e7–1e8（实际 33,948,481）。

## 1. 架构与训练（`experiments/computer_use/m578_phase1_spatial_coord_policy.py` → `results/computer_use/m578_phase1_spatial_coord_policy.json`）

- 架构：`Phase1SpatialNet`（**33,948,481** 参数）：把 `[B,6,248,392]` 拆成 current/target_template 两帧 `3×248×392`，**共享孪生卷积主干**（同原特征层至 768×8×13，**无全局平均池化**），每帧 flatten `768×8×13=79,872 → FC256 → ReLU → FC1 → sigmoid` 得归一化 x 坐标，输出 `(x_tgt − x_cur)×100`（d_c_norm×100）。
- 数据/协议同 M574：387 样本（Scribus 132/Inkscape 135/Blender 120；GIMP 不参与训练）；seed0/Batch16/LR3e-4/400ep/MSE。
- 训练曲线：ep1 loss **15.272** → ep20 **5.957** → ep40/60/…/400 **恒为 5.95745**（**训练完全停滞**）；最终 loss 5.95745；checkpoint `policy_phase1_spatial_m578.pt`（GIMP 预测 `d_pred≈0.0`：两帧 sigmoid 坐标输出趋同，差值坍缩为 0）。

## 2. GIMP 留出 20 任务离线评估（eval-only 不调参；px_per_key 用 M565 稳健探测）

| 指标 | M574（原 13.7M 全局池化像素位移） | **M578 Phase1SpatialNet（33.9M）** | zero 基线 |
|---|---:|---:|---:|
| 视觉位移 MAE / max（px） | 1.015 / 3.509 | **2.849 / 5.243** | — |
| 视觉误差键当量 MAE | 4.766 | **13.544** | 13.544 |
| ≤1 键率 | 0.20（4/20） | **0.00（0/20）** | 0 |
| key MAE 未 clamp | 5.411 | **13.000** | — |
| clamp ±15 exact / hit±1 / MAE | 0.15 / 0.25 / 3.55 | **0.00 / 0.00 / 11.40** | — / — / 11.4 |

- 训练应用（387 样本）：视觉 MAE px / 键当量 MAE / ≤1 键 / clamp MAE — Scribus 2.108 / 7.120 / 0.341 / 6.288；Inkscape 8.226 / 7.505 / 0.393 / 6.193；Blender 6.378 / 1.803 / 0.558 / 1.500。——即使训练应用也远差于 M574（0.398/0.587/0.302 px 等），说明是**优化/架构塌缩**而非泛化问题。
- **诚实结论**：
  1. `Phase1SpatialNet`（共享孪生主干 + 展平坐标头）**训练塌缩**：逐帧 sigmoid 坐标输出无法区分 current/target 两帧特征，差值输出趋同（d_pred≈0），loss 在 ep20 后 380 epoch 停滞 5.95745；
  2. GIMP 留出所有指标等于 zero baseline（视觉 2.85 px、键 13.54、≤1 键 0、clamp MAE 11.4）；训练应用亦差于原架构；
  3. 判定 **578-train-ok**（按预注册仅表训练与评估完成），但结果**不支持**该坐标感知架构改进；参数量 33.9M（10⁷–10⁸ 内）非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解；
  4. 根因待 M579 只读诊断（如：孪生共享头梯度对抗/塌缩为零差值、sigmoid 饱和、BN 统计跨两帧同化）；若修复，可保留空间信息但**不共享坐标头**（如输入通道区分两帧的 union 空间头或两帧显式差分特征）后再评估。

## 3. 下一步（`M579`：M578 收口 + 塌缩根因只读诊断——报告 §6.3.10 + M486 §8 更新 + checkpoint 只读推理分析；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.3.10（M574 vs M578 对照表 + 训练曲线停滞/输出≈0 证据 + 结论：坐标感知孪生共享头训练塌缩、不支持架构改进）+ `M486_CLAIM_GAP_ANALYSIS.md` §8（空间架构尝试失败与修复条件）；并对 `policy_phase1_spatial_m578.pt` 做只读诊断（在若干训练/GIMP 帧上前向，记录 sigmoid x_cur/x_tgt 是否相等、差值分布、特征范数；不训练/不采集/不启动应用）；changelog v3.24；GOAL v2.97；`M579_RESULTS.md`；判定 579-ok = 文档更新 + 诊断 JSON + check_status_numbers 通过；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M578：Phase1SpatialNet 33.9M **578-train-ok** 但训练塌缩（loss ep20 后停滞 5.95745；GIMP 视觉 MAE 2.85 px、键 13.54、≤1 键 0/20、clamp MAE 11.4=zero baseline；训练应用亦差；1 训练/22.94min 0 采集） |
