# M466 预注册（Blender z 轴策略 v1 live 10 任务验证——10 新任务 seed25；0 训练/0 采集）

> 日期：2026-12-22（今日训练 188.6/600 分钟；采集 1、cap null；本步 **0 训练、0 采集**，live 评测 10 任务；墙钟 ≤15 分钟）
> 背景：M465 的 z 轴策略 v1（`policy_blender_z_v1_m465.pt`，127,009 参数，离线 x MAE 0.0004、exact/near/no_op 全 1.0）在 z 轴留出集完美。本步沿用 M464 z 采集协议（z 模板 ortho_scale 16.0、K_CHOICES、start_z∈[-4,4]/target_z∈[-6,6]）生成 10 个新任务 seed25（排除 M464 manifest 配对）；GUI 启动/focus/关 splash → magenta 检测 → 选区校验 G Z 1/−1（Esc/重检/悬停/最多 5 次）→ 策略循环 ≤8 步：392×248 截图 + target_z/20 → pred_z → dose=clamp(round(target_z−pred_z),−8,8) → `G Z dose Enter`+Ctrl+S → headless 校验 location.z；success |z−target|≤0.25；完成第二模板 pipeline（probe M463 → collect M464 → train M465 → live M466）。
> `moves:` 任务族多样性 live 验证：Blender z 轴（第二任务模板）策略 v1 live 10 任务 strong 评测（0 采集）。
> `expected_delta:` 写入 `results/computer_use/m466_blender_z_live_eval.json`（10 任务 reset/selection/steps/final_err/success、summary n/success/restored_ok/verdict、QGIS canonical 恢复）+ `results/computer_use/M466_RESULTS.md`；**判定 466-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok：resets/selection 10/10、无残留 pid、QGIS canonical 恢复）**；partial 6–7；fail <6 或恢复不满足；0 训练/0 采集（不保存数据集截图，live 目录下 .blend 仅用于运行；截图仅内存）。
> `stop_rule:` ≤15 分钟；0 训练/0 采集；仅临时 .blend 于 `artifacts/computer_use/m5v/sprint3_blender_z_v1/live_m466/`；只杀自己启动的 Blender pids；QGIS 用 bridge `win maximize` + `set_extent` 规范恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **466-ok**：10 live 任务完成、n_success≥8、restored_ok（resets/selection 10/10、无残留 pid、QGIS canonical 恢复）；
- **partial**：n_success 6–7 或恢复条件部分满足；**fail**：<6 或无法完成。

## 2. 边界
- live 评测（第二任务模板 z 轴）；0 训练；0 采集；不重训 Florence。
