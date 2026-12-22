# M455 预注册（Scribus 最佳配方检查点 live 10 任务验证——dense+wd01+lr3e-4 bs64 seed0；0 训练/0 采集）

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**，live 评测 10 任务；墙钟 ≤15 分钟）
> 背景：M451 的 Scribus dense+wd01+lr3e-4 bs64 检查点 `scribus_v1_dense_wd01_bestlr_bs64_m451.pt` 离线固定留出集 x MAE **0.0931**、exact/near 1.0（全 seed/配置 exact/near 1.0）。本步沿用 M406 的 Scribus live 协议（headless Scribus Scripter 生成 10 个新 1 页 1 红矩形 SLA seed13，排除 M404 训练配对；GUI 启动 → handle_dialogs → white page 检测 → focus_scribus（titlebar y+14）→ red detect area≥5000 → click red center → 选区校验 Right1+CtrlS/Left1+CtrlS 重试≤3 → 策略循环 ≤8 步 392×248 截图 + target/400 → pred_x → dose=clamp(round(target−pred_x),−15,15) → 右/左方向键 → Ctrl+S 1.0s → SLA page0 相对 x 解析；success |x−target|≤1.0），仅替换检查点；验证离线收益迁移 live。
> `moves:` M5-V live 验证：Scribus 最佳配方检查点（离线 0.0931 exact/near 1.0）live 10 任务 strong 评测（0 采集）。
> `expected_delta:` 写入 `results/computer_use/m455_scribus_best_live_eval.json`（10 任务逐任务 reset/dialogs/red/selection/steps/final_err/success、summary n/success/restored_ok/verdict、QGIS 规范恢复检查）+ `results/computer_use/M455_RESULTS.md`；对照 M406/M407/M408 v1 检查点 live 30/30 strong；**判定 455-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok）**；partial 6–7 或恢复不满足；fail <6；0 训练/0 采集（不保存截图）。
> `stop_rule:` 本轮 live ≤15 分钟；0 训练/0 采集；仅临时 scratch 于 `artifacts/computer_use/m5v/`；只杀自己启动的 Scribus pids；QGIS 用 bridge `win maximize` + `set_extent` 规范恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **455-ok**：10 live 任务完成、n_success≥8、restored_ok（resets 10/10、selection 10/10、无残留 pid、QGIS 规范恢复）；
- **partial**：n_success 6–7 或恢复条件部分满足；**fail**：<6 或无法完成。

## 2. 边界
- live 评测；0 训练；0 采集；不保存数据集截图；不重训 Florence。
