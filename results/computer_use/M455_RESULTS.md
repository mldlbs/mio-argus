# M455 结果：Scribus 最佳配方检查点 live 10 任务验证 **455-ok**——dense+wd01+lr3e-4 bs64 seed0 检查点在 live 10/10 strong（14 步，0 误差），离线收益成功迁移到真实 Scribus 任务

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0 cap null）　预注册：`M455_PREREG.md`（455-ok = 10 任务完成且 live strong：n_success≥8 且 restored_ok；partial 6–7 或恢复不满足；fail <6）
> 成本：**0 训练、0 采集**（live 评测 10 任务；墙钟 129.2s ≈ 2.2 分钟）。

---

## 1. 结果（Scribus live 协议同 M406/M404：headless Scribus Scripter 生成 10 个新 1 页 1 红矩形 SLA seed13，排除 M404 训练配对；GUI 启动 → handle_dialogs → white page 检测 → focus_scribus → red detect area≥5000 → click red center → 选区校验 Right1+CtrlS/Left1+CtrlS 重试≤3 → 策略循环 ≤8 步 392×248 截图 + target/400 → pred_x → dose=clamp(round(target−pred_x),−15,15) → 右/左方向键 → Ctrl+S 1.0s → SLA page0 相对 x 解析；success |x−target|≤1.0）

- 检查点：`artifacts/computer_use/m5v/sprint_m437_ablation/scribus_v1_dense_wd01_bestlr_bs64_m451.pt`（M451 bs64，dense+AdamW wd0.1+lr3e-4，x_norm 400，离线 holdout x MAE **0.0931**、exact/near 1.0）。

| task | start_x | target_x | reset | red | selection | steps | final_x | final_err | success |
|---:|---:|---:|---|---|---|---:|---:|---:|---|
| 01 | 90 | 76 | ok | ok | ok(1) | 1 | 76.0 | 0.0 | True |
| 02 | 190 | 178 | ok | ok | ok(1) | 1 | 178.0 | 0.0 | True |
| 03 | 81 | 55 | ok | ok | ok(1) | 2 | 55.0 | 0.0 | True |
| 04 | 57 | 49 | ok | ok | ok(1) | 1 | 49.0 | 0.0 | True |
| 05 | 214 | 200 | ok | ok | ok(1) | 2 | 200.0 | 0.0 | True |
| 06 | 134 | 124 | ok | ok | ok(1) | 1 | 124.0 | 0.0 | True |
| 07 | 94 | 84 | ok | ok | ok(1) | 1 | 84.0 | 0.0 | True |
| 08 | 91 | 111 | ok | ok | ok(1) | 2 | 111.0 | 0.0 | True |
| 09 | 59 | 89 | ok | ok | ok(1) | 2 | 89.0 | 0.0 | True |
| 10 | 115 | 127 | ok | ok | ok(1) | 1 | 127.0 | 0.0 | True |

- **Summary**：`n=10, success=10, restored_ok=true, resets_ok=10, selection_ok=10, remaining_pids=[], total_steps=14, verdict=strong`；QGIS 规范恢复校验通过（scale/extent 精确）。
- **判定 455-ok**：10 任务完成且 live **strong**（10/10，14 步 ≈ 1.4 步/任务、0 误差；对照 M406/M407/M408 旧 v1 检查点 30/30、36 步）。
- **结论**：M451 Scribus dense+wd01+lr3e-4 bs64 检查点从离线 0.0931/1.0/1.0 成功迁移到 live 10/10 strong；训练冲刺配方在 Scribus 上得到 live 验证。
- 结果 JSON：`results/computer_use/m455_scribus_best_live_eval.json`。

## 2. 边界

- 单次 10 任务 live（seed13，同 M406 协议/同分布）；0 采集；未改其它类别。

## 3. 下一步（`M456`：Blender 最佳配方检查点 live 10 任务验证——dense+wd01+lr3e-4 400ep seed0；0 训练/0 采集）

- 预注册草案：沿用 M413/M414/M415 的 Blender live 协议（10 个新任务，同分布；headless Blender Python 生成 .blend/读取 location.x；GUI 启动 → focus → 选区校验/箭头键 → 策略循环 ≤8 步 392×248 截图 + target/20 → pred_x → dose=clamp(round(target−pred_x),−8,8) → 右/左方向键 → headless 读 location.x；success |x−target|≤1.0），仅替换检查点为 `blender_v1_dense_wd01_m447.pt`（M447 dense+wd01，离线 x MAE 0.0003 exact/near 1.0）；**判定 456-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok）**；结果 `results/computer_use/m456_blender_best_live_eval.json` + `M456_RESULTS.md`；0 训练/0 采集；stop_rule ≤15 分钟、仅临时 scratch、只杀自己 pid、QGIS 规范恢复。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M455：Scribus 最佳配方检查点（dense+wd01+lr3e-4 bs64）live 10 任务 **455-ok**（10/10 strong、14 步、0 误差、restored_ok、QGIS 规范恢复；0 训练/0 采集）；下一步 M456 Blender 最佳配方检查点 live 10 任务 |
