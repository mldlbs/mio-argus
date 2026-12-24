# M571 结果：Option A 数据规模检验 **571-train-ok**——seed60+seed61 合并 **253** 样本同协议重训两表示：GIMP 留出误差约降 2.2–2.6×（key-dose MAE 6.95→**3.15**、exact 0.10→**0.20**；像素位移视觉 MAE 2.64→**1.03 px**、键当量 12.55→**4.75 键**、clamp MAE 7.50→**3.80**），但严格 exact/hit±1/≤1 键仍低（0.15–0.25）；数据规模方向有效但远未达 M565 18/20；2 次训练/14.78 分钟、0 采集

> 日期：2026-12-25（预算日 2026-12-25：训练 2/600 分钟、14.78 分钟；采集 3、cap null）　预注册：`M571_PREREG.md`（571-train-ok = 两策略 400ep 训练 + 两 checkpoint + GIMP 留出 20 任务评估完整 + JSON/MD）
> 成本：**2 次训练（key 442.67s=7.38 min；pix 443.88s=7.40 min；总墙钟 894.0s=14.90 min）**、**0 采集**、不启动应用；开训前 `nightly_audit --fast` crop_fit+label_health PASS；训练数据硬断言无 gimp。

## 1. 训练（`experiments/computer_use/m571_option_a_retrain_seed61.py` → `results/computer_use/m571_option_a_retrain_seed61.json`）

- 数据：3 训练应用 seed60+seed61 全部 valid 任务 pre+post：Scribus 86（39 pre+47 post）/Inkscape 87（40+47）/Blender 80（40+40）= **253** 样本（seed60 129 + seed61 124）；GIMP 留出未参与训练。
- 同 `Phase1DualFrameNet` **13,699,585 参数**、seed0/Batch16/LR3e-4/400 epochs/MSE；key-dose 目标 `clamp(round((target_x−x_cur)/step),±15)/15`，像素位移目标 `d_c_norm×100`（冻结 M550 边界忽略检测器标签）。
- loss：key-dose 最终 **0.002265**；像素位移最终 **0.032878**；checkpoint：`policy_phase1_dualnet_seed61_m571.pt`、`policy_phase1_pixelshift_seed61_m571.pt`。
- 训练应用合并口径：

| 应用 | n | key-dose exact / hit±1 / MAE（键） | 像素位移 视觉 MAE px / 键当量 MAE / ≤1 键 / clamp MAE（键） |
|---|---:|---|---|
| Scribus v1 | 86 | 0.256 / 0.872 / 0.919 | 0.398 px / 1.344 / 0.5465 / 0.884 |
| Inkscape v7 | 87 | 0.287 / 0.977 / 0.736 | 0.698 px / 0.637 / 0.7586 / 0.655 |
| Blender v1 | 80 | 0.788 / 1.000 / 0.212 | 0.506 px / 0.143 / 0.9875 / 0.738 |

## 2. GIMP 留出 20 任务离线评估（eval-only，不调参；px_per_key 用 M565 稳健 k=5 通用探测）

| 指标 | seed60 基线（129 样本） | **M571 合并 253 样本** | 变化 |
|---|---:|---:|---|
| key-dose exact / hit±1 / MAE（clamp ±15） | M555 0.10 / 0.25 / 6.95 | **0.20 / 0.25 / 3.15** | MAE −54.7%（2.2×），exact 2× |
| 像素位移 视觉 MAE px（max） | M568 2.643（5.223） | **1.031（2.421）** | −61.0%（2.56×） |
| 像素位移 键当量 MAE（/M565 px_per_key） | M568 12.549 | **4.754** | −62.1%（2.64×） |
| 像素位移 ≤1 键率 | 0.05 | **0.05** | 不变 |
| 像素位移 key MAE 未 clamp | 11.818 | **5.485** | −53.6% |
| 像素位移 clamp ±15 exact / hit±1 / MAE | 0.20 / 0.25 / 7.50 | **0.15 / 0.20 / 3.80** | MAE −49.3%（1.97×）；exact/hit1 略降（样本小） |
| zero baseline clamp MAE | 11.4 | 11.4 | — |
| M565 手工通用视觉伺服对照 | 18/20 ≤1 键（审计 ≤1 px） | — | 仍远高于学习策略 |

- **诚实结论**：
  1. **数据规模有效**：样本 129→253（~2×）使两表示在留出 GIMP 的 MAE 均降约 2.2–2.6×，训练应用误差亦改善（如 Blender key MAE 1.70→0.21、exact 0.05→0.79）；方向支持选项 A；
  2. **但仍远未解决**：严格精确率低（key-dose exact 0.20/hit±1 0.25；像素位移 ≤1 键 1/20=0.05、clamp exact 0.15/hit±1 0.20），大量 >15 键任务被 ±15 clamp 截断；GIMP 视觉 MAE 1.03 px≈4.75 键仍远大于 1 键；与 M565 18/20 差距显著；
  3. key-dose 与像素位移在 GIMP 键误差上相近（3.15 vs 3.80 clamp MAE；像素视觉空间 1.03 px 量化清晰）；数据规模是主要因子，表示差异次要；下一步可继续扩数据（更多 seed/任务）或采用混合：学习策略输出位移 + M565 通用反馈闭环修正/hit 校验；
  4. 边界：GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；13.7M 非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。

## 3. 下一步（`M572`：M571 结果收口——报告 §6.3.7 + M486 §8 更新 + 选项 A 下一步决策；只读文档；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.3.7（M555/M568 seed60 vs M571 253 样本对照表 + 训练应用表 + 结论：数据规模有效约 2.2–2.6× 但精确率仍低，下一步扩数据/混合通用反馈）、`M486_CLAIM_GAP_ANALYSIS.md` §8（Option A 状态：253 样本结果、趋势与边界；下一步方向：更多 seed 扩数据 或 学习+通用反馈混合）、changelog v3.17、GOAL v2.90、`M572_RESULTS.md`；判定 572-ok = 文档更新且 check_status_numbers 通过；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M571：Option A 数据规模检验 **571-train-ok**（253 样本重训 key-dose 与像素位移，各 400ep/7.4min；GIMP 留出 key MAE 3.15 vs 6.95、exact 0.20；像素视觉 MAE 1.03 px vs 2.64、键 4.75 vs 12.55、clamp MAE 3.80 vs 7.50、≤1 键 0.05；数据规模有效约 2.2–2.6× 但精确率仍低；2 训练 0 采集） |
