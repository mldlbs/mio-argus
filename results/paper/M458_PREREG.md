# M458 预注册（Inkscape 最佳配方检查点 live 10 任务验证——dense+wd01+lr3e-4 bs32 seed0；0 训练/0 采集）

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**，live 评测 10 任务；墙钟 ≤15 分钟）
> 背景：M451 bs32 检查点 `inkscape_v7_dense_wd01_bestlr_bs32_m451.pt` 离线固定留出集 x MAE **1.9165**、exact 0.6977、near 0.625（Inkscape 离线方差大）。本步沿用 M397 的 Inkscape live 协议（explicit fullscreen + '5' 视口校准 red area 200000–350000、10 个新任务 seed4252 排除所有历史配对；headless SVG 模板 1 红矩形 + 1 蓝圆；GUI 启动 → fullscreen 确保 ≥2500×1350 → focus_window_no_restore → blank click → '5' → 校准 red 面积 → 选区校验 Right1/Left1 重试≤3 → 策略循环 ≤8 步 392×248 截图 + target/400 → pred_x → dose=signed_dose（step 2.0、±15）→ 右/左方向键 → Ctrl+S → parse rect@x；success |x−target|≤2.0），仅替换检查点。
> `moves:` M5-V live 验证：Inkscape 最佳配方检查点 live 10 任务 strong 评测（0 采集）。
> `expected_delta:` 写入 `results/computer_use/m458_inkscape_best_live_eval.json`（10 任务 reset/calibration/selection/steps/final_err/success、summary n/success/restored_ok/viewport_calibration_ok/verdict、QGIS 规范恢复）+ `results/computer_use/M458_RESULTS.md`；对照 M397/M398/M399 旧 v7 检查点 live 30/30 strong；**判定 458-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok）**；partial 6–7 或不满足；fail <6 或无法完成；0 训练/0 采集（不保存截图）。
> `stop_rule:` 本轮 live ≤15 分钟；0 训练/0 采集；仅临时 SVG 于 `artifacts/computer_use/m5v/inkscape_scratch/`；只杀自己启动的 Inkscape pids；QGIS 用 bridge `win maximize` + `set_extent` 规范恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **458-ok**：10 live 任务完成、n_success≥8、restored_ok（resets 10/10、无残留 pid、QGIS 规范恢复）；
- **partial**：n_success 6–7 或恢复条件部分满足；**fail**：<6 或无法完成。

## 2. 边界
- live 评测；0 训练；0 采集；不保存数据集截图；不重训 Florence。
