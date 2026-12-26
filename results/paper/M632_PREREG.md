# M632 预注册（GIMP seed62 全新评估专用留出集采集：20 任务 eval-only、fresh 独立任务规格；1 次采集 ~18 分钟、0 训练）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 1→2、cap null；本步 **0 训练、1 次采集**；墙钟 ≤45 分钟；距 last_run 29 分钟）
> 背景：M630 在独立 seed61 任务规格 live 复现 five_12345 两轮闭环 11/20=0.55（seed60 规格 12/20=0.60，合计 23/40=0.575），仍低于 M565 18/20；今日训练额度已满；M632 采集 **GIMP seed62 评估专用留出 20 任务**（fresh 独立任务规格，eval-only，绝不进入训练/调参，不改 seed60/seed61 数据与既有结果），用于第三套独立留出证据（M633 冻结离线评估 + M634 seed62 规格 live 两轮复现）。
> - `experiments/computer_use/m632_gimp_seed62_eval_collect.py`（参数化自 m623：SEED=62、N_TASKS=20、新 OUT `results/computer_use/m632_gimp_seed62_eval_collection.json`、数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/gimp_v1_seed62_eval`、scratch `m632_xcf`/`m632_read_*.py`；同 M551/M623 Task A 协议：fresh XCF 生成、setup_gimp、pre/target_template/stepXX_post/noop_01/undo、冻结 M550 检测器校验（tol 0.004）、去重与错配 FP/FNR 统计；**仅评估用途**；不改 m551/m623 seed60/61 数据）；采前桌面探测 OK、无残留、QGIS canonical ok。
> - 记录 valid/20、帧数/重复、M550 检测器 tol 0.004 匹配率、noop/undo 差、wrong-appearance FP/FNR、秒数、残留 pid、QGIS canonical；**判定 632-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok（否则 partial 如实记录）**；0 训练。
> `moves:` H' 评估完整性：采集 GIMP seed62 全新评估专用留出 20 任务（第三套独立任务规格、eval-only；0 训练）。
> `expected_delta:` m632 seed62 eval collection JSON + M632_RESULTS.md：valid 20/20、检测器匹配、秒数、环境核验；GOAL v3.50；changelog v3.77；判定 632-collect-ok；0 训练。
> `stop_rule:` ≤45 分钟 live；0 训练；仅 gimp_v1_seed62_eval 目录；不改 seed60/seed61 数据/既有结果；仅清理自有 GIMP pid；恢复/核验 QGIS canonical；中断保存部分 JSON；桌面需可用；GIMP seed62 仅评估（绝不训练）。

## 1. 判定（锁定）
- **632-collect-ok**：20/20 valid + JSON/MD + 无残留 + QGIS canonical ok；
- **partial**：15–19 valid；**fail**：<15 valid 或无法执行。

## 2. 边界
- GIMP seed62 仅评估留出（绝不训练/调参）；不宣称 H' 或任意界面已解。
