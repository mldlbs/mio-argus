# M458 结果：Inkscape 最佳配方检查点 live 10 任务验证 **458-ok**——dense+wd01+lr3e-4 bs32 seed0 检查点在 live 10/10 strong（18 步，5 任务误差 2.0 内），离线检查点迁移成立

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0 cap null）　预注册：`M458_PREREG.md`（458-ok = 10 任务完成且 live strong：n_success≥8 且 restored_ok）
> 成本：**0 训练、0 采集**（live 评测 10 任务；墙钟 182.5s ≈ 3.0 分钟）。

---

## 1. 结果（Inkscape live 协议同 M397/M395：explicit fullscreen + '5' 视口校准（red area 200000–350000），10 个新任务 seed4252 排除 280 个历史配对；SVG 模板 1 红矩形 + 1 蓝圆；fullscreen 确保 ≥2500×1350 → focus_window_no_restore → blank click → '5' → 校准 → 选区校验 Right1/Left1 重试≤3 → 策略循环 ≤8 步 392×248 截图 + target/400 → pred_x → dose=signed_dose（step 2.0、±15）→ 右/左方向键 → Ctrl+S → parse rect@x；success |x−target|≤2.0）

- 检查点：`artifacts/computer_use/m5v/sprint_m437_ablation/inkscape_v7_dense_wd01_bestlr_bs32_m451.pt`（M451 bs32，dense+AdamW wd0.1+lr3e-4，x_norm 400，离线 holdout x MAE 1.9165、exact 0.6977、near 0.625）。

| task | start_x | target_x | calib | selection | steps | final_x | final_err | success |
|---:|---:|---:|---|---|---:|---:|---:|---|
| 01 | 163 | 103 | ok | ok | 2 | 103.0 | 0.0 | True |
| 02 | 107 | 151 | ok | ok | 2 | 153.0 | 2.0 | True |
| 03 | 164 | 188 | ok | ok | 1 | 188.0 | 0.0 | True |
| 04 | 57 | 13 | ok | ok | 2 | 13.0 | 0.0 | True |
| 05 | 181 | 165 | ok | ok | 1 | 165.0 | 0.0 | True |
| 06 | 31 | 15 | ok | ok | 1 | 15.0 | 0.0 | True |
| 07 | 25 | 81 | ok | ok | 2 | 83.0 | 2.0 | True |
| 08 | 20 | 40 | ok | ok | 2 | 42.0 | 2.0 | True |
| 09 | 95 | 43 | ok | ok | 2 | 43.0 | 0.0 | True |
| 10 | 106 | 54 | ok | ok | 3 | 56.0 | 2.0 | True |

- **Summary**：`n=10, success=10, restored_ok=true, resets_ok=10, remaining_pids=[], viewport_calibration_ok=10, total_steps=18, verdict=strong`；QGIS 规范恢复校验通过（scale/extent 精确）。
- **判定 458-ok**：10 任务完成且 live **strong**（10/10，18 步 ≈ 1.8 步/任务；5 个任务在 TOL=2.0 内、5 个 0 误差；对照 M397/M398/M399 旧 v7 检查点 30/30、43 步）。
- **结论**：M451 Inkscape dense+wd01+lr3e-4 bs32 检查点 live 10/10 strong，四类别最佳配方检查点 live 全部验证完成（GIMP M454 10/10、Scribus M455 10/10、Blender M457 10/10、Inkscape M458 10/10）。
- 结果 JSON：`results/computer_use/m458_inkscape_best_live_eval.json`。

## 2. 边界

- 单次 10 任务 live（seed4252，同 M397 协议/同分布）；0 采集；TOL=2.0（Inkscape 步长 2.0 units）；误差 2.0 的任务均为 1 步差（策略正常收敛）。

## 3. 下一步（`M459`：最佳配方独立折验证——换留出折 task%5==2 重训 4 类别；0 采集）

- 预注册草案（纠偏：地址单一留出集选择偏差）：四类别用**推荐配方**（dense 配对 + AdamW wd0.1 + 每类别最佳 lr：Inkscape/Scribus/Blender 3e-4、GIMP 1e-3；400 epochs batch32 clip5 GPU；seed0），但**留出折改为 task%5==2**（折0 任务全部回到训练集），在折2 上评估（x MAE/dose exact/hit±1/near_target_exact/no_op，expanded 评估配对）；4 类别 × 1 次 = **4 次训练**（预计 ~9 分钟 GPU）；保存检查点 `sprint_m437_ablation/{cat}_fold2_bestlr_m459.pt` + `results/computer_use/m459_independent_fold_validation.json` + `M459_RESULTS.md`；**判定 459-ok = 4 次训练完成且折2 指标完整**；对照折0 指标（M447/M449/M450/M451）判断选择偏差。
- 之后 M460：用最终 best 检查点复测推理成本；不再增加离线超参消融。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M458：Inkscape 最佳配方检查点（dense+wd01+lr3e-4 bs32）live 10 任务 **458-ok**（10/10 strong、18 步、0–2.0 误差、restored_ok、QGIS 规范恢复；0 训练/0 采集）；四类别 best 检查点 live 全部完成；下一步 M459 独立折验证（task%5==2） |
