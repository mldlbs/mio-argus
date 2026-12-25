# M588 预注册（路线 B 第二阶段 live 采集：Scribus seed63 20 任务 × 5 色；1 次采集会话 ~7 分钟；0 训练）

> 日期：2026-12-25（今日训练 7 次/85.36 分钟，上限 600；采集 7、cap null；本步 **0 训练**，1 次 live 采集；墙钟 ≤30 分钟）
> 背景：M586 路线 B 需三应用全量外观多样性；M587 已准备并验证 `m587_scribus_colordiverse_collect.py`（SEED=63、20 任务、5 色板同 M583；306 既有 Scribus 帧等价 max diff 0.0；5 色合成通过；dry-run 20 任务每色 4）。本步 live 采集：
> - 运行 `m587_scribus_colordiverse_collect.py`（新输出 `results/computer_use/m587_scribus_colordiverse_collection.json`；数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/scribus_v1_colordiverse_seed63`；scratch `m587_colordiverse_sla`）；**不改既有 seed60/61/62 数据或 GIMP 留出**；协议同 M545（pre/target_template/stepXX_post/noop_01/undo；`gen_slas` 每任务颜色与目标模板一致；窗口检测色相无关 `detect_saturated`）；
> - 采前已确认桌面会话 OK、无残留应用进程、QGIS canonical ok；采集仅清理自有 Scribus pid；
> - 记录 valid/20、每色任务数（期望 4×5）、帧数/重复（排除 intentional noop==post）、冻结 M550 检测器 tol 0.004 匹配率（整体/按色）、秒数、残留 pid、QGIS canonical；
> - **判定 588-collect-ok = 20/20 valid + JSON 保存 + 无残留 + QGIS canonical ok；否则 partial 如实记录**；0 训练；随后 M589 Blender 颜色多样性准备或合并训练评估。
> `moves:` H' 路线 B 外观多样性：Scribus seed63 5 色 20 任务 live 采集（0 训练）。
> `expected_delta:` m587 Scribus 颜色多样性采集 JSON + M588_RESULTS.md：valid/20、每色 4、检测器 tol 内率、秒数、环境核验；GOAL v3.06；changelog v3.33；判定 588-collect-ok；0 训练。
> `stop_rule:` ≤30 分钟 live；0 训练；新数据仅 `scribus_v1_colordiverse_seed63`；不改既有数据/脚本/GIMP 留出；仅终止自有 Scribus pid；恢复/核验 QGIS canonical；中断保存部分 JSON；不无限重试；桌面不可用中止记录 needs_desktop。

## 1. 判定（锁定）
- **588-collect-ok**：20/20 valid + JSON + 无残留 + QGIS canonical ok；
- **partial**：部分 valid 或环境残留（如实记录）；**fail**：无法采集。

## 2. 边界
- 仅采集（0 训练）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象（颜色扩展试点）；不宣称 H' 或任意界面已解。
