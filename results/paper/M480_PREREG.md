# M480 预注册（旋转 v2 非对称策略 live 10 任务验证——10 新任务 seed30；0 训练/0 采集）

> 日期：2026-12-23（今日训练 0.8/600 分钟；采集 1、cap null；本步 **0 训练、0 采集**，live 评测 10 任务；墙钟 ≤15 分钟）
> 背景：M479 非对称旋转策略 v1（`policy_blender_rot_asym_v1_m479.pt`，127,009 参数，x_norm 180、step 15°、max_keys 8）训练 loss 收敛（vs M473 未收敛），留出 x MAE 11.40°、exact 0.6951、hit±1 0.8659（全面优于原立方体 v1）。本步在 live 上验证同一策略：M478 非对称模板（ProbeCube + 双蓝子标记 `hide_select=True`、ortho 8.0、15° 网格），10 新任务 seed30（排除 M478 配对）；选区修复 Esc/重检/悬停/最多 5 次；策略循环 ≤8 步 392×248 截图 + target_deg/180 → pred_deg → dose=clamp(round((target−pred)/15),−8,8) 键 → `R Z (dose×15) Enter`+Ctrl+S → headless rotation_euler；success 半键 7.5° 与严格 1.0° 双口径；对照 M474 原立方体 live 7/10。
> `moves:` 任务族多样性 live 验证：旋转 v2 非对称物体策略 10 任务 live 评测（对照 M474；0 采集）。
> `expected_delta:` 写入 `results/computer_use/m480_blender_rot_asym_live_eval.json`（10 任务 reset/selection/steps/final_deg/final_err/halfkey/strict、summary success_halfkey/success_strict/total_steps/restored_ok、QGIS canonical 恢复）+ `M480_RESULTS.md`；**判定 480-ok = 10 任务完成并报告实际指标（verdict strong = 半键 ≥8/10 且 restored_ok；partial 5–7；fail <5）**；0 训练/0 采集（不保存截图）。
> `stop_rule:` ≤15 分钟；0 训练/0 采集；仅临时 .blend 于 `artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym/live_m480/`；只杀自己启动的 Blender pids；QGIS bridge `win maximize` + `set_extent` canonical 恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **480-ok**：10 live 任务完成并报告实际指标；strong = 半键 ≥8/10 且 restored_ok；partial 5–7；fail <5 或无法完成；
- 严格口径（≤1°）单独报告。

## 2. 边界
- 非对称物体旋转 live；每类 10 任务；0 训练/0 采集。
