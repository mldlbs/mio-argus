# M482 预注册（旋转 v2 非对称 5° 网格数据集 v2 采集——45 任务 seed31；1 次采集/0 训练）

> 日期：2026-12-23（今日训练 0.8/600 分钟；采集 1→2、cap null；本步 **1 次采集、0 训练**；墙钟 ≤40 分钟）
> 背景：M479/M480 非对称旋转策略离线 exact 0.6951 / x MAE 11.40°、live 9/10 strong；剩余差距归因于小数据（30 训练任务/30 张截图、15° 粗网格）。本步采集**更细 5° 网格 + 45 任务**非对称旋转数据集（同 ProbeCube + hide_select 蓝标记、ortho 8.0）：start_deg∈[−120,120] step 5，target_deg=start±k×5（k∈{2..8}，delta 10–40°，target∈[−150,150]）；45 新任务 seed31（排除 M472/M478 全部配对）；headless 生成 → GUI/focus/关 splash → magenta 检测 → 点击选中（hide_select 标记）→ 选区校验 R Z 5 / R Z −5 → 每步 392×248 PNG + oracle dose=clamp(round((target−cur)/5),−8,8) 键 → `R Z (dose×5) Enter`+Ctrl+S → headless rotation_euler 校验 ±0.05°。
> `moves:` 任务族多样性：旋转 v2 更细 5° 网格 + 45 任务数据集采集（检验小数据瓶颈；1 次采集）。
> `expected_delta:` 45/45 有效（reset/选中/截图唯一/角度精确）落盘 `artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym_5deg/manifest.json` + `results/computer_use/m482_blender_rot_asym_5deg_collection.json` + `M482_RESULTS.md`；**判定 482-collected-ok = 45/45 有效、deg 全精确、PNG 无重复/坏、无残留、QGIS canonical 恢复**；partial ≥36；fail <36 或清理失败；1 次采集/0 训练。
> `stop_rule:` ≤40 分钟；1 次采集、0 训练；数据集 .blend 于 `artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym_5deg/`；只杀自己启动的 Blender pids；QGIS bridge `win maximize` + `set_extent` canonical 恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **482-collected-ok**：45/45 valid、deg 全精确（±0.05°）、PNG 无重复/坏、无残留、QGIS canonical；
- **partial**：≥36 有效且清理通过；**fail**：<36 或清理失败。

## 2. 边界
- 5° 网格非对称旋转数据集采集；0 训练、0 策略、0 live 评测；是否改善离线/live 待 M483+ 训练验证。
