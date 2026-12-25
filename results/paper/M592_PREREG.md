# M592 预注册（blocking-instrument：Blender 颜色多样性检测器视口裁剪诊断 + 小规模 2 任务试采；0 训练；≤8 分钟 live）

> 日期：2026-12-25（今日训练 7 次/85.36 分钟，上限 600；采集 9、cap null；本步 **0 训练**，2 任务诊断试采（≤8 分钟 live））
> 背景：M590 Blender 颜色多样性采集 0/20 valid 全部 `selection_failed`；target_template 色块可检测但全窗口色相无关检测疑似捕获 Blender UI 饱和小元素/点击聚焦问题。本步最小 blocking-instrument 诊断：
> - 实现 `experiments/computer_use/m592_blender_color_pilot_diag.py`（基于 m589 脚本，**仅诊断**）：将 `detect_saturated/wait_saturated` 限制在窗口中央视口裁剪区（x/y 15%–85%，排除顶部菜单/工具栏/右上 gizmo），并记录每任务等待检测 top-3 饱和组件（area/bbox/center）；仅运行 seed63 **前 2 个任务**（task1 红 #d33a3a start1→5、task2 蓝 #3366cc start−2→−6）；scratch `m592_diag_blends`、数据目录 `blender_v1_colordiverse_seed63_diag2`、输出 `results/computer_use/m592_blender_color_pilot_diag.json`；**不改 M590 结果/既有数据/GIMP 留出**；
> - 记录：2 任务 selection 验证（G X +1/−1 回位）、各帧有效性（target_template/pre/step post/noop/undo）、top 组件日志、秒数、残留 pid、QGIS canonical；
> - **成功判据**：2/2 任务完整有效 → 证明视口裁剪修复可行、后续再预注册全量 20 任务采集；若 0–1/2 valid → 记录 Blender 颜色多样性不可行，暂停/关闭路线 B；
> - 判定 **592-diag-ok = 2 任务执行并保存 JSON/MD（成功/失败如实）**；0 训练；≤8 分钟 live；桌面需可用（已探测 OK、无残留、QGIS ok）。
> `moves:` H' 路线 B blocking-instrument：Blender 颜色多样性检测器视口裁剪诊断 + 2 任务小试采（0 训练）。
> `expected_delta:` m592 诊断 JSON + M592_RESULTS.md：2 任务 selection/帧有效性、top-3 组件日志、耗时/环境；GOAL v3.10；changelog v3.37；判定 592-diag-ok；0 训练；≤8min live。
> `stop_rule:` ≤8 分钟 live 总时长；0 训练；只跑 seed63 tasks 1–2；新目录仅 `m592_diag_blends` / `blender_v1_colordiverse_seed63_diag2`；不改 M590 结果/既有数据/GIMP 留出；仅终止自有 Blender pid；恢复/核验 QGIS canonical；桌面不可用中止；仅 2 任务不循环重试；失败记录边界并关闭 Blender 路线 B。

## 1. 判定（锁定）
- **592-diag-ok**：2 任务执行并保存诊断 JSON/MD（成功/失败如实）；
- **partial**：仅 1 任务执行；**fail**：无法执行。

## 2. 边界
- 诊断/小试采（0 训练）；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。
