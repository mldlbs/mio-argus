# M405 结果：Scribus 像素策略 v1 离线训练 **learnable**——held-out x MAE **0.1479 pt**，dose exact **1.0**、hit±1 1.0、near_target_exact **1.0**、no_op_precision/recall **1.0/1.0**（10/10 截图全对）

> 日期：2026-12-21（今日训练 0/600、采集 2 cap null）　预注册：`M405_PREREG.md`（learnable = x MAE ≤1.0 pt 且 dose exact ≥0.80；partial = x MAE ≤2.0 pt 或 dose hit±1 ≥0.70；fail 其他）
> 成本：**0 采集、1 次训练计 1.2 训练分钟**（GPU 73.23s / 总 75.0s）；今日训练预算 **1.2/600 分钟**、采集 **2（无上限）**。

---

## 1. 结果（M404 Scribus v1 数据：30 valid tasks/46 步/46 张 392×248 PNG；train 24 tasks→**551 扩展配对**（orig + x_before±{6,12,18,24,30} + near {−6,−4,−2,0,2,4,6}，∈[12,236]），固定留出 task%5==0 6 tasks→**157 配对**（near 70、orig 10）；`PixelPolicyInkscapeXOnly` 127,009 参数；loss 1000·MSE(x/400)；seed0 lr3e-4 余弦 400 epochs batch32 grad clip5；无合成图像）

| 指标（固定留出集 157 配对 / 10 截图 / 6 tasks） | 值 |
|---|---:|
| x MAE（pt） | **0.1479** |
| dose exact | **1.0000** |
| dose hit±1 | **1.0000** |
| near_target_exact（n=70） | **1.0000** |
| zero_true / zero_pred | 10 / 10 |
| no_op_precision / recall | **1.0000 / 1.0000** |
| orig-only（n=10）x MAE / dose exact | 0.144 pt / 1.0 |

- **预注册判定 learnable**（x MAE 0.1479 ≤1.0 且 dose exact 1.0 ≥0.80）。训练 loss 40.89→0.00001（拟合充分）。
- **逐截图**：10/10 截图 dose_exact=1.0、near_exact=1.0、no_op_precision=1.0（x MAE 0.021–0.442 pt）。
- **逐 task**：6/6 留出 task（5/10/15/20/25/30）dose_exact=1.0、near_target_exact=1.0、no_op_precision=1.0（x MAE 0.052–0.341 pt）。
- **距离分桶**：0（n=10）、1–4（n=40）、5–8（n=22）、9–16（n=23）、17–30（n=62）全部 dose_exact=1.0 / hit±1=1.0 / x MAE 0.138–0.161 pt；零动作桶 10/10 精确。
- 保存 `artifacts/computer_use/m5v/sprint3_scribus_v1/policy_scribus_v1_m405.pt` + `results/computer_use/m405_scribus_policy_v1.json`；0 采集；1 训练（train_runs_today 1、train_minutes_today 1.2、capability runs 18）。

## 2. 边界

- 离线固定留出集（157 配对/10 截图/6 tasks）；0 live；0 采集；不宣称 live/跨应用/成本；不重训 Florence。

## 3. 下一步（`M406`：Scribus 策略 v1 live 像素-only 评测——10 新任务 seed 13；0 训练/0 采集）

- 预注册草案：策略 `policy_scribus_v1_m405.pt`（127,009 参数，x_norm=400，step 1.0 pt，tol ±1.0，max_keys 15；M405 learnable 校验）；10 新 tasks seed 13（同 M404 规则 start∈[24,216]、k∈±{6..30 even}、target∈[12,236]；排除 M404 seed12 全部对）；单次 headless Scribus Scripter 生成 10 个全新 1 页 1 红矩形 SLA；逐 task：启动 Scribus（QGIS 最小化）→ 处理模态 → 等白页 → `focus_window_no_restore` → 红域检测（最多 4 次重试）→ 点击红域中心 → 选中校验（Right1 +1.0/Left1 回起点，最多 3 次）→ 策略闭环 ≤8 步：392×248 窗口截图 + target_x/400 → pred_x → dose=clamp(round(target_x−pred_x),−15,15) → 方向键 → Ctrl+S 1.0s → 解析 SLA 页内 x；|x−target|≤1.0 成功停；每 task 清理 pid+子进程；结束恢复 QGIS 并 bridge 核对 canonical；**strong ≥8/10 成功且 10/10 reset/选中/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集（不保存截图）；live 单独报告。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M405：Scribus 像素策略 v1 离线训练 **learnable**（551 训练对/157 留出对/10 截图；127,009 参数；GPU 73.23s 计 1.2 分钟；0 采集）——x MAE 0.1479 pt、dose exact 1.0、hit±1 1.0、near_target_exact 1.0、no_op_precision/recall 1.0/1.0；逐截图/逐 task/距离分桶全部 1.0；下一步 M406 Scribus 策略 v1 live 评测 seed13 |
