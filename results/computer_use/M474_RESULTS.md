# M474 结果：旋转策略 v1 live 10 任务 **474-ok（实际 verdict=partial）**——7/10 精确成功（半键=严格口径均 7）、18 步、restored_ok；3 任务失败（1 零动作、1 8 步未收敛、1 错向 15°）

> 日期：2026-12-22（今日训练 190.9/600 分钟；采集 2、cap null）　预注册：`M474_PREREG.md`（474-ok = 10 任务完成并报告实际指标；verdict strong = 半键 ≥8/10 且 restored_ok；partial 5–7；fail <5）
> 成本：**0 训练、0 采集**（live 评测 10 任务；墙钟 385.8s ≈ 6.4 分钟）。

---

## 1. 结果（旋转协议同 M472：10 新任务 seed28 排除 M472 配对；15° 网格、`R Z <deg> Enter`+Ctrl+S、headless rotation_euler 校验；选区修复 Esc/重检/悬停/最多 5 次；策略循环 ≤8 步 392×248 截图 + target_deg/180 → pred_deg → dose=clamp(round((target−pred)/15),−8,8) 键 → `R Z (dose×15) Enter`；半键容差 7.5°、严格 1.0°）

| task | start_deg | target_deg | selection | steps | final_deg | final_err | halfkey(≤7.5°) | strict(≤1°) |
|---:|---:|---:|---|---:|---:|---:|---|---|
| 1 | −30 | −75 | ok | 2 | −75.0 | 0.0 | True | True |
| 2 | 60 | 15 | ok | 0 | 60.0 | 45.0 | False | False |
| 3 | 75 | 30 | ok | 8 | 75.0 | 45.0 | False | False |
| 4 | −75 | 0 | ok | 1 | 0.0 | 0.0 | True | True |
| 5 | −60 | −15 | ok | 1 | −15.0 | 0.0 | True | True |
| 6 | −15 | 90 | ok | 1 | 90.0 | 0.0 | True | True |
| 7 | −60 | −105 | ok | 1 | −105.0 | 0.0 | True | True |
| 8 | 15 | 120 | ok | 2 | 120.0 | 0.0 | True | True |
| 9 | −75 | 15 | ok | 1 | 15.0 | 0.0 | True | True |
| 10 | −90 | −60 | ok | 1 | −45.0 | 15.0 | False | False |

- **Summary**：`n=10, success_halfkey=7, success_strict=7, restored_ok=true, resets_ok=10, selection_ok=10, remaining_pids=[], total_steps=18, verdict=partial`；QGIS canonical 恢复通过。
- **判定 474-ok**：10 任务完成并报告实际指标；**实际 verdict = partial（7/10，5–7 区间）**——半键与严格口径同为 7/10（成功任务全部 0 误差）。
- **失败模式**：task2（60→15）策略第 1 步预测 dose=0 → 零动作停住（err 45°）；task3（75→30）8 步未收敛（err 45°）；task10（−90→−60）错向 15°。与 M473 离线「x MAE ≈1 键、exact 0.51」一致：旋转模板仅部分可学。
- **边界诊断**：品红立方体绕 z 旋转有 90° 对称性（角度模 90° 视觉等价），绝对角度部分不可观测；训练数据仅 30 任务/30 步；这解释了 M473 训练 loss 不收敛与 live 7/10。
- 结果 JSON：`results/computer_use/m474_blender_rot_live_eval.json`。

## 2. 边界

- 第三任务类型（旋转）仅部分 learnable/live 7/10；单次 10 任务；立方体对称歧义；0 训练/0 采集；不宣称旋转任务已解决。

## 3. 下一步（`M475`：第三任务类型结果收口——报告补 §6.2.7 + 边界；只读文档；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.2 增加 6.2.7“第三任务类型（旋转，非平移）与边界（M471–M474）”：M471 probe-ok、M472 collected-ok 30/30（attempt1 初始角缺失 fail→attempt2 修复）、M473 rot 策略离线 x MAE 15.64°/exact 0.5125/hit±1 0.8375/near 0.6333（部分 learnable，训练 loss 未收敛）、M474 live 7/10 partial（18 步、失败模式）；边界：立方体 90° 对称不可观测假设、仅 30 任务/30 步、15° 粗网格；后续可选非对称物体/更细网格 v2；changelog v2.19；GOAL v1.91；写 `results/computer_use/M475_RESULTS.md`；**判定 475-ok = 报告更新且 check_status_numbers 通过**；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M474：旋转策略 v1 live 10 任务 **474-ok（actual partial 7/10）**（半键=严格 7/10、18 步、restored_ok、QGIS 恢复；失败：1 零动作、1 8 步未收敛、1 错向 15°；0 训练/0 采集，墙钟 385.8s）；下一步 M475 第三任务类型收口（只读文档） |
