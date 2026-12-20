# M378 结果：Inkscape 像素策略 v3 live 像素-only 闭环评测 **partial 7/10**——有效策略 episode 7/8 成功；2 例 reset 选中失败、1 例 dose=0 死区

> 日期：2026-12-20　预注册：`M378_PREREG.md`（strong = ≥8/10 成功且 10/10 恢复/清理且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败）
> 成本：**0 训练、0 采集**（不保存截图）；live **156.1s（2.6 分钟）**；今日训练预算 **8.0/600 分钟**、采集 **6（无上限）**。

---

## 1. 结果（策略 `policy_inkscape_v3.pt`，129,024 参数，392×248 输入，x_head×400=pred_x；10 新 tasks seed 4243 与 130 已有对无重叠；固定 `5` 视口 reset；外部 Ctrl+S 解析 SVG `rect@x`）

| task | start_x | target_x | 步数 | final_x | final_err | 成功 | 过程/原因 |
|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 149 | 109 | 0 | — | — | ❌ | `selection_failed`（3 次尝试 Right1+CtrlS 后 x 仍 149，reset 层未选中；非策略） |
| 2 | 19 | 51 | 2 | 49 | 2.0 | ✅ | — |
| 3 | 41 | 65 | 0 | — | — | ❌ | `selection_failed`（3 次尝试未选中；非策略） |
| 4 | 101 | 85 | 1 | 85 | 0.0 | ✅ | — |
| 5 | 102 | 134 | 1 | 132 | 2.0 | ✅ | — |
| 6 | 118 | 138 | 1 | 138 | 0.0 | ✅ | — |
| 7 | 125 | 141 | 1 | 143 | 2.0 | ✅ | — |
| 8 | 189 | 169 | 2 | 171 | 2.0 | ✅ | — |
| 9 | 72 | 84 | 8 | 88 | 4.0 | ❌ | 第1步 pred_x=67.856（偏差 −4.1）→ dose +8 → x 72→88；之后 pred_x≈83.65（<target 84 但实际 88）→ dose 0 卡住 7 步 |
| 10 | 135 | 183 | 2 | 183 | 0.0 | ✅ | — |
| **合计** | — | — | **18** | — | 成功 0–2.0 | **7/10** | 10/10 起点/reset 校验、无残留 pid、QGIS 恢复后 bridge canonical 核验（scale 318059.20） |

- **预注册判定 partial 7/10**（6–7）。**有效策略 episode 7/8 成功（87.5%）**：成功任务 1–2 步（多数 1 步）；仅 task 9 因 x 估计偏差 ~4 单位 + dose=0 死区失败。
- **reset 选中失败（task1/3）**：与 M375 的 task3/16/29 同类（点击红域中心后 Right1+CtrlS 解析 x 未变），疑似前台焦点/点击未落到 Inkscape（本次未记录 fg/窗口几何）；3 次重试仍失败，0 步不空转。
- 0 训练/0 采集；无截图保存；QGIS 恢复 canonical、无 Inkscape 残留。

## 2. 边界

- live partial（未达 strong）；单 Inkscape 任务族；不宣称跨应用/成本；task1/3 为 reset 仪器问题但按协议计入失败。

## 3. 下一步（`M379`：live 评测 v3 重试——**强化前台聚焦**（HWND_TOPMOST + SwitchToThisWindow + fg 校验）+ 10 新任务 seed 4244；0 训练/0 采集）

- 预注册草案：
  - 同 `policy_inkscape_v3.pt`、同 392×248 + 固定 `5` 视口 + dose 公式（不改策略/控制器，避免混入变量）；10 新 tasks seed 4244（排除 M369/M371/M373/M374/M375 及 M378 seed4243 全部任务对）；
  - 每 task 启动后：`find_main_window` 等屏内主窗 ≥900×600 → `ShowWindow(SW_RESTORE)` + `SetWindowPos(HWND_TOPMOST)` + `SetForegroundWindow` + ctypes `SwitchToThisWindow(hwnd, True)`；循环确认 `GetForegroundWindow()==hwnd`（最多 4 次，含标题栏点击）；记录 `fg_ok`/foreground hwnd；
  - 空白点击 + `5` + 等 0.65s；中心裁剪红域（≥15,000）+ 点击选中 + 选中校验（Right1+CtrlS +2 / Left1+CtrlS 回起点）；**每次重试前重新 HWND_TOPMOST+聚焦**（最多 3 次）；选中失败才记 invalid；成功选中后策略闭环同 M378（≤8 步、±2.0 容差）；清理本次 pid；结束恢复 QGIS 并核验 canonical；
  - 判据同 M378：**strong ≥8/10 成功且 10/10 恢复/清理且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集（不保存截图）。
- 若 strong：Sprint 2 首个非地图/非 Electron 像素策略 live strong，更新 GOAL_MILESTONES/M5 report；若仍因 dose=0 死区 partial：M380 考虑闭环控制最小剂量/改进 x 精度。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M378：Inkscape 像素策略 v3 live partial 7/10（有效策略 episode 7/8；task1/3 reset selection_failed；task9 pred_x 偏差+4 单位 dose=0 死区 err4；18 步；10/10 reset/清理、QGIS canonical；0 训练/0 采集）；下一步 M379 强化前台聚焦重试 seed4244 |
