# M570 预注册（H' Phase-2 选项 A 跨应用数据扩规模：seed61 新任务 20 个/应用 × 3 训练应用 Scribus/Inkscape/Blender；0 训练；3 次 live 采集 ~30–40 分钟）

> 日期：2026-12-25（新预算日：训练 0/600 分钟；采集 0、cap null；本步 **0 训练**，3 次 live 采集；墙钟 ≤60 分钟）
> 背景：M555（key-dose）与 M568（像素位移 `d_c_norm`）同 129 样本协议下 GIMP 留出均弱（M568 视觉 MAE 2.64 px≈12.55 键、≤1 键 1/20），表示重构单独不足；M565 手工通用视觉伺服 18/20 说明任务/反馈可解。本步按选项 A 检验**数据规模**假设：采集 seed61 新任务 20 个/应用 × 3 训练应用（Scribus v1 / Inkscape v7 / Blender v1，共 60 新任务），**GIMP 留出不动**；复用 M545/M547/M549 已验证 Task A 协议（pre/target_template/stepXX_post/noop_01/undo 5 帧类型；通用 M550 边界忽略检测器校验/重复检查排除 intentional noop==post、Blender pre==undo；scratch 仅 `artifacts/computer_use/m5v/`），生成参数化脚本 `experiments/computer_use/m570_{scribus,inkscape,blender}_seed61_collect.py`（仅改 SEED=60→61、输出 JSON `results/computer_use/m570_{app}_seed61_collection.json`、数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/{scribus_v1,inkscape_v7,blender_v1}_seed61`、scratch 目录 m570_*，**不改既有 seed60 数据**）；采集前桌面会话探测（`pyautogui.screenshot()`）；每应用记录 valid 20/20、帧数/唯一数、检测器可判率、秒数、残留 pid（仅自有 pid 清理）、QGIS canonical 恢复/核验；**判定 570-collect-ok = 3 应用各 20/20 valid 且 JSON 保存 + 无残留 + QGIS canonical ok**；0 训练；随后 M571 用 seed60+seed61 约 258 样本重训（key-dose 或像素位移）并在 GIMP 留出评估。
> `moves:` H' Phase-2 Option A 数据规模：采集 60 个新跨应用 Phase-1 任务（seed61，3 训练应用；0 训练）。
> `expected_delta:` m570 JSON + M570_RESULTS.md：seed61 3 应用 × 20/20 valid 任务（60 新任务、总样本 129→~258）、检测器可判率、耗时、环境核验；GOAL v2.88；changelog v3.15；判定 570-collect-ok；0 训练。
> `stop_rule:` ≤60 分钟 live；0 训练；临时/scratch/seed61 数据集仅 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/`；不改 seed60 数据或 GIMP 留出；仅终止自有 app pid；恢复/核验 QGIS canonical；中断保存部分 JSON；若桌面会话不可用（截图失败）中止并记录 needs_desktop；若某应用重复失败按 §5 记录不无限重试。

## 1. 判定（锁定）
- **570-collect-ok**：Scribus/Inkscape/Blender seed61 各 20/20 valid、JSON 保存、无残留、QGIS canonical ok；
- **partial**：仅部分应用成功或部分任务有效（如实记录）；**fail**：桌面不可用等无法采集。

## 2. 边界
- 仅数据采集（0 训练）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；不宣称 H' 或任意界面已解。
