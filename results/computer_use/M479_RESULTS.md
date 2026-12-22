# M479 结果：旋转 v2 非对称策略 v1 训练 **479-ok**——训练 loss 收敛（0.00003 vs M473 7.06）；留出 x MAE 11.40°、exact 0.6951、hit±1 0.8659、near 0.6667、no_op 0.667/0.667（全面优于原立方体 M473，但未达平移模板完美，受 30 张截图/小数据限制）

> 日期：2026-12-23（今日训练 0/600 分钟；采集 1、cap null）　预注册：`M479_PREREG.md`（479-ok = 1 次训练完成且留出指标完整保存）
> 成本：**0 采集、1 次训练**（GPU 47.55s = 0.8 分钟；墙钟 49.2s）；今日训练预算 **0.8/600 分钟**、训练次数 **1**、采集 **1（cap null）**。

---

## 1. 结果（数据 M478 非对称旋转 30 任务/30 步（ProbeCube + 双蓝子标记 hide_select；15° 网格）；dense 训练 364 对 / 留出 task%5==0 expanded 评估 82 对（任务 5,10,15,20,25,30）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(pred/180)，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；同 M473 配方）

| 指标 | M479 非对称 v2 | M473 原立方体 v1 | 差值 |
|---|---:|---:|---:|
| 训练 loss（400 ep） | **0.00003**（收敛） | 7.06（未收敛） | 收敛 |
| x MAE（度） | **11.4045** | 15.6410 | **−4.2365** |
| dose exact | **0.6951** | 0.5125 | **+0.1826** |
| hit±1 | **0.8659** | 0.8375 | **+0.0284** |
| near_target_exact（n=30） | **0.6667** | 0.6333 | **+0.0334** |
| zero_true / zero_pred | 6 / 6 | 6 / 6 | — |
| no_op precision / recall | **0.667 / 0.667** | 0.5 / 0.5 | +0.167 / +0.167 |
| train_s（GPU） | 47.55 | 44.9 | — |

- **判定 479-ok**：训练完成，留出指标与检查点保存（`artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym/policy_blender_rot_asym_v1_m479.pt`；`results/computer_use/m479_blender_rot_asym_policy_v1.json`）。
- **结论（对称性假设得到部分支持）**：
  - **训练 loss 从 M473 的 7.06 降到 0.00003（完全收敛）**——打破 90° 对称后，训练对不再不可拟合，支持“原立方体对称歧义导致优化受阻”的假设；
  - 留出全部指标改善（x MAE −4.24°、exact +0.183、hit±1 +0.028、near +0.033、no_op 0.5→0.667）；
  - 但仍**未达平移模板的完美**（11.40° ≈ 0.76 键、exact 0.70）——瓶颈转为**训练截图仅 30 张/任务 30 个**的小样本泛化（17°/20° 未见角度等），而非对称不可观测；非对称物体+更细角度网格/更多采集可进一步改善。
- 1 次训练 GPU 47.55s（0.8 分钟）；今日累计训练 1 次 0.8 分钟。

## 2. 边界

- 离线第三任务类型（旋转 v2 非对称）v1；单 seed0；30 训练任务/30 截图、15° 网格；0 live；0 采集。

## 3. 下一步（`M480`：旋转 v2 非对称策略 live 10 任务验证——seed30；0 训练/0 采集）

- 预注册草案：加载 `policy_blender_rot_asym_v1_m479.pt`（x_norm 180、step 15°、max_keys 8）；10 新非对称旋转任务 seed30（排除 M478 配对；ProbeCube + 双蓝子标记 hide_select、15° 网格、ortho 8.0）；M478 live 协议（focus/关 splash → magenta 检测 → 点击选中（hide_select 标记不抢点击）→ 选区校验 R Z 15/−15 → 策略循环 ≤8 步 392×248 截图 + target_deg/180 → pred_deg → dose=clamp(round((target−pred)/15),−8,8) → `R Z (dose×15) Enter`+Ctrl+S → headless rotation_euler）；success 半键 7.5° 与严格 1.0° 双口径；**判定 480-ok = 10 任务完成并报告实际指标（verdict strong ≥8/10 且 restored_ok；partial 5–7；fail <5）**；对照 M474 原立方体 live 7/10；结果 `results/computer_use/m480_blender_rot_asym_live_eval.json` + `M480_RESULTS.md`；0 训练/0 采集；stop_rule ≤15 分钟、QGIS canonical 恢复、只杀自己 pid。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M479：旋转 v2 非对称策略 v1 **479-ok**（127,009 参数；364/82 对；训练 loss 0.00003 收敛；x MAE 11.40°、exact 0.6951、hit±1 0.8659、near 0.6667、no_op 0.667/0.667；全面优于 M473；GPU 47.55s=0.8 分钟；0 采集）；下一步 M480 非对称旋转 live 10 任务 |
