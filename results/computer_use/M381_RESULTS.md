# M381 结果：Inkscape 像素策略 v3 live 复现 **strong 8/10**（seed 4245；两次独立 live strong 8/10）；QGIS 进程评测时不在（已重启核验 canonical）

> 日期：2026-12-20　预注册：`M381_PREREG.md`（strong = ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败）
> 成本：**0 训练、0 采集**（live 不保存截图）；live **160.4s（2.7 分钟）**；今日训练预算 **8.0/600 分钟**、采集 **6（无上限）**。

---

## 1. 结果（同 M379 策略 `policy_inkscape_v3.pt`/协议：129,024 参数、392×248 输入、固定 `5` 视口、强化前台聚焦；10 新 tasks seed 4245 与 150 已有对无重叠）

| task | start_x | target_x | 步数 | final_x | final_err | 成功 | 备注 |
|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 116 | 80 | 8 | 84 | 4.0 | ❌ | pred_x 114.97→dose −15→86→84；随后 pred_x 79.76（target 80）→dose 0 卡 6 步（err4） |
| 2 | 75 | 59 | 1 | 61 | 2.0 | ✅ | — |
| 3 | 138 | 90 | 2 | 90 | 0.0 | ✅ | — |
| 4 | 88 | 124 | 0 | — | — | ❌ | `selection_failed`（3 次重试未选中，fg_ok=true，0 步；非策略） |
| 5 | 67 | 79 | 1 | 81 | 2.0 | ✅ | — |
| 6 | 154 | 110 | 2 | 112 | 2.0 | ✅ | — |
| 7 | 42 | 90 | 2 | 90 | 0.0 | ✅ | — |
| 8 | 60 | 28 | 1 | 30 | 2.0 | ✅ | — |
| 9 | 114 | 102 | 1 | 102 | 0.0 | ✅ | — |
| 10 | 159 | 107 | 2 | 107 | 0.0 | ✅ | — |
| **合计** | — | — | **20** | — | 成功 0–2.0 | **8/10** | 10/10 起点 reset、fg_ok 10/10、remaining_pids=[] |

- **预注册判定 strong 8/10**（≥8 且 10/10 reset/清理通过）。有效策略 episode **8/9 成功（88.9%）**；成功 1–2 步。
- **复现性**：M379（seed 4244）与 M381（seed 4245）两次独立 10 新任务均 **strong 8/10**（合计 16/20；有效策略 episode 16/18=88.9%）；失败模式一致：1 例 reset 选中失败 + 1 例 pred_x 偏差 ~4 单位导致 dose=0 死区（err4）。
- **QGIS 环境事件**：评测开始时 QGIS pid 7508 已不在运行（`find_qgis_window` 返回 None，`qgis_minimized=False`/`qgis_restored=False`；非本次脚本终止，Inkscape 评测不受影响；QGIS canonical 检查 N/A）。评测后已重启 QGIS（**pid 23908**），bridge ping ok、canvas scale **318059.20** / canonical extent 已核验。
- 0 训练/0 采集；无截图保存；无 Inkscape 残留；无用户文件改动。

## 2. 边界

- 单 Inkscape 任务族（对象水平位置）；两次 live strong 均 8/10（2 个失败中 1 reset 仪器 + 1 策略死区）；QGIS 进程在本次评测时不存在，故 QGIS canonical 为 N/A 而非验证；不宣称跨应用/成本/8B；不重训 Florence。

## 3. 下一步（`M382`：合并 M373/M374/M375 的 392×248 有效轨迹训练 v4，降低留出 x MAE 以消除 dose=0 死区；0 采集）

- 观察：M377 v3 留出 x MAE 1.7658（>1.0 目标），live 失败均为 pred_x 偏差 ~4 单位 + dose=0 死区；M374 v3（20 有效 tasks/32 步）与 M375 v4（27 有效 tasks/38 步）及 M373 v2 部分有效任务均使用 392×248 + 固定 `5` 视口截图，可作为额外真实训练数据。
- M382 预注册草案（0 采集、训练 ≤1.0 分钟）：合并 M374 v3 + M375 v4 有效 tasks 的 392×248 步骤为训练池，留出集固定为 **M375 的 task_idx%5==0（6 tasks/10 steps）** 以便与 M377 可比；配对目标 orig ±8/16/24/32/48；模型同 129,024 参数；归一化 x/400、loss 1000·MSE+CE、lr 3e-4 余弦 400 epochs、grad clip 5；判据同 M377：learnable = x MAE ≤1.0 且 exact ≥0.80；partial ≤2.0 或 hit±1 ≥0.70；fail 其他；保存 `policy_inkscape_v4.pt` + JSON。
- 若 learnable/partial → M383 live 评测 v4（seed 4246 新任务）；否则保留 v3 strong 结论并转向 Scribus 第二类别任务化或成本/8B 对照。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M381：Inkscape 像素策略 v3 live 复现 strong 8/10（seed4245；成功 1–2 步、20 步；10/10 reset/清理、fg_ok 10/10；失败 task1 dose=0 死区 err4、task4 reset selection_failed；QGIS 进程评测时不在，评测后重启 pid23908 并核验 canonical）；两次独立 live strong 8/10；0 训练/0 采集 |
