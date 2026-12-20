# M397 预注册（显式全屏+`5` 视口校准下 v7 single-head 策略 live 评测；10 新任务 seed 4252；0 训练/0 采集）

> 日期：2026-12-21（新预算日；训练 0/600、采集 0；本步 **0 训练、0 采集**——live 不保存截图）；live ≤15 分钟
> 背景：M395 建立显式全屏 + `5` + red_area 视口校准 v5 数据集（30/30 有效、45 步、45 张 392×248 PNG）；M396 在其上训练 single-head v7（127,009 参数）离线 partial：固定留出 x MAE 2.1576、dose exact 0.705/hit±1 0.806、near_target_exact 0.625、no_op_precision 0.714/recall 0.625。本步在**同一显式视口协议**下对 v7 做 10 新任务 live 像素-only 闭环评测（替代此前隐式 996×1250 小窗几何）。
> `moves:` M5-V 主场景多样性：在显式可校验全屏+`5` 视口下验证 v7 single-head 策略 live 闭环，消除隐式几何依赖。
> `expected_delta:` 策略 `policy_single_head_v7_m396.pt`（`PixelPolicyInkscapeXOnly` 127,009 参数，x_norm=400；M396 verdict ∈ learnable/partial 校验）；10 新 tasks（seed 4252；排除 manifests v1–v4 + M386 closed-loop + fullscreen_v5 manifest + seeds4242–4251 全部已有对）；每 task 新 SVG；最小化 QGIS（按标题）→ 启动 Inkscape → `find_main_window` → `ensure_fullscreen`（visible≥2500×1350）→ `focus_window_no_restore` → 窗口内空白点击 → `5` → 等 0.65s → `ensure_fullscreen` → **视口校准 red_area∈[200,000,350,000]**（重试≤3，失败记 `viewport_calibration_failed`）→ 点击红域 + 选中校验 Right1+CtrlS(+2)/Left1+CtrlS(回起点)（focus_no_restore，最多 3 次；失败 `selection_failed`）→ 选中后再次 `ensure_fullscreen`+focus_no_restore，记录 `policy_window_rect` → ≤8 步：392×248 截图 + target_x/400 → pred_x → dose 公式 → 方向键 → Ctrl+S 0.9s → 解析 `rect@x` → |x−target|≤2.0 成功停；每 task 清理 pid；结束恢复 QGIS 并 bridge 核对 canonical；记录 `policy_window_rect`/red_area/selection/steps/final_err；**strong ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M397_RESULTS.md`+JSON。
> `stop_rule:` 一次 live ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；QGIS 最小化/恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口；不保存截图、不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/选中/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 Inkscape 对象水平位置任务；显式全屏+`5` 视口；10 tasks seed4252；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
