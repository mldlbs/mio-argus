# M471 结果：Blender 非平移变换（旋转）第三任务类型探针 **471-probe-ok**——R Z 30° → rotation_euler.z 0→0.5236 → R Z −30° → 0.0（无残留、QGIS 恢复；墙钟 28.5s）

> 日期：2026-12-22（今日训练 190.1/600 分钟；采集 1、cap null）　预注册：`M471_PREREG.md`（471-probe-ok = rotation_euler.z +30° 与回 0 均精确 ±0.01 rad 且无残留、QGIS canonical 恢复）
> 成本：**0 训练、0 采集**（live 探针，墙钟 28.5s）。

---

## 1. 结果（headless 生成 .blend：品红 ProbeCube @ (0,0,0)，ortho_scale 8.0；GUI focus/关 splash → magenta 检测 → 点击选中 → `R Z 30 Enter` + Ctrl+S → headless 读 `rotation_euler.z` → 重检/点击 → `R Z −30 Enter` + Ctrl+S → headless 读回）

- `rot0 = 0.0`（生成校验）
- `rot_after_plus30 = 0.5236` rad = **+30°**（精确）
- `rot_after_minus30 = 0.0`（**回 0 精确**）
- `remaining_pids = []`；`qgis_ok = true`（canonical scale/extent 恢复）；**verdict = probe-ok**。
- **判定 471-probe-ok**：非平移变换（旋转）可由同一像素/GUI 协议驱动（点击选中 + `R Z <deg> Enter` + Ctrl+S），并由 headless `rotation_euler` 外部验证；第二/第三个任务类型扩展链路可行。
- 结果 JSON：`results/computer_use/m471_blender_transform_probe.json`。

## 2. 边界

- 仅单次 live 可行性探针（1 .blend）；未建数据集/策略/live 评测；不宣称旋转任务已训练/泛化；0 训练/0 采集。

## 3. 下一步（`M472`：Blender 旋转任务数据集 v1 采集——30 任务，角度离散网格；1 次采集/0 训练）

- 预注册草案：旋转模板：ProbeCube @ (0,0,0)，ortho_scale 8.0；角度控制 `R Z <deg> Enter`，角度以 **15° 为步长**（整数“键”相当于 15°）；start_deg ∈ {−120..120 step 15}、target_deg = start_deg ± k×15（k ∈ {2,3,4,5,6,7,8}，target 限制在 [−150,150]）；30 新任务 seed27；headless 生成 .blend → GUI/focus/关 splash → magenta 检测 → 选区校验 `R Z 15` / `R Z −15` → rotation_euler 精确回原 → 每步 392×248 截图 + target_deg（外部验证器 headless rotation_euler.z 换算度数，不喂策略）→ oracle dose=clamp(round((target−cur)/15),−8,8) 键 → `R Z (dose×15) Enter` + Ctrl+S → headless 校验；记录 deg_before/target_deg/dose/deg_after（精度 ±0.05°）；**判定 472-collected-ok = 30/30 有效、deg 全部精确、PNG 唯一、无残留、QGIS canonical**；保存 `artifacts/computer_use/m5v/sprint3_blender_rot_v1/manifest.json` + `results/computer_use/m472_blender_rot_collection.json` + `M472_RESULTS.md`；1 次采集/0 训练；stop_rule ≤30 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M471：Blender 非平移变换（旋转）第三任务类型探针 **471-probe-ok**（R Z 30° 0→0.5236→0，无残留、QGIS 恢复；墙钟 28.5s；0 训练/0 采集）；下一步 M472 旋转任务数据集采集（30 任务） |
