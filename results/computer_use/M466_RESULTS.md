# M466 结果：Blender z 轴策略 v1 live 10 任务验证 **466-ok**——10/10 strong、11 步、0 误差、restored_ok、QGIS 恢复；第二任务模板 pipeline（probe→collect→train→live）闭环完成

> 日期：2026-12-22（今日训练 188.6/600 分钟；采集 1、cap null）　预注册：`M466_PREREG.md`（466-ok = 10 任务完成且 live strong：n_success≥8 且 restored_ok；partial 6–7；fail <6 或无法完成）
> 成本：**0 训练、0 采集**（live 评测 10 任务；墙钟 328.3s ≈ 5.5 分钟）。

---

## 1. 结果（z 协议同 M464：10 个新 z 任务 seed25，排除 M464 配对；ortho_scale 16.0；ProbeCube @ (0,0,start_z) → target_z；GUI focus/关 splash → magenta 检测 → 选区校验 G Z 1/−1（Esc/重检/悬停/最多 5 次）→ 策略循环 ≤8 步：392×248 截图 + target_z/20 → pred_z → dose=clamp(round(target_z−pred_z),−8,8) → `G Z dose Enter`+Ctrl+S → headless 校验 location.z；success |z−target|≤0.25；检查点 `policy_blender_z_v1_m465.pt`，x_norm 20）

| task | start_z | target_z | selection | steps | final_z | final_err | success |
|---:|---:|---:|---|---:|---:|---:|---|
| 1 | 2 | 0 | ok | 1 | 0.0 | 0.0 | True |
| 2 | 0 | 2 | ok | 1 | 2.0 | 0.0 | True |
| 3 | 2 | −1 | ok | 1 | −1.0 | 0.0 | True |
| 4 | 4 | −6 | ok | 2 | −6.0 | 0.0 | True |
| 5 | 1 | −4 | ok | 1 | −4.0 | 0.0 | True |
| 6 | −3 | 2 | ok | 1 | 2.0 | 0.0 | True |
| 7 | 3 | 5 | ok | 1 | 5.0 | 0.0 | True |
| 8 | 0 | −4 | ok | 1 | −4.0 | 0.0 | True |
| 9 | −2 | −5 | ok | 1 | −5.0 | 0.0 | True |
| 10 | −1 | −5 | ok | 1 | −5.0 | 0.0 | True |

- **Summary**：`n=10, success=10, restored_ok=true, resets_ok=10, selection_ok=10, remaining_pids=[], total_steps=11, verdict=strong`；QGIS canonical 恢复校验通过（scale/extent 精确）。
- **判定 466-ok**：10 任务完成且 live **strong**（10/10，11 步 ≈ 1.1 步/任务、0 误差；4×6 远距离任务 1–2 步精确）。
- **结论**：第二任务模板（竖直 z 轴）完成完整 pipeline：M463 probe（链路）→ M464 collect（30 任务/31 步）→ M465 train（127,009 参数离线完美）→ M466 live **10/10 strong**；证明同款 127k 像素策略范式可学并 live 迁移到**第二任务类型**，首个实质回应“任务族单一”纠偏。
- 结果 JSON：`results/computer_use/m466_blender_z_live_eval.json`。

## 2. 边界

- 单次 10 任务 live（seed25，z 模板，同 M464 协议）；小样本（10 任务/11 步）；0 训练/0 采集；z 策略为单独训练的模板专用策略（非与 x 模板共享的单一策略）；不宣称跨模板零样本迁移。

## 3. 下一步（`M467`：Blender 多模板联合单策略探针——同一 127k 策略联合训练 x（M411）+ z（M464）两模板；1 次训练，0 采集）

- 预注册草案：数据合并 `sprint3_blender_v1/manifest.json`（x 模板，x_norm 20、step 1.0、max_keys 8、bounds [−8,8]）与 `sprint3_blender_z_v1/manifest.json`（z 模板，x_norm 20、step 1.0、max_keys 8、bounds [−6,6]）；各自 dense 训练配对/expanded 留出 task%5==0（分别评估）；单一 `PixelPolicyInkscapeXOnly` 127,009 参数在合并训练集上训练 400 epochs batch32 clip5 AdamW wd0.1 lr3e-4 GPU seed0（1 次训练，预计 ~1.5–2 分钟 GPU）；报告 x 留出与 z 留出各自 x MAE/dose exact/hit±1/near/no_op；**判定 467-ok = 联合训练完成且两模板留出指标完整**（若两模板均保持高分则支持单策略多模板；若互相干扰则记录为边界）；保存 `artifacts/computer_use/m5v/sprint3_blender_v1/policy_blender_xz_joint_m467.pt` + `results/computer_use/m467_blender_xz_joint_policy.json` + `M467_RESULTS.md`；0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M466：Blender z 轴策略 v1 live 10 任务 **466-ok**（10/10 strong、11 步、0 误差、restored_ok、QGIS 恢复；第二任务模板 pipeline 闭环；0 训练/0 采集）；下一步 M467 x+z 多模板联合单策略探针 |
