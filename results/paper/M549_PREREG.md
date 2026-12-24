# M549 预注册（H' Phase-1：Blender v1 Task A 视觉目标采集——20 任务 seed60，5 类帧；1 采集会话；0 训练）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 2→3，cap null；本步 **0 训练**、1 次采集会话；墙钟 ≤30 分钟）
> 背景：M548 联合校准选定共享 tol=0.004（Scribus/Inkscape 均 20/20 且 FPR ≤5%）；本步采第三个训练应用 Blender v1（GIMP 留出零接触）：20 任务 seed60 与 m544 dry-run 同生成器（start −6..6、target −8..8、step 1/键，排除既有对）；协议参考 m411/m457：headless 生成 .blend（ProbeCube 品红），GUI 打开、MoveWindow [120,80,1800,1050]、focus_fixed、click 空处关 splash、wait_magenta、selection verify G X 1 / G X −1、`move_delta_retry`（G X delta Enter）移动、Ctrl+S、headless read_blend_x 仅审计；每任务采集 `pre.png`、`target_template.png`（target_x 位置 .blend 截屏）、`stepXX_post.png`、`noop_01.png`、`undo.png`；manifest 含 x 仅审计；只像素通用统计（tol=0.004 success/wrong-template FPR/noop/undo diff）；不依赖每应用 oracle 作反馈。
> `moves:` H' Phase-1：采集 Blender Task A 视觉目标/前后/no-op/undo 帧（1 采集会话，0 训练）。
> `expected_delta:` 20 任务 5 类帧 + manifest + 通用像素校准（tol=0.004）；**判定 549-collect-ok = 20/20 有效 + 5 类帧齐全（允许 noop==final post 有意相同）+ 无坏图/意外 dup + 无残留 pid + QGIS canonical ok**；0 训练；1 采集会话。
> `stop_rule:` ≤30 分钟单次采集；0 训练；仅终止自有 Blender 进程；数据/临时文件仅 `artifacts/computer_use/m5v/`；保持/核验 QGIS canonical；不重训 Florence；中断保存已完成部分与部分 JSON。

## 1. 判定（锁定）
- **549-collect-ok**：20/20 有效 + 5 类帧齐全 + manifest/校准写入 + 无残留 + QGIS canonical ok；
- **partial**：有效 ≥15/20 或小问题；**fail**：<15 或采集失败。

## 2. 边界
- 1 次 Blender 采集会话（0 训练）；目标模板只作视觉输入；GIMP 留出零接触；tol=0.004 在 Blender 上复核；单模板 Task A。
