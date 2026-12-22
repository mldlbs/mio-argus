# M456 结果：Blender 最佳配方检查点 live 10 任务验证 **fail（按预注册判定）**——策略 9/9 选中任务全部 0 误差、11 步；但 task2 选区交互失败（selection 9/10）导致 restored_ok=false

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0 cap null）　预注册：`M456_PREREG.md`（456-ok = 10 任务完成且 live strong：n_success≥8 且 restored_ok；partial 6–7 或恢复不满足；fail <6 或无法完成）
> 成本：**0 训练、0 采集**（live 评测 10 任务；墙钟 423.9s ≈ 7.1 分钟）。

---

## 1. 结果（Blender live 协议同 M413/M411：headless Blender 生成 10 个新 .blend（magenta ProbeCube），排除 M411 训练配对；GUI 启动 → MoveWindow [120,80,1800,1050] → focus → click empty 关闭 splash → magenta detect → 选区校验 G X 1 Enter / G X -1 Enter 重试≤3 → 策略循环 ≤8 步 392×248 截图 + target/20 → pred_x → dose=clamp(round(target−pred_x),−8,8) → G X int Enter → Ctrl+S → headless 读 location.x；success |x−target|≤0.25）

- 检查点：`artifacts/computer_use/m5v/sprint_m437_ablation/blender_v1_dense_wd01_m447.pt`（M447 dense+wd01 seed0，x_norm 20，离线 holdout x MAE 0.0003、exact/near 1.0）。

| task | start_x | target_x | reset | magenta | selection | steps | final_x | final_err | success |
|---:|---:|---:|---|---|---|---:|---:|---:|---|
| 01 | -1 | -7 | ok | ok | ok(2) | 1 | -7.0 | 0.0 | True |
| 02 | -5 | -7 | ok | ok | **失败**（click 后 x 不变，第3次 magenta_not_detected） | 0 | None | None | False |
| 03 | 0 | 8 | ok | ok | ok(1) | 1 | 8.0 | 0.0 | True |
| 04 | 5 | -7 | ok | ok | ok(1) | 2 | -7.0 | 0.0 | True |
| 05 | 5 | 8 | ok | ok | ok(2) | 1 | 8.0 | 0.0 | True |
| 06 | 2 | -5 | ok | ok | ok(2) | 1 | -5.0 | 0.0 | True |
| 07 | 0 | -7 | ok | ok | ok(2) | 1 | -7.0 | 0.0 | True |
| 08 | 6 | -1 | ok | ok | ok(2) | 2 | -1.0 | 0.0 | True |
| 09 | 1 | -6 | ok | ok | ok(2) | 1 | -6.0 | 0.0 | True |
| 10 | 0 | -5 | ok | ok | ok(1) | 1 | -5.0 | 0.0 | True |

- **Summary**：`n=10, success=9, restored_ok=false, resets_ok=10, selection_ok=9, remaining_pids=[], total_steps=11, verdict=fail`；QGIS 规范恢复通过（qgis_minimized=true、qgis_restored=true、scale/extent 精确）；无残留 Blender pid。
- **判定按预注册 = fail**：尽管策略在 9 个选中任务上 **9/9 成功、全部 0 误差、11 步（1.2 步/任务）**（离线 0.0003 迁移看起来成立），但 task2 的**选区点击交互失败**（click [771,492] 两次后 location.x 未变化，第三次 magenta_not_detected）使 selection_ok=9/10 → restored_ok=false → 预注册规则判 fail（非策略性能失败）。
- **诊断**：task2 的 magenta 检测框 (594,350,114,124) 中心点击未选中 ProbeCube，重试时 magenta 消失（可能遮挡/焦点/视图变化）；需在选区校验阶段加入**每次重试重新检测 magenta + 延迟确认 + 重算点击中心**，或对 selection 失败任务单独重试。
- 结果 JSON：`results/computer_use/m456_blender_best_live_eval.json`。

## 2. 边界

- 单次 10 任务 live（seed17，同 M413 协议）；0 采集；失败为选区交互/恢复条件（task2），不是策略推理失败；按预注册记 fail，不粉饰。

## 3. 下一步（`M457`：Blender best-recipe live 重试（修复选区点击）——同一检查点/同协议；0 训练/0 采集）

- 预注册草案：同一检查点 `blender_v1_dense_wd01_m447.pt`、同一 10 任务 seed17 协议，但选区校验改为：每次尝试前重新截图 detect magenta、点击前 0.3s 悬停、点击后等待 0.6s、重算中心；最多 5 次；其余策略循环不变；**判定 457-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok）**；保存 `results/computer_use/m457_blender_best_live_retry.json` + `M457_RESULTS.md`；0 训练/0 采集；stop_rule ≤15 分钟、QGIS 规范恢复、只杀自己 pid。若再失败则记录 blocker 并按 §5 降级/换路（不第三次重试同一动作）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M456：Blender 最佳配方检查点 live 10 任务 **fail（预注册）**（9/10 成功、策略 9/9 选中任务 0 误差 11 步；task2 选区交互失败 selection 9/10 → restored_ok=false；QGIS 恢复/无残留通过；0 训练/0 采集）；下一步 M457 修复选区点击重试 |
