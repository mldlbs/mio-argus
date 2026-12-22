# M463 结果：Blender 竖直 z 轴任务模板探针 **463-probe-ok**——G Z 2 Enter → location.z 0→2.0 → G Z −2 → 回 0.0（x 不变、无残留、QGIS 恢复）；第二任务类型链路可行

> 日期：2026-12-22（今日训练 187.9/600 分钟；采集 0 cap null）　预注册：`M463_PREREG.md`（463-probe-ok = z 位移 exact（+2.0 与回 0.0）且 x 不变、无残留、QGIS 恢复；partial 部分链路；fail 无 z 移动链路）
> 成本：**0 训练、0 采集**（live 探针，墙钟 28.0s）。

---

## 1. 结果（headless Blender 生成 .blend：品红 ProbeCube @ (0,0,0)、正交相机 (0,−6,0) ortho_scale 8.0（z 轴可见）；GUI 启动 → MoveWindow/focus → click empty 关 splash → magenta 检测 → 点击中心 → `G Z 2 Enter` + Ctrl+S → headless 读 location → 再检测/点击 → `G Z -2 Enter` + Ctrl+S → headless 读 location）

- `xyz0 = [0.0, 0.0, 0.0]`（生成校验）
- `xyz_after_plus2 = [0.0, 0.0, 2.0]`（x 不变、y=0、**z 0→2.0 精确**）
- `xyz_after_minus2 = [0.0, 0.0, 0.0]`（**z 回 0.0 精确**）
- `remaining_pids = []`；`qgis_ok = true`（canonical scale 318059.1985124024 + extent 精确）；**verdict = probe-ok**。
- 判定 **463-probe-ok**：z 移动链路精确且可逆，x 不变；第二任务类型（竖直 z 轴移动）在同一 Blender 像素/GUI 协议下可行。
- 结果 JSON：`results/computer_use/m463_blender_z_task_probe.json`。

## 2. 边界

- 仅单次 live 可行性探针（1 .blend）；未建数据集/策略/live 评测；不宣称第二任务类型已训练/已泛化；0 训练/0 采集。

## 3. 下一步（`M464`：Blender z 轴任务数据集 v1 采集——30 任务（同 M411 协议改为 z 模板）；1 次采集；0 训练）

- 预注册草案：Blender z 模板（ProbeCube @ (0,0,start_z)，target_z = start_z ± k（K_CHOICES=[2,3,4,5,6,7,8,10,12]），start_z ∈ [-4,4]，target_z ∈ [-6,6] 在 ortho_scale 8.0 视野内）；30 新任务 seed24（排除探针任务）；headless 生成 .blend → GUI 启动/MoveWindow/focus/关 splash → magenta 检测 → 选区校验（G Z 1/−1 → location.z ±1 回原）→ 每步 392×248 截图 + target_z/20 → pred_z → dose=clamp(round(target_z−pred_z),−8,8) → `G Z dose Enter` + Ctrl+S → headless location.z 外部校验（不喂策略）→ 记录 x_before/x_after/dose/png；**判定 464-collected-ok = 30/30 任务有效（reset/选中/截图唯一/dx==dose）**；保存 `artifacts/computer_use/m5v/sprint3_blender_z_v1/manifest.json` + `results/computer_use/m464_blender_z_collection.json` + `M464_RESULTS.md`；1 次采集、0 训练；stop_rule ≤30 分钟、QGIS 恢复、只杀自己 pid。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M463：Blender 竖直 z 轴任务模板探针 **463-probe-ok**（z 0→2.0→0.0 精确、x 不变、无残留、QGIS 恢复；墙钟 28s；0 训练/0 采集）；下一步 M464 z 轴任务数据集采集（30 任务） |
