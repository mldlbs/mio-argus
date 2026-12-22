# M457 结果：Blender 最佳配方检查点 live 重试 **457-ok**——修复选区点击后 live 10/10 strong（12 步，0 误差），离线收益迁移成立

> 日期：2026-12-22（今日训练 179.1/600 分钟；采集 0 cap null）　预注册：`M457_PREREG.md`（457-ok = 10 任务完成且 live strong：n_success≥8 且 restored_ok；partial 6–7 或恢复不满足；fail <6 或选区仍失败）
> 成本：**0 训练、0 采集**（live 评测 10 任务；墙钟 342.3s ≈ 5.7 分钟）。

---

## 1. 结果（同 M456 检查点/协议：`blender_v1_dense_wd01_m447.pt`，M447 dense+wd01 seed0，x_norm 20，离线 holdout x MAE 0.0003、exact/near 1.0；10 任务 seed17 排除 M411 训练配对；**选区修复**：每次尝试 Esc 清模式 → 重检 magenta → 悬停 0.3s → 点击中心 → 等 0.6s → G X delta Enter → 读 location.x，最多 5 次；策略循环不变）

| task | start_x | target_x | reset | magenta | selection | steps | final_x | final_err | success |
|---:|---:|---:|---|---|---|---:|---:|---:|---|
| 01 | -1 | -7 | ok | ok | ok | 1 | -7.0 | 0.0 | True |
| 02 | -5 | -7 | ok | ok | ok | 1 | -7.0 | 0.0 | True |
| 03 | 0 | 8 | ok | ok | ok | 1 | 8.0 | 0.0 | True |
| 04 | 5 | -7 | ok | ok | ok | 2 | -7.0 | 0.0 | True |
| 05 | 5 | 8 | ok | ok | ok | 1 | 8.0 | 0.0 | True |
| 06 | 2 | -5 | ok | ok | ok | 1 | -5.0 | 0.0 | True |
| 07 | 0 | -7 | ok | ok | ok | 1 | -7.0 | 0.0 | True |
| 08 | 6 | -1 | ok | ok | ok | 2 | -1.0 | 0.0 | True |
| 09 | 1 | -6 | ok | ok | ok | 1 | -6.0 | 0.0 | True |
| 10 | 0 | -5 | ok | ok | ok | 1 | -5.0 | 0.0 | True |

- **Summary**：`n=10, success=10, restored_ok=true, resets_ok=10, selection_ok=10, remaining_pids=[], total_steps=12, verdict=strong`；QGIS 规范恢复校验通过（scale/extent 精确）。
- **判定 457-ok**：10 任务完成且 live **strong**（10/10，12 步 ≈ 1.2 步/任务、0 误差；task2 选区修复后一次通过；对照 M413/M414/M415 旧 v1 检查点 30/30、34 步）。
- **结论**：M456 的失败确认为选区点击交互（非策略推理）；修复后 Blender dense+wd01 检查点 live 10/10 strong，离线 0.0003/exact/near 1.0 迁移成立。三类别最佳配方 live 均已验证（GIMP 10/10、Scribus 10/10、Blender 10/10），剩 Inkscape。
- 结果 JSON：`results/computer_use/m457_blender_best_live_retry.json`。

## 2. 边界

- 单次 10 任务 live（seed17，同 M413 协议/同分布）；0 采集；选区修复仅改交互（Esc/悬停/等待/重检/最大 5 次），未改策略或判定。

## 3. 下一步（`M458`：Inkscape 最佳配方检查点 live 10 任务验证——dense+wd01+lr3e-4 bs32 seed0；0 训练/0 采集）

- 预注册草案：沿用 M397/M398/M399 的 Inkscape live 协议（10 个新任务，同分布；headless Inkscape/SVG 生成/读 x；GUI 启动 → focus → selection 校验 → 策略循环 ≤8 步 392×248 截图 + target/400 → pred_x → dose=clamp(round((target−pred_x)/step),−15,15) → 右/左方向键 → Ctrl+S → 读 offset；success |x−target|≤tol），仅替换检查点为 `inkscape_v7_dense_wd01_bestlr_bs32_m451.pt`（M451 bs32，离线 1.9165，exact 0.6977/near 0.625；Inkscape 方差大，live 判定以实测为准）；**判定 458-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok）**；结果 `results/computer_use/m458_inkscape_best_live_eval.json` + `M458_RESULTS.md`；0 训练/0 采集；stop_rule ≤15 分钟、QGIS 规范恢复、只杀自己 pid。
- 之后（纠偏计划，不再做离线超参消融）：M459 用**第二个独立留出/新任务集**检验四个 best 检查点（避免单一留出选择偏差）；M460 用最终检查点**复测推理成本**；然后回主命题整理对照表。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M457：Blender 最佳配方检查点 live 重试 **457-ok**（10/10 strong、12 步、0 误差、restored_ok、QGIS 规范恢复；选区修复后 task2 通过；0 训练/0 采集）；下一步 M458 Inkscape 最佳配方检查点 live 10 任务 |
