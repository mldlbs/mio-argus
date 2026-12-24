# M572 结果：M571 数据规模结果收口 **572-ok**——报告 §6.3.7 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-25（今日训练 2 次/14.78 分钟 cap 600；采集 3 cap null）　预注册：`M572_PREREG.md`（572-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.7：M555/M568（seed60 129 样本）vs M571（合并 253 样本）对照——key-dose exact 0.10→0.20 / hit±1 0.25 / MAE 6.95→3.15；像素位移视觉 MAE 2.643→1.031 px（max 2.421）、键当量 12.549→4.754、clamp exact 0.20→0.15 / hit±1 0.25→0.20 / MAE 7.50→3.80、≤1 键 0.05 不变；训练应用（253 样本）key exact/hit±1/MAE Scribus 0.256/0.872/0.919、Inkscape 0.287/0.977/0.736、Blender 0.788/1.000/0.212；结论：数据规模约 2× 使偏差降约 2.2–2.6×、方向有效，但严格精确率仍低（≤1 键 5%、exact 15–20%）、远低于 M565 18/20；GIMP 留出零训练/零调参；13.7M 非 10⁸/10¹⁰；不宣称 H'。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M571–M572 Option A 数据规模状态/下一步（更多 seed 扩数据与/或学习策略+通用反馈混合闭环）。
- `GOAL_MILESTONES.md` v2.90；报告 changelog v3.17；判定 **572-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步（`M573`：Option A 数据规模第二阶段——seed62 新任务 20 个/应用 × 3 训练应用 Scribus/Inkscape/Blender；0 训练；约 30 分钟 live 采集）

- 预注册草案：复用参数化采集脚本（由 M570 脚本生成 seed62 版本：SEED=62、新输出 `results/computer_use/m573_{scribus,inkscape,blender}_seed62_collection.json`、数据目录 `*_seed62`、scratch `m573_*`；不改 seed60/61 数据、GIMP 留出不动）；开跑前桌面会话探测 + 无残留进程 + QGIS canonical；record valid/20、新样本数、冻结 M550 检测器校验、重复（排除 intentional noop==post 与 pre==undo）、秒数、残留/QGIS；**判定 573-collect-ok = 3 应用各 20/20 valid + JSON + 无残留 + QGIS ok；否则 partial 如实记录**；0 训练；随后 M574 用合并 seed60+61+62（~377 样本）重训两表示检验趋势是否延续（误差继续降至 ~2 键内/更高精确率？）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M572：M571 收口 **572-ok**（报告 §6.3.7 + M486 §8 + GOAL v2.90 + changelog v3.17；只读；0 训练/0 采集） |
