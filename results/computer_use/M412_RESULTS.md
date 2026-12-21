# M412 结果：Blender 像素策略 v1 离线训练 **learnable**——held-out x MAE **0.0013 单位**，dose exact **1.0**、hit±1 1.0、near_target_exact **1.0**、no_op_precision/recall **1.0/1.0**（6/6 截图全对）

> 日期：2026-12-21（今日训练 1.2/600、采集 3 cap null）　预注册：`M412_PREREG.md`（learnable = x MAE ≤0.5 单位 且 dose exact ≥0.80；partial = x MAE ≤1.0 单位 或 dose hit±1 ≥0.70；fail 其他）
> 成本：**0 采集、1 次训练计 0.7 训练分钟**（GPU 39.94s / 总 41.6s）；今日训练预算 **1.9/600 分钟**、采集 **3（无上限）**。

---

## 1. 结果（M411 Blender v1 数据：30 valid tasks/32 步/32 张 392×248 PNG；train 24 tasks→**298 扩展配对**（orig + x_before±{3,4,5,6,8} + near {−2,−1,0,1,2}，∈[−8,8]），固定留出 task%5==0 6 tasks→**68 配对**（near 30、orig 6）；`PixelPolicyInkscapeXOnly` 127,009 参数；loss 1000·MSE(x/20)；seed0 lr3e-4 余弦 400 epochs batch32 grad clip5；无合成图像）

| 指标（固定留出集 68 配对 / 6 截图 / 6 tasks） | 值 |
|---|---:|
| x MAE（单位） | **0.0013** |
| dose exact | **1.0000** |
| dose hit±1 | **1.0000** |
| near_target_exact（n=30） | **1.0000** |
| zero_true / zero_pred | 6 / 6 |
| no_op_precision / recall | **1.0000 / 1.0000** |
| orig-only（n=6）x MAE / dose exact | 0.001 / 1.0 |

- **预注册判定 learnable**（x MAE 0.0013 ≤0.5 且 dose exact 1.0 ≥0.80）。训练 loss 26.69→0.00000。
- **逐截图**：6/6 截图 dose_exact=1.0、near_exact=1.0、no_op_precision=1.0（x MAE 0.000–0.003 单位）。
- **逐 task**：6/6 留出 task（5/10/15/20/25/30）dose_exact=1.0、near_target_exact=1.0、no_op_precision=1.0（x MAE 0.000–0.003）。
- **距离分桶**：0（n=6）、1–2（n=24）、3–4（n=21）、5–8（n=17）全部 dose_exact=1.0 / hit±1=1.0 / x MAE 0.001；零动作桶 6/6 精确。
- 保存 `artifacts/computer_use/m5v/sprint3_blender_v1/policy_blender_v1_m412.pt` + `results/computer_use/m412_blender_policy_v1.json`；0 采集；1 训练（train_runs_today 2、train_minutes_today 1.9、capability runs +1）。

## 2. 边界

- 离线固定留出集（68 配对/6 截图/6 tasks）；0 live；0 采集；不宣称 live/跨应用/成本；不重训 Florence。

## 3. 下一步（`M413`：Blender 策略 v1 live 像素-only 评测——10 新任务 seed 17；0 训练/0 采集）

- 预注册草案：策略 `policy_blender_v1_m412.pt`（127,009 参数，x_norm=20，tol ±0.25，max_units 8；M412 learnable 校验）；10 新 tasks seed 17（同 M411 规则 start∈[-6,6] int、k∈±{2,3,4,5,6,7,8,10,12}、target∈[-8,8]；排除 M411 seed16 全部 30 对）；单次 headless Blender 生成 10 个全新 `.blend`（品红 ProbeCube 位于 start_x）；逐 task：启动 Blender GUI → MoveWindow [120,80,1800,1050] → 点击空白关闭启动页 → 品红检测 → 点击中心 → 选中校验 `G X 1 Enter`/`G X -1 Enter`（最多 3 次重试）→ 策略闭环 ≤8 步：392×248 窗口截图（不保存）+ target_x/20 → pred_x → dose=clamp(round(target_x−pred_x),−8,8) → `G X <signed int> Enter`（按键重试最多 3 次）→ Ctrl+S 1.4s → headless 读取 `ProbeCube.location.x`；|x−target|≤0.25 成功停；每 task 清理 pid+子进程；结束恢复 QGIS canonical；**strong ≥8/10 成功且 10/10 reset/选中/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集（不保存截图）；live 单独报告。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M412：Blender 像素策略 v1 离线训练 **learnable**（298 训练对/68 留出对/6 截图；127,009 参数；GPU 39.94s 计 0.7 分钟；0 采集）——x MAE 0.0013 单位、dose exact 1.0、hit±1 1.0、near_target_exact 1.0、no_op_precision/recall 1.0/1.0；逐截图/逐 task/距离分桶全部 1.0；下一步 M413 Blender 策略 v1 live 评测 seed17 |
