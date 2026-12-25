# M584 预注册（外观多样性试点 live 采集：Inkscape seed63 20 任务 × 5 色；1 次采集会话 ~10 分钟；0 训练）

> 日期：2026-12-25（今日训练 6 次/72.62 分钟，上限 600；采集 6、cap null；本步 **0 训练**，1 次 live 采集；墙钟 ≤30 分钟）
> 背景：M582 路线 B 外观多样性唯一离线可行；M583 已准备并验证 `experiments/computer_use/m583_inkscape_colordiverse_collect.py`（SEED=63、20 任务、5 色板 #d33a3a/#3366cc/#2e8b57/#e07b00/#8e44ad 按 (task-1)%5、灰干扰圆 #808080、色相无关检测器 `central_saturated_component`；315 既有帧等价 max diff 0.0；5 色合成通过；dry-run 20 任务每色 4）。本步 live 采集：
> - 运行 `m583_inkscape_colordiverse_collect.py`（新输出 `results/computer_use/m583_inkscape_colordiverse_collection.json`；数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/inkscape_v7_colordiverse_seed63`；scratch `m583_colordiverse_svg`）；**不改既有 seed60/61/62 数据或 GIMP 留出**；Task A 协议同前（pre/target_template/stepXX_post/noop_01/undo；viewport calibration 使用色相无关饱和目标面积，每任务颜色与目标模板一致）；
> - 采前已确认桌面会话 OK、无残留应用进程、QGIS canonical ok；采集时仅清理自有 Inkscape pid；
> - 记录 valid/20、每色任务数（期望 4×5）、帧数/重复（排除 intentional noop==post）、冻结 M550 检测器 tol 0.004 匹配率（整体与按颜色分组）、秒数、残留 pid、QGIS canonical；
> - **判定 584-collect-ok = 20/20 valid + JSON 保存 + 无残留 + QGIS canonical ok；否则 partial 如实记录**；0 训练；随后 M585 分析并按预注册决定是否合并/训练评估颜色多样性对 GIMP 留出泛化的影响。
> `moves:` H' 路线 B 外观多样性：Inkscape seed63 5 色 20 任务 live 采集（0 训练）。
> `expected_delta:` m583 颜色多样性采集 JSON + M584_RESULTS.md：valid 20/20、每色 4、检测器 tol 内率、秒数、环境核验；GOAL v3.02；changelog v3.29；判定 584-collect-ok；0 训练。
> `stop_rule:` ≤30 分钟 live；0 训练；新数据仅 `inkscape_v7_colordiverse_seed63`；不改既有数据/脚本/GIMP 留出；仅终止自有 Inkscape pid；恢复/核验 QGIS canonical；中断保存部分 JSON；若脚本反复失败不无限重试（§5）；桌面不可用中止记录 needs_desktop。

## 1. 判定（锁定）
- **584-collect-ok**：20/20 valid + JSON + 无残留 + QGIS canonical ok；
- **partial**：部分 valid 或环境残留（如实记录）；**fail**：无法采集。

## 2. 边界
- 仅采集（0 训练）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象（颜色扩展试点）；不宣称 H' 或任意界面已解。
