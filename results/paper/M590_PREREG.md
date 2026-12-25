# M590 预注册（路线 B 第三应用 live 采集：Blender seed63 20 任务 × 5 色；1 次采集会话 ~17 分钟；0 训练）

> 日期：2026-12-25（今日训练 7 次/85.36 分钟，上限 600；采集 8、cap null；本步 **0 训练**，1 次 live 采集；墙钟 ≤45 分钟）
> 背景：M586 路线 B 需三应用全量外观多样性；Inkscape（49 样本）与 Scribus（44 样本）已采；M589 准备并验证 `m589_blender_colordiverse_collect.py`（SEED=63、20 任务、5 色板；300 既有 Blender 帧等价 max diff 0.0；5 色合成通过；dry-run 每色 4）。本步 live 采集：
> - 运行 `m587` 风格脚本 `m589_blender_colordiverse_collect.py`（新输出 `results/computer_use/m589_blender_colordiverse_collection.json`；数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/blender_v1_colordiverse_seed63`；scratch `m589_colordiverse_blends`）；**不改既有 seed60/61/62 数据或 GIMP 留出**；协议同 M549（pre/target_template/stepXX_post/noop_01/undo；材质/目标模板每任务同色；窗口检测色相无关 `detect_saturated/wait_saturated`）；
> - 采前已确认桌面会话 OK、无残留应用进程、QGIS canonical ok；采集仅清理自有 Blender pid；
> - 记录 valid/20、每色任务数（期望 4×5）、帧数/重复（排除 intentional noop==post 与 Blender pre==undo）、冻结 M550 检测器 tol 0.004 匹配率（整体/按色）、秒数、残留 pid、QGIS canonical；
> - **判定 590-collect-ok = 20/20 valid + JSON 保存 + 无残留 + QGIS canonical ok；否则 partial 如实记录**；0 训练；随后 M591 用三应用颜色多样性（基础 387 + Inkscape 49 + Scribus 44 + Blender ~40）合并重训像素位移策略评估 GIMP 留出，检验三应用外观多样性是否改善泛化，或记录边界。
> `moves:` H' 路线 B 外观多样性：Blender seed63 5 色 20 任务 live 采集（0 训练）。
> `expected_delta:` m589 Blender 颜色多样性采集 JSON + M590_RESULTS.md：valid/20、每色 4、检测器 tol 内率、秒数、环境核验；GOAL v3.08；changelog v3.35；判定 590-collect-ok/partial；0 训练。
> `stop_rule:` ≤45 分钟 live；0 训练；新数据仅 `blender_v1_colordiverse_seed63`；不改既有数据/脚本/GIMP 留出；仅终止自有 Blender pid；恢复/核验 QGIS canonical；中断保存部分 JSON；不无限重试；桌面不可用中止记录 needs_desktop。

## 1. 判定（锁定）
- **590-collect-ok**：20/20 valid + JSON + 无残留 + QGIS canonical ok；
- **partial**：部分 valid 或环境残留（如实记录）；**fail**：无法采集。

## 2. 边界
- 仅采集（0 训练）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象（颜色扩展试点）；不宣称 H' 或任意界面已解。
