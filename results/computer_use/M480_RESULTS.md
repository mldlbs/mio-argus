# M480 结果：旋转 v2 非对称策略 live 10 任务 **480-ok（strong）**——9/10 成功（半键=严格口径均 9）、21 步、restored_ok；较原立方体 M474 的 7/10 partial 明显改善（对称性破缺假设得到 live 支持）

> 日期：2026-12-23（今日训练 0.8/600 分钟；采集 1、cap null）　预注册：`M480_PREREG.md`（480-ok = 10 任务完成并报告实际指标；verdict strong = 半键 ≥8/10 且 restored_ok；partial 5–7；fail <5）
> 成本：**0 训练、0 采集**（live 评测 10 任务；墙钟 417.1s ≈ 7.0 分钟）。

---

## 1. 结果（M478 非对称协议：ProbeCube + 双蓝子标记 `hide_select=True`、ortho 8.0、15° 网格；10 新任务 seed30 排除 M478 配对；focus/关 splash → magenta 检测 → 点击选中（hide_select 标记不抢点击）→ 选区校验 R Z 15/−15 → 策略循环 ≤8 步 392×248 截图 + target_deg/180 → pred_deg → dose=clamp(round((target−pred)/15),−8,8) 键 → `R Z (dose×15) Enter`+Ctrl+S → headless rotation_euler 校验；检查点 `policy_blender_rot_asym_v1_m479.pt`，x_norm 180）

| task | start_deg | target_deg | selection | steps | final_deg | final_err | halfkey(≤7.5°) | strict(≤1°) |
|---:|---:|---:|---|---:|---:|---:|---|---|
| 1 | −30 | −90 | ok | 2 | −90.0 | 0.0 | True | True |
| 2 | 120 | 75 | ok | 4 | 75.0 | 0.0 | True | True |
| 3 | −90 | −45 | ok | 1 | −45.0 | 0.0 | True | True |
| 4 | 45 | −45 | ok | 1 | −45.0 | 0.0 | True | True |
| 5 | 60 | 30 | ok | 1 | 30.0 | 0.0 | True | True |
| 6 | 0 | 120 | ok | 1 | 120.0 | 0.0 | True | True |
| 7 | −75 | 30 | ok | 1 | 30.0 | 0.0 | True | True |
| 8 | −75 | 15 | ok | 1 | 15.0 | 0.0 | True | True |
| 9 | 15 | 60 | ok | 1 | 60.0 | 0.0 | True | True |
| 10 | −45 | −135 | ok | 8 | 75.0 | 150.0 | False | False |

- **Summary**：`n=10, success_halfkey=9, success_strict=9, restored_ok=true, resets_ok=10, selection_ok=10, remaining_pids=[], total_steps=21, verdict=strong`；QGIS canonical 恢复通过。
- **判定 480-ok**：10 任务完成并报告实际指标；**实际 verdict = strong（9/10，半键与严格口径均 9，成功任务全 0 误差）**。
- **对照 M474（原立方体 v1）**：7/10 partial（18 步）→ **9/10 strong（21 步）**；失败从 3 任务减到 1 任务（task10 8 步后在 −45→−135 上绕圈/未收敛，final 75° 与目标相差 150°——可能是 180° 翻转/小数据未覆盖的角差模式）。
- **结论**：对称性破缺假设得到 live 支持（原立方体 7/10 → 非对称 9/10 strong）；离线 exact 0.70 的剩余差距与 task10 的 1/10 失败一致，主要受 30 张训练截图/15° 网格小数据限制。
- 结果 JSON：`results/computer_use/m480_blender_rot_asym_live_eval.json`。

## 2. 边界

- 非对称旋转 live 每类 10 任务（seed30）；1/10 失败（task10 8 步未收敛）；0 训练/0 采集；小数据（30 训练任务/30 截图）；不宣称旋转任务已完全解决。

## 3. 下一步（`M481`：旋转 v2 结果收口——报告补 §6.2.8 + 边界；只读文档；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.2 增加 6.2.8“旋转 v2 非对称物体（对称性破缺）与 live 改善（M477–M480）”：M477 probe-ok（非对称物体旋转精确/可逆；子标记可点击边界）、M478 collected-ok（30/30，hide_select 标记一次选中）、M479 非对称策略离线（loss 收敛 0.00003 vs M473 7.06；x MAE 11.40°、exact 0.6951、hit±1 0.8659、near 0.6667、no_op 0.667/0.667）、M480 live 9/10 strong（21 步，对照 M474 7/10 partial；失败 task10 8 步 err 150°）；边界：剩余 1/10 失败、离线 exact 0.70 受 30 截图小数据与 15° 网格限制、均 Blender 内；changelog v2.25；GOAL v1.97；写 `results/computer_use/M481_RESULTS.md`；**判定 481-ok = 报告更新且 check_status_numbers 通过**；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M480：旋转 v2 非对称策略 live 10 任务 **480-ok（strong 9/10）**（半键=严格 9/10、21 步、成功任务 0 误差、restored_ok、QGIS 恢复；对照 M474 原立方体 7/10 partial；失败 task10 8 步 err 150°；0 训练/0 采集，墙钟 417.1s）；下一步 M481 旋转 v2 收口（只读文档） |
