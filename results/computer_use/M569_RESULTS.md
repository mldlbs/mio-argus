# M569 结果：M568 像素位移策略收口 **569-ok**——报告 §6.3.6 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-24（今日训练 3 次/10.15 分钟，上限 600 分钟；采集 4 cap null）　预注册：`M569_PREREG.md`（569-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.6：M555（key-dose）vs M568（像素位移 `d_c_norm`）对照——同 129 样本/同 13.7M 架构/400ep（3.79 分钟）；GIMP 留出视觉 MAE 2.643 px（max 5.223，≈12.55 键，zero baseline 13.54 键）、≤1 键 1/20=0.05、key MAE 未 clamp 11.818、clamp ±15 exact 0.20/hit±1 0.25/MAE 7.50（M555 0.10/0.25/6.95）；训练应用视觉 MAE Inkscape 0.77/Scribus 2.72/Blender 1.54 px；结论：像素表示跨应用误差同量级但精度不足，表示重构单独未改善 GIMP 留出，瓶颈指向数据规模（选项 A）；GIMP 零训练零调参；13.7M 非 10⁸/10¹⁰；不宣称 H'。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M568–M569 Option B 结论/下一步（选项 A 跨应用数据扩规模，或学习+通用反馈混合方案）。
- `GOAL_MILESTONES.md` v2.87；报告 changelog v3.14；判定 **569-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步（`M570`：选项 A 跨应用数据扩规模第一阶段——seed61 新任务 20 个/应用 × 3 训练应用 Scribus/Inkscape/Blender；0 训练；约 30–40 分钟 live 采集）

- 预注册草案：复用/参数化 M545/M547/M549 Phase-1 采集脚本（SEED=61、N_TASKS=20、新输出目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/{scribus_v1,inkscape_v7,blender_v1}_seed61`，不改既有 seed60 数据）；按既有 Task A 协议采集 5 帧类型（pre/target_template/stepXX_post/noop_01/undo）+ 通用 M550 检测器校验/重复检查（排除 intentional noop==post）；GIMP 留出不动；记录 valid 20/20、帧数、通用检测器可判率、耗时、残留 pid、QGIS canonical；**判定 570-collect-ok = 3 应用各 20/20 valid 且 JSON 保存**；0 训练；随后 M571 用 seed60+seed61 共 258 样本重新训练 M555/或 M568 架构并在 GIMP 留出评估（检验数据规模假设）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M569：M568 收口 **569-ok**（报告 §6.3.6 + M486 §8 + GOAL v2.87 + changelog v3.14；只读；0 训练/0 采集） |
