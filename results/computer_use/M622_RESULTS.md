# M622 结果：M621 6-seed 集成收口 + 路线 A 结论 **622-ok**——报告 §6.3.21 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次（周六非工作日）、34.46 分钟；采集 0 cap null）　预注册：`M622_PREREG.md`（622-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.21：M621 6-seed 集成表（主配置 six 012345 TTA 视觉 0.355 px/键 1.715/≤1 键 0.30/clamp hit±1 0.65/clamp MAE 1.10 vs five 0.388/1.894/0.35/0.70/1.35；seed5 TTA 0.485 px/≤1 键 0.35；post-hoc five 12345 TTA 0.280 px/1.358/≤1 键 0.50/clamp hit1 0.80/MAE 0.70 最佳但**不可用于选模型/调参**；quad 2345 0.295 px/≤1 键 0.45/MAE 0.90；仍低 M565 18/20=0.90；82.2M 10⁷–10⁸ 内；10¹⁰ 未测）；路线 A 汇总（3→5→6 seed 连续 0.556→0.388→0.355 px，≤1 键 0.40→0.35→0.30；live 单轮 5/20→6/20、两轮 8/20）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M621–M622 结论/下一步：M623 采集**新的 GIMP seed61 评估专用 20 任务**（eval-only、不参与训练/调参）以消除 seed60 选模型/winner's-curse 争议；M624 在新评估集上冻结评估各预注册配置；若仍无改善则记录边界并待预训练骨干/新任务族。
- `GOAL_MILESTONES.md` v3.40；报告 changelog v3.67；判定 **622-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M623`：GIMP seed61 新留出评估集采集——20 任务 eval-only、不参与训练/调参；1 次采集 ~19 分钟；0 训练）

- 预注册草案：基于 m551 Phase-1 GIMP 采集脚本参数化生成 `m623_gimp_seed61_eval_collect.py`（SEED=61、N_TASKS=20、新输出 `m623_gimp_seed61_eval_collection.json`、数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/gimp_v1_seed61_eval`、scratch `m623_*`；同 M551 协议 pre/target_template/stepXX_post/noop_01/undo、fresh XCF generation、setup_gimp、冻结 M550 检测器校验；**仅评估用途，绝不进入训练/调参**；不改 seed60 数据/GIMP 既有结果）；采前桌面探测 + 无残留 + QGIS canonical；记录 valid/20、帧/重复、M550 检测器 tol 0.004 匹配、秒数、残留/QGIS；**判定 623-collect-ok = 20/20 valid + JSON + 无残留 + QGIS canonical ok（否则 partial 如实记录）**；0 训练；随后 M624 在新 GIMP seed61 20 任务上冻结评估 M609 triple / M615 five / M621 six（及预定义 two-pass? offline）离线指标，不据 seed60 调参。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M622：M621 6-seed 集成收口 + 路线 A 结论 **622-ok**（报告 §6.3.21 + M486 §8 + GOAL v3.40 + changelog v3.67；只读；0 训练/0 采集） |
