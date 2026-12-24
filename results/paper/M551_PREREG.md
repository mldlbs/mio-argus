# M551 预注册（H' Phase-1：GIMP v1 留出应用 Task A 采集——20 任务 seed60，5 类帧；仅评估数据；1 采集会话；0 训练）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 3→4，cap null；本步 **0 训练**、1 次采集会话；墙钟 ≤30 分钟）
> 背景：M550 三训练应用（Scribus/Inkscape/Blender）通用检测+共享 tol=0.004 校准完成；本步采 **留出应用 GIMP v1**（整应用不参与训练/检测器/阈值选择；仅生成评估数据）：20 任务 seed60 与 m544 dry-run 同生成器（start 24–196、target 12–216、step 1/键，排除既有对）；协议参考 m420/m454：headless GIMP 生成红色对象 XCF，GUI 打开、处理对话框/MoveWindow [120,80,1800,1050]/focus、red 检测、selection verify arrow_move（Right1/Left1，headless 读 x 仅审计），oracle 箭头移动、Ctrl+S、read_offsets；每任务采集 `pre.png`、`target_template.png`（target_x 位置 XCF 截屏）、`stepXX_post.png`、`noop_01.png`、`undo.png`；manifest 含 x 仅审计；通用像素统计用**冻结的**修订检测器（忽略贴边连通块）+ tol=0.004 仅作留出评估记录（**不得用 GIMP 帧调检测器/tol/规则**）。
> `moves:` H' Phase-1：采集 GIMP 留出应用 Task A 评估帧（1 采集会话，0 训练；不用于调参）。
> `expected_delta:` 20 任务 5 类帧 + manifest + 冻结通用评估统计；**判定 551-collect-ok = 20/20 有效 + 5 类帧齐全（允许 noop==final post / pre==undo 有意相同）+ 无坏图/意外 dup + 无残留 pid + QGIS canonical ok**；0 训练；1 采集会话。
> `stop_rule:` ≤30 分钟单次采集；0 训练；仅终止自有 GIMP 进程；数据/临时文件仅 `artifacts/computer_use/m5v/`；保持/核验 QGIS canonical；不重训 Florence；中断保存已完成部分与部分 JSON。

## 1. 判定（锁定）
- **551-collect-ok**：20/20 有效 + 5 类帧齐全 + manifest/评估统计写入 + 无残留 + QGIS canonical ok；
- **partial**：有效 ≥15/20 或小问题；**fail**：<15 或采集失败。

## 2. 边界
- 1 次 GIMP 采集会话（0 训练）；GIMP 为留出应用：仅评估，不参与训练/校准/模型选择；通用统计仅用冻结规则；单模板 Task A。
