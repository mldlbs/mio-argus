# M478 预注册（旋转 v2 非对称物体数据集 v1 采集——30 任务 seed29，hide_select 标记；1 次采集/0 训练）

> 日期：2026-12-23（今日训练 0/600 分钟；采集 0→1、cap null；本步 **1 次采集、0 训练**；墙钟 ≤30 分钟）
> 背景：M473/M474 旋转（原立方体）仅部分可学（live 7/10），假设为立方体 90° 旋转对称不可观测；M477 已证明非对称物体（ProbeCube + 双蓝子标记 A/B，`hide_select=True` 防点击选中子对象）旋转链路精确可逆。本步采集**旋转 v2（非对称）数据集**：ProbeCube + 蓝标记 A(0.9,−0.9,0.9)/B(0.9,0.9,−0.9)（`hide_select=True`）、ortho_scale 8.0、15° 网格；start_deg∈[−120,120]、target_deg∈[−150,150]；30 新任务 seed29（排除 M472 旋转配对）；headless 生成 .blend → GUI/focus/关 splash → magenta 检测 → 点击选中（标记 hide_select）→ 选区校验 `R Z 15`/`R Z −15` → rotation_euler 回原 → 每步 392×248 截图 + oracle dose=clamp(round((target−cur)/15),−8,8) 键 → `R Z (dose×15) Enter`+Ctrl+S → headless rotation_euler 校验 ±0.05°。
> `moves:` 任务族多样性：旋转 v2 非对称物体（对称性破缺）数据集采集（30 任务，1 次采集）。
> `expected_delta:` 30/30 有效（reset/选中/截图唯一/角度精确）落盘 `artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym/manifest.json` + `results/computer_use/m478_blender_rot_asym_collection.json` + `M478_RESULTS.md`；**判定 478-collected-ok = 30/30 有效、deg 全部精确、PNG 无重复/坏、无残留 pid、QGIS canonical 恢复**；partial ≥24；fail <24 或清理失败；1 次采集、0 训练。
> `stop_rule:` ≤30 分钟；1 次采集、0 训练；数据集 .blend 于 `artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym/blends/`；只杀自己启动的 Blender pids；QGIS bridge `win maximize` + `set_extent` canonical 恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **478-collected-ok**：30/30 valid、deg 全精确（±0.05°）、PNG 无重复/坏、无残留 pid、QGIS canonical；
- **partial**：≥24 有效且清理通过；**fail**：<24 或清理失败。

## 2. 边界
- 非对称旋转数据集采集；0 训练、0 策略、0 live 评测；是否解决部分可学待 M479+ 训练验证。
