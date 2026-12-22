# M454 结果：GIMP 最佳配方检查点 live 10 任务验证 **454-ok**——dense+wd01+lr1e-3 seed2 检查点在 live 10/10 strong（17 步，0 误差），离线收益成功迁移到真实 GIMP 任务

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0 cap null）　预注册：`M454_PREREG.md`（454-ok = 10 任务完成且 live strong：n_success≥8 且 restored_ok；partial 6–7 或恢复不满足；fail <6）
> 成本：**0 训练、0 采集**（live 评测 10 任务；墙钟 418.5s ≈ 7.0 分钟）。

---

## 1. 结果（GIMP live 协议同 M422：headless GIMP Python 生成 10 个新 XCF seed21，排除 M420 训练配对；GUI 启动 → MoveWindow [120,80,1800,1050] → focus → red detect → Move tool (32,103) → click red center → 选区校验 Right1/Left1 → 策略循环 ≤8 步 392×248 截图 + target/400 → pred_x → dose=clamp(round(target−pred_x),−15,15) → 右/左方向键 dose → Ctrl+S 1.8s → headless XCF 读偏移；success |x−target|≤1.0；**仅替换检查点**）

- 检查点：`artifacts/computer_use/m5v/sprint_m437_ablation/gimp_v1_dense_wd01_bestlr_s2_m450.pt`（M450 seed2，dense+AdamW wd0.1+lr1e-3，x_norm 400，离线 holdout x MAE **0.0714**、exact/near 1.0）。

| task | start_x | target_x | reset | red | selection | steps | final_x | final_err | success |
|---:|---:|---:|---|---|---|---:|---:|---:|---|
| 01 | 66 | 84 | ok | ok | ok | 2 | 84.0 | 0.0 | True |
| 02 | 186 | 200 | ok | ok | ok | 1 | 200.0 | 0.0 | True |
| 03 | 79 | 109 | ok | ok | ok | 2 | 109.0 | 0.0 | True |
| 04 | 155 | 145 | ok | ok | ok | 1 | 145.0 | 0.0 | True |
| 05 | 24 | 30 | ok | ok | ok | 1 | 30.0 | 0.0 | True |
| 06 | 173 | 155 | ok | ok | ok | 2 | 155.0 | 0.0 | True |
| 07 | 61 | 31 | ok | ok | ok | 2 | 31.0 | 0.0 | True |
| 08 | 83 | 55 | ok | ok | ok | 2 | 55.0 | 0.0 | True |
| 09 | 135 | 163 | ok | ok | ok | 2 | 163.0 | 0.0 | True |
| 10 | 181 | 161 | ok | ok | ok | 2 | 161.0 | 0.0 | True |

- **Summary**：`n=10, success=10, restored_ok=true, resets_ok=10, selection_ok=10, remaining_pids=[], total_steps=17, verdict=strong`；QGIS 规范恢复校验通过（scale/extent 精确）。
- **判定 454-ok**：10 任务完成且 live **strong**（10/10，17 步，0 剩余 GIMP pid；对照 M422/M423/M424 旧 v1 检查点 3×10 任务 30/30、37 步——新检查点本次 10 任务 17 步，平均 1.7 步/任务）。
- **结论**：M450 的 dense+wd01+lr1e-3 GIMP 检查点从离线完美 holdout（0.0714/1.0/1.0）成功迁移到 live 10/10 strong；训练冲刺配方改进在 GIMP 上得到 live 验证。
- 结果 JSON：`results/computer_use/m454_gimp_best_live_eval.json`。

## 2. 边界

- 单次 10 任务 live（seed21，同 M422 协议/同分布）；0 采集；未改 QGIS 之外的其它类别；live 强判定含 reset/selection/残留/QGIS 恢复条件。

## 3. 下一步（`M455`：Scribus 最佳配方检查点 live 10 任务验证——dense+wd01+lr3e-4 bs64 seed0；0 训练/0 采集）

- 预注册草案：沿用 M406/M407/M408 的 Scribus live 协议（10 个新任务，同分布；headless Scribus 生成/验证；GUI 启动 → focus_scribus titlebar 修正 → red detect → Move/选区校验 → 策略循环 ≤8 步 392×248 截图 + target/400 → pred_x → dose=clamp(round((target−pred_x)/1.0),−15,15) → 右/左方向键 → Ctrl+S → headless 读偏移；success |x−target|≤1.0），仅替换检查点为 `scribus_v1_dense_wd01_bestlr_bs64_m451.pt`（M451 bs64，离线 0.0931/1.0/1.0）；**判定 455-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok）**；结果 `results/computer_use/m455_scribus_best_live_eval.json` + `M455_RESULTS.md`；0 训练/0 采集；stop_rule ≤15 分钟、仅临时 scratch、只杀自己 pid、QGIS 规范恢复。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M454：GIMP 最佳配方检查点（dense+wd01+lr1e-3 seed2）live 10 任务 **454-ok**（10/10 strong、17 步、0 误差、restored_ok、QGIS 规范恢复；0 训练/0 采集）；下一步 M455 Scribus 最佳配方检查点 live 10 任务 |
