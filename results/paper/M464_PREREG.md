# M464 预注册（Blender z 轴任务数据集 v1 采集——30 任务 seed24；1 次采集，0 训练）

> 日期：2026-12-22（今日训练 187.9/600 分钟；采集 0、cap null；本步 **1 次采集、0 训练**；墙钟 ≤30 分钟）
> 背景（纠偏）：M463 已验证 Blender 竖直 z 轴移动链路（G Z dose Enter → location.z 精确且可逆）。本步按 M411 采集协议建立**第二任务类型数据集**：ProbeCube @ (0,0,start_z)，target_z = start_z ± k（K_CHOICES=[2,3,4,5,6,7,8,10,12]），start_z ∈ [-4,4]，target_z ∈ [-6,6]（正交相机 ortho_scale 16.0，视野 ±8）；30 新任务 seed24；每任务 headless 生成 .blend → GUI 启动/MoveWindow/focus/关 splash → magenta 检测 → 选区校验（G Z 1/−1 → location.z 回原）→ 每步 392×248 截图（PNG）+ target_z/20 → oracle dose=clamp(round(target_z−z_cur),−8,8)（0 时按方向取 ±1）→ `G Z dose Enter` + Ctrl+S → headless 校验 location.z（外部校验，不喂策略）→ 记录 z_before/target_z/dose/z_after/dz==dose。
> `moves:` 任务族多样性：Blender z 轴第二任务模板数据集 v1 采集（30 任务，1 次采集）。
> `expected_delta:` 30/30 有效任务（reset/选中/截图唯一/dz==dose）落盘 `artifacts/computer_use/m5v/sprint3_blender_z_v1/manifest.json` + `results/computer_use/m464_blender_z_collection.json` + `M464_RESULTS.md`；**判定 464-collected-ok = 30/30 有效且 dz 全部精确、无重复/坏 PNG、无残留 pid、QGIS canonical 恢复**；partial ≥24；fail <24 或清理失败；采集计 1 次、0 训练。
> `stop_rule:` ≤30 分钟；1 次采集、0 训练；仅临时 .blend 于 `artifacts/computer_use/m5v/sprint3_blender_z_v1/blends/`（数据集）+ blender_z_scratch 临时；只杀自己启动的 Blender pids；QGIS 用 bridge `win maximize` + `set_extent` 规范恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **464-collected-ok**：30/30 valid、dx/dz 全精确、PNG 无重复/坏、无残留 pid、QGIS canonical；
- **partial**：≥24 有效且清理通过；**fail**：<24 或清理失败。

## 2. 边界
- 第二任务类型（z 轴）数据集采集；0 训练、0 策略、0 live 评测；不宣称第二模板已泛化。
