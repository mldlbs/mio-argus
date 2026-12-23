# M505 预注册（Scribus 右侧域外修复数据采集——新 seed 55 生成 15 个右侧偏向任务；1 次采集会话；0 训练）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练**、采集 1 次；墙钟 ≤30 分钟）
> 背景：M498 live 扩样 Scribus 18/20（2 失败 start 209/212、过冲 223/332）；M502 离线诊断：既有 collection 46 步分布内 exact 1.0/x_MAE 0.039 pt、近右/past-target 无偏差，失败更像 x>203（现有训练数据 x_max≈203）域外外推；本步按 m404 原协议采集右侧覆盖新数据（start_x 190–232、target 12–236、1.0 pt/键、±15/步、≤8 步），排除既有 `sprint3_scribus_v1` (start,target) 对，写入 `artifacts/computer_use/m5v/sprint4_scribus_right_v1/`（manifest + PNG；SLA 临时/必要时保留）；为 M506 训练修复策略提供数据。
> 脚本：`experiments/computer_use/m505_scribus_right_collection.py`（从 m404 适配：SEED=55、N_TASKS=15、start 190–232、新目录/输出、排除既有对、QGIS canonical extent/scale 核验）。
> `moves:` 主命题 P2 修复：采集 Scribus 右侧（x>203）新数据以检验/修复 M498/M502 的域外外推失败（0 训练）。
> `expected_delta:` 写出 15 个新右侧任务的 `manifest.json` + PNG + `results/computer_use/m505_scribus_right_collection.json` + `M505_RESULTS.md`（有效任务/步数/PNG/dup/dx_bad/残留 pid/QGIS canonical）；**判定 505-collect-ok = n_valid=15/15 且无 dx_bad/bad_png/dup 且残留 pid=0 且 QGIS canonical ok**（若 1–2 任务失败按 partial 如实记录）；0 训练；1 采集会话。
> `stop_rule:` ≤30 分钟单次采集；0 训练；仅终止自有 Scribus pid；临时文件仅 `artifacts/computer_use/m5v/`；保持/核验 QGIS canonical；不重训 Florence；中断则保存已完成部分。

## 1. 判定（锁定）
- **505-collect-ok**：15/15 有效 + dx/PNG/dup 干净 + 无残留 + QGIS canonical ok；
- **partial**：有效 ≥12/15 或小问题；**fail**：<12 或采集失败。

## 2. 边界
- 1 次采集会话（0 训练）；右侧偏向 seed 生成任务（15 个）；仅 Scribus；QGIS 最小化/恢复并核验 canonical；采集后 20 分钟内按防抖动不再训练/采集。
