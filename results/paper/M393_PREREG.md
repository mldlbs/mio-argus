# M393 预注册（focus_window 不 SW_RESTORE + 选中后再次强制/校验全屏，v6 live 复测 seed 4250；0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 14.8/600 分钟；采集 7、cap null；本步 **0 训练、0 采集**——live 不保存截图）；live ≤15 分钟
> 背景：M392 fail 3/10 根因代码级：`launch_and_prepare` 中 `ensure_fullscreen` 最大化到 [-8,-8,2576,1408]，但 `select_rect` 调用的 `focus_window()` 含 `ShowWindow(SW_RESTORE)` 又把窗口还原为 996×1250 普通窗；策略循环仍按旧全屏 rect 截屏 → 视口失配（pred_x 偏差/死区、按键无效、选中失败）。本步修复聚焦函数并**在选中校验后、策略循环前再次强制/校验全屏**，在 10 新任务 seed 4250 复测 v6。
> `moves:` M5-V 主场景多样性 Sprint 3E：修复 focus_window SW_RESTORE 还原窗口 bug，确保策略截屏始终为训练同款全屏视口，复现 v6 live strong。
> `expected_delta:` 策略 `policy_single_head_v6_m389.pt`（127,009 参数，x_norm=400；M389 3d-ok/adopted_v6 校验）；10 新 tasks（seed 4250；排除 manifests v1–v4 + M386 closed-loop + seeds4242–4249 全部已有对）；每 task 新 SVG；最小化 QGIS（按标题）→ 启动 Inkscape → 等待主窗 → `ensure_fullscreen`（SW_MAXIMIZE / 回退 MoveWindow(-8,-8,2576,1408)，校验 visible rect ≥2500×1350）→ **`focus_window_no_restore`（不调用 SW_RESTORE；仅 HWND_TOPMOST+SetForegroundWindow+ctypes SwitchToThisWindow+标题栏点击+fg 校验）** → 空白点击 + `5` + 0.65s → 再次 `ensure_fullscreen` → 中心裁剪红域≥15,000 + 点击 + 选中校验（Right1+CtrlS +2 / Left1+CtrlS 回起点，最多 3 次；聚焦用 no_restore）→ 失败则 relaunch fallback（最多 1 次，同样强制全屏）→ **选中通过后、策略循环前再次 `ensure_fullscreen` + `focus_window_no_restore`，记录 `policy_window_rect`（必须 ≥2500×1350，否则 `window_geometry_failed`）** → ≤8 步策略闭环（392×248 截图 + target_x/400 → pred_x → dose 公式 → 方向键 → Ctrl+S → 解析 `rect@x`）→ 清理本次 pid；结束恢复 QGIS 并 bridge 核对 canonical；记录 `window_rect`/`policy_window_rect`/relaunch/selection/steps/final_err；**strong ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M393_RESULTS.md`+JSON。
> `stop_rule:` 一次 live ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；QGIS 最小化/恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口；不保存截图、不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/选中/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 Inkscape 对象水平位置任务；10 tasks seed4250；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
