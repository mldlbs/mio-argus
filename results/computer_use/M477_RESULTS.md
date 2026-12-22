# M477 结果：旋转对称性破缺探针 **477-probe-ok**——ProbeCube + 双蓝色子标记物旋转 +30° 后 A/B 世界坐标精确符合 cos/sin 预期并回原（attempt2，无残留、QGIS 恢复；墙钟 24.7s）

> 日期：2026-12-23（今日训练 0/600 分钟；采集 0、cap null）　预注册：`M477_PREREG.md`（477-probe-ok = rotation_euler.z 0→0.5236→0 且 A/B 世界坐标旋转与回原均符合 cos/sin 预期 ±0.02、无残留、QGIS canonical 恢复）
> 成本：**0 训练、0 采集**（live 探针，墙钟 24.7s；attempt1 partial 后修复 attempt2 probe-ok）。

---

## 1. 结果（非对称旋转物体：品红 ProbeCube @ (0,0,0) + 两个蓝色子标记立方体 A 局部 (0.9,−0.9,0.9)、B (0.9,0.9,−0.9)（不同高度）；两标记屏幕 x = 0.9(cosθ+sinθ) 与 0.9(cosθ−sinθ) 唯一确定 θ mod 360°；ortho_scale 8.0；GUI focus/关 splash → magenta 检测 → 点击选中 → `R Z 30 Enter` + Ctrl+S → headless 读 `rotation_euler.z` 与 A/B `matrix_world.translation` → `R Z −30` → 回原）

- **Attempt1（partial）**：+30° 状态完全正确（0.5236 rad；A (1.2294,−0.3294,0.9)、B (0.3294,1.2294,−0.9)），但 −30° 未生效（状态停在 +30°）——原因：旋转后再次点击品红质心时点中了蓝色**子标记物**（被单独选中），`R Z −30` 只旋转了 marker 而非父对象 ProbeCube。
- **Attempt2（probe-ok，修复：不重点击，保持父对象选中）**：
  - `state0 = [0.0, [0.9, -0.9, 0.9], [0.9, 0.9, -0.9]]`
  - `state_after_plus30 = [0.5236, [1.2294, -0.3294, 0.9], [0.3294, 1.2294, -0.9]]`（与 Rz(30°) 理论值精确一致）
  - `state_after_minus30 = [0.0, [0.9, -0.9, 0.9], [0.9, 0.9, -0.9]]`（回原精确）
  - `remaining_pids = []`；`qgis_ok = true`；**verdict = probe-ok**。
- **判定 477-probe-ok**：非对称物体旋转链路精确可逆，A/B 标记随父旋转完全符合 cos/sin 预期 ±0.02；立方体 90° 对称性可由双标记打破（视觉上唯一确定角度），为旋转 v2 数据集提供基础。
- **重要边界发现**：子标记物可被鼠标点击单独选中（会抢走点击）→ v2 采集生成时需设 `marker.hide_select = True` 或点击纯品红区域，避免选中子对象。
- 结果 JSON：`results/computer_use/m477_blender_rot_asym_probe.json`。

## 2. 边界

- 仅单次 live 可行性探针（1 .blend）；未建数据集/策略/live 评测；对称性破缺为几何/视觉论证（尚未用 v2 训练验证是否解决部分可学）；0 训练/0 采集。

## 3. 下一步（`M478`：旋转 v2（非对称物体）数据集 v1 采集——30 任务 seed29，hide_select 标记；1 次采集/0 训练）

- 预注册草案：非对称旋转模板：品红 ProbeCube + 蓝标记 A/B（`hide_select=True`），ortho_scale 8.0，15° 网格；start_deg∈[−120,120]、target_deg∈[−150,150]、30 新任务 seed29（排除 M472 旋转配对）；headless 生成 .blend → GUI/focus/关 splash → magenta 检测 → 点击选中 → 选区校验 `R Z 15`/`R Z −15` → rotation_euler 回原 → 每步 392×248 截图 + oracle dose=clamp(round((target−cur)/15),−8,8) 键 → `R Z (dose×15) Enter`+Ctrl+S → headless rotation_euler 校验 ±0.05°；记录 deg_before/target_deg/dose/deg_after；**判定 478-collected-ok = 30/30 有效、deg 全精确、PNG 唯一、无残留、QGIS canonical**；数据 `artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym/`；结果 `results/computer_use/m478_blender_rot_asym_collection.json` + `M478_RESULTS.md`；1 次采集/0 训练；stop_rule ≤30 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M477：旋转对称性破缺探针 **477-probe-ok**（ProbeCube + 双蓝子标记；+30° rot 0.5236 与 A/B 世界坐标精确符合 cos/sin → 回原；attempt1 点击选中子标记 partial→attempt2 不重点击修复；墙钟 24.7s；0 训练/0 采集）；下一步 M478 非对称旋转 v2 数据集采集 |
