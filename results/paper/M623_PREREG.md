# M623 预注册（GIMP seed61 全新评估专用留出集采集：20 任务 eval-only、不参与训练/调参；1 次采集 ~19 分钟、0 训练）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 0→1、cap null；本步 **0 训练、1 次采集**；墙钟 ≤45 分钟）
> 背景：M621 在 GIMP seed60 上 post-hoc five 12345 TTA 0.280 px/≤1 键 0.50 明显优于预注册主配置 six 012345（0.355 px/≤1 键 0.30），存在 seed60 选模型/winner's-curse 争议；为得到独立可复现的冻结评估，M623 采集**新的 GIMP seed61 评估专用 20 任务**（仅评估用途，绝不进入训练/调参，不改 seed60 数据/既有结果），随后 M624 在其上冻结评估各预注册配置（triple/five/six 等）。
> - `experiments/computer_use/m623_gimp_seed61_eval_collect.py`：参数化自 m551（SEED=61、N_TASKS=20、新 OUT `results/computer_use/m623_gimp_seed61_eval_collection.json`、数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/gimp_v1_seed61_eval`、scratch `m623_xcf`/`m623_read_*.py`；同 M551 Task A 协议：fresh XCF 生成、setup_gimp、pre/target_template/stepXX_post/noop_01/undo、冻结 M550 检测器校验（tol 0.004）、undo/noop 去重与错配 FP/FNR 统计；**仅评估用途**；不改 m551 seed60 数据与结果）；采前桌面探测 OK、无残留、QGIS canonical ok。
> - 记录 valid/20、帧数/重复、M550 检测器 tol 0.004 匹配率、noop/undo 差、wrong-appearance FP/FNR、秒数、残留 pid、QGIS canonical；**判定 623-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok（否则 partial 如实记录）**；0 训练。
> `moves:` H' 评估完整性：采集 GIMP seed61 全新评估专用留出 20 任务，消除 seed60 选模型争议（0 训练）。
> `expected_delta:` m623 seed61 eval collection JSON + M623_RESULTS.md：valid 20/20、检测器匹配、秒数、环境核验；GOAL v3.41；changelog v3.68；判定 623-collect-ok；0 训练。
> `stop_rule:` ≤45 分钟 live；0 训练；仅 gimp_v1_seed61_eval 目录；不改 seed60 数据/既有结果；仅清理自有 GIMP pid；恢复/核验 QGIS canonical；中断保存部分 JSON；桌面需可用；GIMP seed61 仅评估（绝不训练）。

## 1. 判定（锁定）
- **623-collect-ok**：20/20 valid + JSON/MD + 无残留 + QGIS canonical ok；
- **partial**：15–19 valid；**fail**：<15 valid 或无法执行。

## 2. 边界
- GIMP seed61 仅评估留出（绝不训练/调参）；不宣称 H' 或任意界面已解。
