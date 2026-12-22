# M474 预注册（旋转策略 v1 live 10 任务验证——10 新任务 seed28；0 训练/0 采集）

> 日期：2026-12-22（今日训练 190.9/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，live 评测 10 任务；墙钟 ≤15 分钟）
> 背景：M473 旋转策略 v1（`policy_blender_rot_v1_m473.pt`，127,009 参数，x_norm 180、step 15°、max_keys 8）离线仅部分 learnable（x MAE 15.64° ≈ 1 键、exact 0.5125、hit±1 0.8375、near 0.6333；疑因立方体 90° 旋转对称不可观测）。本步在 live 上测量实际行为与第三任务类型边界：沿用 M472 旋转协议（15° 网格、`R Z <deg> Enter` + Ctrl+S、headless rotation_euler 校验；选区修复 Esc/重检/悬停/最多 5 次），10 新任务 seed28（排除 M472 配对）；策略循环 ≤8 步：392×248 截图 + target_deg/180 → pred_deg → dose=clamp(round((target−pred_deg)/15),−8,8) 键 → `R Z (dose×15) Enter`；循环在 |target−cur| ≤ 7.5° 或 dose==0 时停止；**success 同时报告 7.5°（半键）与 1.0°（严格）口径**。
> `moves:` 任务族多样性 live 检查：Blender 旋转（第三任务类型）策略 v1 live 10 任务评测（0 采集）。
> `expected_delta:` 写入 `results/computer_use/m474_blender_rot_live_eval.json`（10 任务逐任务 reset/selection/steps/final_deg/final_err/strict_ok/halfkey_ok、summary success_halfkey/success_strict/steps/restored_ok、QGIS canonical 恢复）+ `M474_RESULTS.md`；**判定 474-ok = 10 任务完成并报告实际成功率/误差（verdict：strong = 半键 ≥8/10 且 restored_ok；partial 5–7；fail <5 或无法完成）**；0 训练/0 采集（不保存截图）。
> `stop_rule:` ≤15 分钟；0 训练/0 采集；仅临时 .blend 于 `artifacts/computer_use/m5v/sprint3_blender_rot_v1/live_m474/`；只杀自己启动的 Blender pids；QGIS bridge `win maximize` + `set_extent` canonical 恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **474-ok**：10 live 任务完成并报告实际指标；verdict strong = 半键容差 ≥8/10 且 restored_ok；partial 5–7；fail <5 或无法完成；
- 严格口径（≤1°）单独报告，不替代半键口径。

## 2. 边界
- 旋转立方体 90° 对称可能导致不可观测歧义；每类 live 10 任务；0 训练/0 采集。
