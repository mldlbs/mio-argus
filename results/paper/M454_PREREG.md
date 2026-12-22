# M454 预注册（GIMP 最佳配方检查点 live 10 任务验证——dense+wd01+lr1e-3 seed2；0 训练/0 采集）

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**，live 评测 10 任务；墙钟 ≤15 分钟）
> 背景：M450 的 GIMP dense+wd01+lr1e-3 检查点 `gimp_v1_dense_wd01_bestlr_s2_m450.pt` 在离线固定留出集达到 0.0714/1.0/1.0（seed2；seed0/1/2 mean 0.1163±0.0363、exact 0.981、near 0.967）。本步沿用 M422 的 GIMP live 协议（headless GIMP Python 生成 10 个新 XCF seed21，排除 M420 训练配对；每任务启动 GUI、MoveWindow [120,80,1800,1050]、focus、red detect area≥5000、Move tool (32,103)、click red center、选区校验 Right1/Left1 重试≤3、策略循环 ≤8 步 392×248 截图 + target/400 → pred_x → dose=clamp(round(target−pred_x),−15,15) → 右/左方向键 dose → Ctrl+S 1.8s → headless XCF 读取偏移；success |x−target|≤1.0），仅替换检查点为最佳配方 seed2，验证离线收益是否迁移到 live。
> `moves:` M5-V live 验证：GIMP 最佳配方检查点（离线 x MAE 0.0714 完美 holdout）live 10 任务 strong 评测（0 采集）。
> `expected_delta:` 写入 `results/computer_use/m454_gimp_best_live_eval.json`（10 任务逐任务 reset/red/selection/steps/final_err/success、summary n/success/restored_ok/verdict、QGIS 规范恢复检查）+ `results/computer_use/M454_RESULTS.md`；对照 M422 v1 检查点 live 10/10 strong；**判定 454-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok）**；partial 6–7 或恢复不满足；fail <6；0 训练/0 采集（不保存截图）。
> `stop_rule:` 本轮 live ≤15 分钟；0 训练/0 采集；仅临时 `--user-data-dir`/scratch 于 `artifacts/computer_use/m5v/`；只杀自己启动的 GIMP pids；QGIS 规范恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **454-ok**：10 live 任务完成、n_success≥8、restored_ok（resets 10/10、selection 10/10、无残留 pid、QGIS 规范恢复）；
- **partial**：n_success 6–7 或恢复条件部分满足；**fail**：<6 或无法完成。

## 2. 边界
- live 评测；0 训练；0 采集；不保存数据集截图；不重训 Florence。
