# M472 预注册（Blender 旋转任务数据集 v1 采集——30 任务 seed27，15° 网格；1 次采集/0 训练）

> 日期：2026-12-22（今日训练 190.1/600 分钟；采集 1→2、cap null；本步 **1 次采集、0 训练**；墙钟 ≤30 分钟）
> 背景：M471 已验证 Blender 旋转链路（R Z 30° → rotation_euler.z 精确、可逆）。本步建立**第三任务类型（非平移变换，角度控制）数据集**：ProbeCube @ (0,0,0)，ortho_scale 8.0；角度以 **15° 为步长**；start_deg ∈ {−120..120 step 15}，target_deg = start_deg ± k×15（k ∈ {2,3,4,5,6,7,8}，target_deg ∈ [−150,150]）；30 新任务 seed27；headless 生成 .blend → GUI/focus/关 splash → magenta 检测 → 选区校验 `R Z 15` / `R Z −15`（rotation_euler 回原，deg 归一化 ±180）→ 每步 392×248 截图（PNG）+ target_deg（外部校验器 headless rotation_euler 换算度，不喂策略）→ oracle dose=clamp(round((target−cur)/15),−8,8) 键 → `R Z (dose×15) Enter` + Ctrl+S → headless 校验（±0.05°）→ 记录 deg_before/target_deg/dose/deg_after。
> `moves:` 任务族多样性：Blender 旋转（非平移）第三任务类型数据集 v1 采集（30 任务，1 次采集）。
> `expected_delta:` 30/30 有效（reset/选中/截图唯一/角度精确）落盘 `artifacts/computer_use/m5v/sprint3_blender_rot_v1/manifest.json` + `results/computer_use/m472_blender_rot_collection.json` + `M472_RESULTS.md`；**判定 472-collected-ok = 30/30 有效、deg 全部精确、无重复/坏 PNG、无残留 pid、QGIS canonical 恢复**；partial ≥24；fail <24 或清理失败；1 次采集、0 训练。
> `stop_rule:` ≤30 分钟；1 次采集、0 训练；仅数据集 .blend 于 `artifacts/computer_use/m5v/sprint3_blender_rot_v1/blends/`，scratch 于 blender_scratch/m472_rot_scratch；只杀自己启动的 Blender pids；QGIS bridge `win maximize` + `set_extent` canonical 恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **472-collected-ok**：30/30 valid、deg 全精确（±0.05°）、PNG 无重复/坏、无残留 pid、QGIS canonical；
- **partial**：≥24 有效且清理通过；**fail**：<24 或清理失败。

## 2. 边界
- 旋转任务数据集采集；0 训练、0 策略、0 live 评测；不宣称旋转任务已训练/泛化。
