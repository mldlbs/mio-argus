# M471 预注册（Blender 第三任务类型探针——非平移变换：旋转 R Z 30° → headless rotation_euler 校验；0 训练/0 采集）

> 日期：2026-12-22（今日训练 190.1/600 分钟；采集 1、cap null；本步 **0 训练、0 采集**，live 可行性探针；墙钟 ≤10 分钟）
> 背景：M463–M468 已将任务模板从水平 x 扩展到竖直 z，并验证 x+z 联合单策略 live 20/20；但均为平移（G X / G Z）。本步探**非平移变换**（旋转）是否可由同一像素/GUI 协议驱动并用 headless 外部验证：品红 ProbeCube @ (0,0,0) → GUI focus/关 splash → magenta 检测 → 点击选中 → `R Z 30 Enter` + Ctrl+S → headless 读 `rotation_euler.z`（期望 +30° = 0.5236 rad）→ 再 `R Z -30 Enter` + Ctrl+S → 回 0 rad。
> `moves:` 任务族多样性探针：Blender 非平移变换（旋转）第三任务类型可行性（0 训练/0 采集）。
> `expected_delta:` 写出 `results/computer_use/m471_blender_transform_probe.json`（生成校验、GUI/焦点、magenta 检测、点击、R Z 30 → rotation_euler.z ≈ 0.5236、R Z −30 → ≈ 0.0、无残留 pid、QGIS canonical 恢复）+ `M471_RESULTS.md`；**判定 471-probe-ok = rotation_euler.z +30° 与回 0 均精确（±0.01 rad）且无残留、QGIS 恢复**；partial 部分链路；fail 无旋转链路或无法完成；0 训练/0 采集。
> `stop_rule:` ≤10 分钟；0 训练/0 采集（不保存数据集截图）；仅临时 .blend 于 `artifacts/computer_use/m5v/blender_scratch/m471_probe/`；只杀自己启动的 Blender pids；QGIS bridge `win maximize` + `set_extent` canonical 恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **471-probe-ok**：旋转 +30° 与回 0 精确（±0.01 rad）、无残留 pid、QGIS canonical 恢复；
- **partial**：部分链路；**fail**：无法完成或无旋转链路。

## 2. 边界
- 仅单次 live 可行性探针；不建数据集/策略/live 评测；0 训练/0 采集。
