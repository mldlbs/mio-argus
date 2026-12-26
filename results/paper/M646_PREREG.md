# M646 预注册（训练域数据扩增：训练 app Scribus v1 seed63 Phase-1 Task A 采集，20 任务；0 训练、1 采集；~12 分钟）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2→3、cap null 不限；本步 **0 训练、1 采集**；墙钟 ≤45 分钟；距 last_run 29 分钟）
> 背景：M643 加权损失 seed6 训练闸门 blocked_by_budget（今日 3/3）未训练；M644 显示 GIMP 收缩为跨域域偏移；利用允许的**采集无限额度**扩增训练域数据（现 387 样本仅 3 apps × seed60/61/62；目标扩增到 seed63 三训练 app，新增 ~120 样本 → 约 500 样本，提升跨域泛化与后续训练样本量）；GIMP 留出集不动（零训练/零调参）。本步先采 Scribus seed63；随后 M647/M648 采 Inkscape/Blender seed63，待 M643/新训练额度用扩增数据训练。
> - `experiments/computer_use/m646_scribus_seed63_collect.py`（参数化自 m573：SEED=63、N_TASKS=20、新 OUT `results/computer_use/m646_scribus_seed63_collection.json`、数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/scribus_v1_seed63`、scratch `m646_sla`；同 M573 Task A 协议：gen_slas（start/target 模板）、Scribus 启动与 setup、pre/target_template/stepXX_post/noop_01/undo、冻结 M550 检测器校验（tol 0.004）、去重/FP/FNR 统计；**训练域数据**，绝不触碰 GIMP 数据/结果）；采前桌面探测 OK、无残留、QGIS canonical ok。
> - 记录 valid/20、帧数/重复、检测器匹配、noop/undo 差、wrong-appearance FP/FNR、秒数、残留/QGIS；**判定 646-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok（否则 partial 如实记录）**；0 训练。
> `moves:` H' 训练域扩增：Scribus seed63 Phase-1 Task A 采集 20 任务（0 训练、1 采集；GIMP 留出不动）。
> `expected_delta:` m646 scribus seed63 collection JSON + M646_RESULTS.md：valid 20/20、统计、秒数、环境核验；GOAL v3.63；changelog v3.90；判定 646-collect-ok；0 训练。
> `stop_rule:` ≤45 分钟 live；0 训练；仅新数据目录 scribus_v1_seed63；不改 GIMP 数据/既有结果；仅清理自有 Scribus/QGIS pid；恢复/核验 QGIS canonical；中断保存部分 JSON；桌面需可用。

## 1. 判定（锁定）
- **646-collect-ok**：20/20 valid + JSON/MD + 无残留 + QGIS canonical ok；
- **partial**：15–19 valid；**fail**：<15 valid 或无法执行。

## 2. 边界
- 训练域数据采集（Scribus）；GIMP 留出不参与训练/调参；不宣称 H' 已解。
