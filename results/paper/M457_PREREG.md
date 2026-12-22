# M457 预注册（Blender 最佳配方检查点 live 重试——修复选区点击；0 训练/0 采集）

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**，live 评测 10 任务；墙钟 ≤15 分钟）
> 背景：M456 策略 9/9 选中任务全部 0 误差、11 步，但 task2 选区点击失败（click 后 location.x 不变，第 3 次 magenta_not_detected）→ selection 9/10 → restored_ok=false → 按预注册 fail。本步为同一检查点 `blender_v1_dense_wd01_m447.pt`、同一 10 任务 seed17 协议的重试（M456 之后第 1 次重试），**仅修复选区阶段**：每次尝试先 Esc 清模式 → 重新等待/检测 magenta → 鼠标悬停 0.3s → 点击中心 → 等待 0.6s → G X delta Enter → 读 location.x；最多 5 次（原 3 次）；策略循环与判定口径不变。
> `moves:` M5-V live 验证重试：Blender 最佳配方检查点 live 10 任务（修复选区点击交互；0 采集）。
> `expected_delta:` 写入 `results/computer_use/m457_blender_best_live_retry.json`（10 任务 reset/magenta/selection/steps/final_err/success、summary n/success/selection_ok/restored_ok/verdict、QGIS 规范恢复）+ `results/computer_use/M457_RESULTS.md`；**判定 457-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok）**；partial 6–7 或不满足；fail <6 或选区仍失败；若本次再失败则记录 blocker 并按 §5 换路/降级（不进行第 3 次同动作重试）。
> `stop_rule:` 本轮 live ≤15 分钟；0 训练/0 采集；仅临时 .blend 于 `artifacts/computer_use/m5v/blender_scratch/m457_live/`；只杀自己启动的 Blender pids；QGIS 用 bridge `win maximize` + `set_extent` 规范恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **457-ok**：10 live 任务完成、n_success≥8、restored_ok（resets 10/10、selection 10/10、无残留 pid、QGIS 规范恢复）；
- **partial**：n_success 6–7 或恢复条件部分满足；**fail**：<6 或选区再次失败且 n_success 不足/恢复不满足。

## 2. 边界
- live 评测重试；0 训练；0 采集；不保存数据集截图；不重训 Florence。
