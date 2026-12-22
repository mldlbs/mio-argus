# M477 预注册（旋转对称性破缺探针——非对称物体 ProbeCube + 双蓝色子标记物；0 训练/0 采集）

> 日期：2026-12-23（今日训练 0/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**，live 可行性探针；墙钟 ≤10 分钟）
> 背景：M473/M474 旋转（第三任务类型）仅部分可学（离线 exact 0.5125、live 7/10）。假设：品红立方体 90° 旋转对称使绝对角度部分不可观测。本步构建**非对称旋转物体**：品红 ProbeCube @ (0,0,0) + 两个蓝色子标记立方体（作为 ProbeCube 子对象，局部坐标 A=(0.9, −0.9, 0.9)、B=(0.9, 0.9, −0.9)，不同高度）——绕 z 旋转后屏幕上两标记的 x 位移分别为 0.9(cosθ+sinθ) 与 0.9(cosθ−sinθ)，其 (x,z) 组合唯一确定 θ mod 360°，打破 90° 对称；探针验证：headless 生成 .blend → GUI focus/关 splash → magenta 检测 → 点击选中 → `R Z 30 Enter` + Ctrl+S → headless 读 ProbeCube rotation_euler.z（≈0.5236）与两标记世界坐标（A 期望 (1.2294,−0.3294,0.9)、B 期望 (0.3294,1.2294,−0.9)，±0.02）→ `R Z −30` → 回 0 与初始位置（A (0.9,−0.9,0.9)、B (0.9,0.9,−0.9)）。
> `moves:` 任务族多样性探针：旋转对称性破缺（非对称物体）链路验证，检验立方体对称假设（0 训练/0 采集）。
> `expected_delta:` 写出 `results/computer_use/m477_blender_rot_asym_probe.json`（生成校验、GUI/焦点、magenta 检测、点击、R Z 30 后 rotation_euler.z 与 A/B 世界坐标、R Z −30 回原、无残留 pid、QGIS canonical 恢复）+ `M477_RESULTS.md`；**判定 477-probe-ok = rotation_euler.z 0→0.5236→0 且 A/B 世界坐标旋转与回原均符合 cos/sin 预期（±0.02）、无残留、QGIS 恢复**；partial 部分链路；fail 无旋转/子对象链路或无法完成；0 训练/0 采集。
> `stop_rule:` ≤10 分钟；0 训练/0 采集（不保存数据集截图）；仅临时 .blend 于 `artifacts/computer_use/m5v/blender_scratch/m477_probe/`；只杀自己启动的 Blender pids；QGIS bridge `win maximize` + `set_extent` canonical 恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **477-probe-ok**：旋转精确 + A/B 标记世界坐标随父旋转符合 cos/sin（±0.02）+ 回原精确、无残留、QGIS canonical；
- **partial**：部分链路；**fail**：无法完成或子对象不随旋转。

## 2. 边界
- 仅单次 live 可行性探针；不建数据集/策略/live 评测；0 训练/0 采集。
