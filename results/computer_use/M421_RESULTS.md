# M421 结果：GIMP 像素策略 v1 离线训练 **learnable**——held-out x MAE **0.3002 px**，dose exact **0.879**、hit±1 1.0、near_target_exact **0.8028**、no_op_precision/recall **1.0/0.8**（8/10 截图 exact 1.0，2/10 截图弱）

> 日期：2026-12-21（今日训练 1.9/600、采集 4 cap null）　预注册：`M421_PREREG.md`（learnable = x MAE ≤1.0 px 且 dose exact ≥0.80；partial = x MAE ≤2.0 px 或 dose hit±1 ≥0.70；fail 其他）
> 成本：**0 采集、1 次训练计 1.2 训练分钟**（GPU 73.37s / 总 75.2s）；今日训练预算 **3.1/600 分钟**、采集 **4（无上限）**。

---

## 1. 结果（M420 GIMP v1 数据：30 valid tasks/46 步/46 张 392×248 PNG；train 24 tasks→**551 扩展配对**（orig + x_before±{6,12,18,24,30} + near {−6,−4,−2,0,2,4,6}，∈[12,216]），固定留出 task%5==0 6 tasks→**157 配对**（near 71、orig 10）；`PixelPolicyInkscapeXOnly` 127,009 参数；loss 1000·MSE(x/400)；seed0 lr3e-4 余弦 400 epochs batch32 grad clip5；无合成图像）

| 指标（固定留出集 157 配对 / 10 截图 / 6 tasks） | 值 |
|---|---:|
| x MAE（px） | **0.3002** |
| dose exact | **0.8790** |
| dose hit±1 | **1.0000** |
| near_target_exact（n=71） | **0.8028** |
| zero_true / zero_pred | 10 / 8 |
| no_op_precision / recall | **1.0000 / 0.8000** |
| orig-only（n=10）x MAE / dose exact / near | 0.311 px / 0.90 / 1.0 |

- **预注册判定 learnable**（x MAE 0.3002 ≤1.0 且 dose exact 0.879 ≥0.80）。训练 loss 24.40→0.00001。
- **逐截图（不隐藏弱项）**：8/10 截图 dose_exact=1.0、near_exact=1.0、no_op_precision=1.0（x MAE 0.009–0.369 px）；**2/10 截图偏弱**：`t20_s02` x MAE 1.003 px / dose_exact 0.333 / near_exact 0.0（hit±1 1.0、zero_pred 0）、`t30_s01` x MAE 0.893 / dose_exact 0.438 / near_exact 0.0（hit±1 1.0、zero_pred 0）——两者 zero_pred=0 拉低 no_op_recall 至 0.8。
- **逐 task**：4/6 留出 task（5/10/15/25）dose_exact=1.0、near_exact=1.0；task 20（exact 0.677、near 0.5、x MAE 0.558）、task 30（exact 0.719、near 0.5、x MAE 0.552）；6/6 hit±1=1.0、no_op_precision=1.0。
- **距离分桶**：0（n=10，exact 0.8）、1–4（n=40，exact 0.8/near 0.8）、5–8（n=23，exact 0.826/near 0.81）、9–16（n=22，exact 0.773）、17–30（n=62，exact 1.0）；全部 hit±1=1.0、x MAE 0.284–0.322 px。
- 保存 `artifacts/computer_use/m5v/sprint3_gimp_v1/policy_gimp_v1_m421.pt` + `results/computer_use/m421_gimp_policy_v1.json`；0 采集；1 训练（train_runs_today 3、train_minutes_today 3.1、capability runs +1）。

## 2. 边界

- 离线固定留出集（157 配对/10 截图/6 tasks）；0 live；0 采集；2/10 留出截图弱（near_exact 0、exact 0.33–0.44）；不宣称 live/跨应用/成本；不重训 Florence。

## 3. 下一步（`M422`：GIMP 策略 v1 live 像素-only 评测——10 新任务 seed 21；0 训练/0 采集）

- 预注册草案：策略 `policy_gimp_v1_m421.pt`（127,009 参数，x_norm=400，tol ±1.0，max_keys 15；M421 learnable）；10 新 tasks seed 21（同 M420 规则 start∈[24,196] int、k∈±{6..30 even}、target∈[12,216]；排除 M420 seed20 全部 30 对）；单次 headless GIMP Python 生成 10 个全新 XCF（`gimp_scratch/m422_live/task{NN}.xcf`）；逐 task：启动 GIMP GUI（等主窗排除 splash、关闭小对话框、MoveWindow [120,80,1800,1050]、focus）→ 红域检测 area≥5,000 → 像素点击 Move 工具图标 (32,103) → 点击红域中心 → 选中校验 Right1+CtrlS/Left1+CtrlS（最多 3 次重试）→ 策略闭环 ≤8 步：392×248 截图（仅内存，不保存）+ target_x/400 → pred_x → dose=clamp(round(target_x−pred_x),−15,15) → Right/Left×dose → Ctrl+S 1.8s → headless 读取 `probe_red` offsets；|x−target|≤1.0 成功停；每 task 清理 pid+子进程；结束恢复 QGIS canonical（win maximize+set_extent+校验 extent）；**strong ≥8/10 成功且 10/10 reset/选中/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集（不保存数据集截图）；live 单独报告。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M421：GIMP 像素策略 v1 离线训练 **learnable**（551 训练对/157 留出对/10 截图；127,009 参数；GPU 73.37s 计 1.2 分钟；0 采集）——x MAE 0.3002 px、dose exact 0.879、hit±1 1.0、near_target_exact 0.8028、no_op 1.0/0.8；8/10 截图全对、2/10 弱（t20_s02/t30_s01 near 0）；下一步 M422 GIMP 策略 v1 live 评测 seed21 |
