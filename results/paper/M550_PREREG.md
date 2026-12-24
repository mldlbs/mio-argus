# M550 预注册（H' Phase-1 三应用通用检测修订/联合校准——忽略贴边连通块；只读统计/脚本准备；0 训练/0 采集/0 推理/不启动应用）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 3、cap null；本步 **0 训练、0 采集、0 推理**，只读图像统计 + helper 更新/编译/dry-run；墙钟 ≤15 分钟）
> 背景：M549 Blender task5 中最大饱和连通块被右侧贴边 UI 元素抢占（792px vs 方块 775px），通用检测 19/20；M549 还发现同 target_x 重复任务使 all-pairs wrong-template FPR 被高估（distinct-target FPR 0.83%）。本步写只读脚本 `experiments/computer_use/m550_detector_calibration.py`，在 M545 Scribus + M547 Inkscape + M549 Blender 帧上比较两种通用检测器：①基线（最大饱和连通块，M542）；②修订（**忽略接触图像边界的饱和连通块**，若全触边则回退全部；非应用专用 parser）。重算每应用 correct@tol=0.004、所有对/不同 target 对的 wrong-template FPR、noop/undo diff；若修订后三应用均 20/20 且 distinct-target FPR ≤5%，更新 `m544_phase1_collect_prep.py _generic_center/genetic_success` 为修订通用规则（不针对 Blender 写专用逻辑）；如实记录结果；输出 `results/computer_use/m550_detector_calibration.json` + `M550_RESULTS.md`；changelog v2.95；GOAL v2.67；GIMP 留出零接触不参与。
> `moves:` H' Phase-1：三应用通用检测修订/联合校准与 helper 更新（只读/脚本准备）。
> `expected_delta:` m550_detector_calibration.json（基线 vs 修订检测在三应用帧上的 correct/FPR 表）+ helper 更新（若通过）+ 编译/dry-run + M550_RESULTS；changelog v2.95；GOAL v2.67；**判定 550-ok = 三应用校准表与 helper 更新（或如实失败记录）写入且 check_status_numbers 通过**；0 训练/0 采集/0 推理。
> `stop_rule:` 只读图像/JSON 统计 + 脚本编辑/编译/dry-run（不启动应用、0 训练、0 采集、不推理）；GIMP 留出不接触；不改既有结果 JSON；≤15 分钟。

## 1. 判定（锁定）
- **550-ok**：三应用检测校准表 + 修订检测 3×20/20 & distinct-target FPR≤5%（或如实失败）+ helper 更新/编译/dry-run + M550_RESULTS + changelog v2.95 + GOAL v2.67 + check_status_numbers；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读统计/脚本更新；0 训练/0 采集/不启动应用；GIMP 留出零接触；修订规则仅基于图像边界通用约束，不含应用/颜色专用逻辑；适用范围仅当前 392×248 截图协议。
