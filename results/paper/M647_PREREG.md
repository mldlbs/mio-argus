# M647 预注册（训练域数据扩增：训练 app Inkscape v7 seed63 Phase-1 Task A 采集，20 任务；0 训练、1 采集；~6–10 分钟）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 3→4、cap null 不限；本步 **0 训练、1 采集**；墙钟 ≤45 分钟；距 last_run 21.7 分钟）
> 背景：M643 加权损失 seed6 训练闸门 blocked_by_budget（今日 3/3）未训练；M644 显示 GIMP 收缩为跨域域偏移；利用允许的采集无限额度扩增训练域数据（seed63：Scribus 已完成 M646；本步 Inkscape，下一步 Blender）；GIMP 留出集不动。
> - `experiments/computer_use/m647_inkscape_seed63_collect.py`（已参数化自 m573_inkscape_seed62_collect.py：SEED=63、N_TASKS=20、新 OUT `results/computer_use/m647_inkscape_seed63_collection.json`、数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/inkscape_v7_seed63`、scratch `inkscape_scratch/m647_svg`；同 Phase-1 Task A 协议：task gen、pre/target_template/stepXX_post/noop_01/undo、泛型检测器校验、去重/FP/FNR 统计；**训练域数据**，绝不触碰 GIMP 数据/结果）；采前桌面探测 OK、无残留、QGIS canonical ok。
> - 记录 valid/20、帧数/重复、检测器匹配、noop/undo 差、wrong-template FP/FNR、秒数、残留/QGIS；**判定 647-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok（否则 partial 如实记录）**；0 训练。
> `moves:` H' 训练域扩增：Inkscape v7 seed63 Phase-1 Task A 采集 20 任务（0 训练、1 采集；GIMP 留出不动）。
> `expected_delta:` m647 inkscape seed63 collection JSON + M647_RESULTS.md：valid 20/20、统计、秒数、环境核验；GOAL v3.64；changelog v3.91；判定 647-collect-ok；0 训练。
> `stop_rule:` ≤45 分钟 live；0 训练；仅新数据目录 inkscape_v7_seed63；不改 GIMP 数据/既有结果；仅清理自有 Inkscape/QGIS pid；恢复/核验 QGIS canonical；中断保存部分 JSON；桌面需可用。

## 1. 判定（锁定）
- **647-collect-ok**：20/20 valid + JSON/MD + 无残留 + QGIS canonical ok；
- **partial**：15–19 valid；**fail**：<15 valid 或无法执行。

## 2. 边界
- 训练域数据采集（Inkscape）；GIMP 留出不参与训练/调参；不宣称 H' 已解。
