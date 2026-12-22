# M456 预注册（Blender 最佳配方检查点 live 10 任务验证——dense+wd01+lr3e-4 seed0；0 训练/0 采集）

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**，live 评测 10 任务；墙钟 ≤15 分钟）
> 背景：M447 的 Blender dense+wd01 检查点 `blender_v1_dense_wd01_m447.pt` 离线固定留出集 x MAE **0.0003**、exact/near 1.0。本步沿用 M413 的 Blender live 协议（headless Blender 生成 10 个新 .blend，magenta ProbeCube 位于 start_x，排除 M411 训练配对；GUI 启动 → MoveWindow [120,80,1800,1050] → focus → click empty dismiss splash → magenta detect → 选区校验 G X 1 Enter / G X -1 Enter 重试≤3 → 策略循环 ≤8 步 392×248 截图 + target/20 → pred_x → dose=clamp(round(target−pred_x),−8,8) → G X int Enter（重试≤3）→ Ctrl+S → headless 读 location.x；success |x−target|≤0.25），仅替换检查点；验证离线收益迁移 live。
> `moves:` M5-V live 验证：Blender 最佳配方检查点（离线 0.0003 exact/near 1.0）live 10 任务 strong 评测（0 采集）。
> `expected_delta:` 写入 `results/computer_use/m456_blender_best_live_eval.json`（10 任务逐任务 reset/magenta/selection/steps/final_err/success、summary n/success/restored_ok/verdict、QGIS 规范恢复检查）+ `results/computer_use/M456_RESULTS.md`；对照 M413/M414/M415 v1 检查点 live 30/30 strong；**判定 456-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok）**；partial 6–7 或恢复不满足；fail <6；0 训练/0 采集（不保存截图）。
> `stop_rule:` 本轮 live ≤15 分钟；0 训练/0 采集；仅临时 .blend 于 `artifacts/computer_use/m5v/blender_scratch/`；只杀自己启动的 Blender pids；QGIS 用 bridge `win maximize` + `set_extent` 规范恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **456-ok**：10 live 任务完成、n_success≥8、restored_ok（resets 10/10、selection 10/10、无残留 pid、QGIS 规范恢复）；
- **partial**：n_success 6–7 或恢复条件部分满足；**fail**：<6 或无法完成。

## 2. 边界
- live 评测；0 训练；0 采集；不保存数据集截图；不重训 Florence。
