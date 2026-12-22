# M465 结果：Blender z 轴策略 v1 训练 **465-ok**——127,009 参数 single-head 在 z 轴留出集完美（x MAE 0.0004、exact/hit1/near/no_op 全 1.0，64 对）；1 次训练 GPU 40.1s

> 日期：2026-12-22（今日训练 187.9/600 分钟；采集 1、cap null）　预注册：`M465_PREREG.md`（465-ok = 1 次训练完成且留出指标完整保存）
> 成本：**0 采集、1 次训练**（GPU 40.1s = 0.7 分钟；墙钟 41.5s）；今日训练预算 **188.6/600 分钟**、训练次数 **117**、采集 **1（cap null）**。

---

## 1. 结果（数据 M464 Blender z 轴 30 任务/31 步；dense 训练配对 307 / 留出 task%5==0 expanded 评估 64 对（任务 5,10,15,20,25,30）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；x_norm 20、step 1.0、max_keys 8、bounds [−6,6]）

| 指标 | 值 |
|---|---:|
| 参数量 | 127,009 |
| 训练对 / 留出对 | 307 / 64 |
| x MAE（z 单位） | **0.0004** |
| dose exact | **1.0000** |
| hit±1 | **1.0000** |
| near_target_exact（n=30） | **1.0000** |
| zero_true / zero_pred | 6 / 6 |
| no_op precision / recall | **1.0 / 1.0** |
| train_s（GPU） | 40.1 |

- **判定 465-ok**：训练完成，留出指标与检查点保存（`artifacts/computer_use/m5v/sprint3_blender_z_v1/policy_blender_z_v1_m465.pt`；`results/computer_use/m465_blender_z_policy_v1.json`）。
- **结论**：同款 127,009 参数 single-head 像素策略在**第二任务模板（竖直 z 轴）**上 400 epochs 即完美拟合留出集（x MAE 0.0004，dose exact/near/no_op 全 1.0）——说明该像素策略范式不限于水平 x 模板；下一步需 live 验证与跨模板/多任务混合测试。
- 备注：留出集仅 6 任务/64 对（z 步数少），属小样本完美，需 live 10 任务独立验证确认；1 次训练 GPU 40.1s（0.7 分钟）。

## 2. 边界

- 离线第二任务模板（Blender z 轴）策略 v1；小留出（64 对/6 任务）；0 live；0 采集；不宣称 z 策略能跨模板通用。

## 3. 下一步（`M466`：Blender z 轴策略 v1 live 10 任务验证——10 新任务 seed25；0 训练/0 采集）

- 预注册草案：沿用 M464 采集协议（z 模板 ortho_scale 16.0、K_CHOICES、start_z∈[-4,4]/target_z∈[-6,6]）生成 10 个新任务 seed25（排除 M464 训练配对）；GUI 启动/focus/关 splash → magenta 检测 → 选区校验 G Z 1/−1 → 策略循环 ≤8 步：392×248 截图 + target_z/20 → pred_z → dose=clamp(round(target_z−pred_z),−8,8) → `G Z dose Enter`+Ctrl+S → headless location.z 校验；success |z−target|≤0.25；**判定 466-ok = 10 任务完成且 live strong（n_success≥8 且 restored_ok：resets/selection 10/10、无残留 pid、QGIS canonical）**；检查点 `policy_blender_z_v1_m465.pt`；结果 `results/computer_use/m466_blender_z_live_eval.json` + `M466_RESULTS.md`；0 训练/0 采集；stop_rule ≤15 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M465：Blender z 轴（第二任务模板）策略 v1 **465-ok**（127,009 参数；327/64 对；x MAE 0.0004、dose exact 1.0、hit1 1.0、near 1.0、no_op 1.0/1.0；GPU 40.1s=0.7 分钟；0 采集）；下一步 M466 z 策略 live 10 任务验证 |
