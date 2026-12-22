# M468 预注册（联合策略 live 验证——x 10 任务 + z 10 任务，seed26；0 训练/0 采集）

> 日期：2026-12-22（今日训练 190.1/600 分钟；采集 1、cap null；本步 **0 训练、0 采集**，live 评测 20 任务；墙钟 ≤20 分钟）
> 背景：M467 的联合策略 `policy_blender_xz_joint_m467.pt`（127,009 参数，同时训练 x+z 模板）离线两模板留出 exact/near/no_op 全 1.0（x MAE 0.0018、z 0.0061）。本步在 live 上同时验证同一策略：x 模板 10 新任务 seed26（排除 M411 manifest 配对，ortho_scale 4.0，`G X dose`，tol 0.25）+ z 模板 10 新任务 seed26（排除 M464 manifest 配对，ortho_scale 16.0，`G Z dose`，tol 0.25）；各自沿用 M411/M464 的 GUI 协议（focus/关 splash → magenta 检测 → 选区校验 +1/−1（Esc/重检/悬停/最多 5 次）→ 策略循环 ≤8 步：392×248 截图 + target/20 → pred → dose=clamp(round(target−pred),−8,8) → G X/Z dose Enter + Ctrl+S → headless location 校验；success |final−target|≤0.25）。
> `moves:` 任务族多样性 live 验证：同一 127k 联合策略在 Blender x（10 任务）与 z（10 任务）两模板 live 评测（0 采集）。
> `expected_delta:` 写入 `results/computer_use/m468_blender_xz_joint_live_eval.json`（20 任务逐任务 reset/selection/steps/final_err/success、x summary、z summary、总 summary、QGIS canonical 恢复）+ `results/computer_use/M468_RESULTS.md`；**判定 468-ok = 20 任务完成且两模板各自 ≥8/10 成功且 restored_ok（resets/selection 各 10/10、无残留 pid、QGIS canonical 恢复）**；partial 任一模板 6–7 或恢复不满足；fail <6 或无法完成；0 训练/0 采集（不保存截图）。
> `stop_rule:` ≤20 分钟；0 训练/0 采集；仅临时 .blend 于 `artifacts/computer_use/m5v/blender_scratch/m468_live_x/` 与 `sprint3_blender_z_v1/live_m468/`；只杀自己启动的 Blender pids；QGIS 用 bridge `win maximize` + `set_extent` 规范恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **468-ok**：x 10 任务 ≥8 成功且 z 10 任务 ≥8 成功，restored_ok（resets/selection 20/20、无残留、QGIS canonical）；
- **partial**：任一模板 6–7 成功或恢复条件部分满足；**fail**：<6 或无法完成。

## 2. 边界
- 两模板同属 Blender（图像/控制相似）；每模板 10 任务；0 训练/0 采集；不宣称跨应用多模板通用。
