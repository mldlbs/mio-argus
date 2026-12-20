# M395 预注册（显式全屏 + `5` 生效 + 视口校准重采 v5 数据集；30 tasks seed 11；0 训练）

> 日期：2026-12-20 准备（防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，**0 训练、0 采集/不启动 GUI**；下一轮执行）
> 背景：M391–M393 定位到当前训练/M390 实际依赖 996×1250 小窗默认缩放（red_area 22k–79k；PNG 红 rect 3:1 拉伸）；真正全屏 + 点击命中窗口 + `5` Zoom Page 生效时 red_area≈247k–283k（诊断 274k）。本步建立**显式、可校验的统一视口**：强制真正全屏 → 实际窗口内空白点击 → `5` → 校验中心裁剪最大红域面积在 `[200000,350000]`；然后选中校验、oracle ≤8 步、每步保存 392×248 截图；30 新 tasks seed11。
> `moves:` M5-V 训练数据引擎：消除隐式 996×1250 小窗几何依赖，采集显式全屏+`5` 视口校准的 Inkscape v5 数据集，供 M396 重训 v7 与后续 live 稳定评测。
> `expected_delta:` 30 新 tasks（seed 11；排除 manifests v1–v4 + M386 closed-loop + seeds4242–4251 全部已有对）；每 task 新临时 SVG；最小化 QGIS（按标题）；启动 Inkscape；`find_main_window` → `ensure_fullscreen`（SW_MAXIMIZE + 回退 MoveWindow(-8,-8,2576,1408)，visible≥2500×1350，否则 `window_geometry_failed`）→ `focus_window_no_restore`（不 SW_RESTORE）→ 在实际可见窗口内空白点击（vx+120, vy+vh//2）→ `5` → 等 0.65s → 再 `ensure_fullscreen` + focus_no_restore → 中心裁剪红域检测（`central_red_component`）；**视口校准**：最大红域面积须 ∈ [200000, 350000]（若不在范围，重做 focus_no_restore/空白点击/`5` 最多 3 次，仍失败记 `viewport_calibration_failed`；记录 red_area/center/bbox）；点击红域中心（第2次尝试 bbox 中心）→ 选中校验 Right1+CtrlS(+2) / Left1+CtrlS(回起点)（focus_no_restore；最多 3 次；失败记 `selection_failed`）；选中通过后再次 `ensure_fullscreen`+focus_no_restore，记录 `policy_window_rect`（≥2500×1350）→ oracle ≤8 步（dose=clamp(round(|rem|/2),1,15)、方向键、Ctrl+S 0.9s、解析 `rect@x`）；每步前保存 **392×248 RGB PNG** 至 `artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/`；每 task 清理本次 pid；30/30 起点核对；结束恢复 QGIS 并 bridge 核对 canonical；**门禁**：图像完整性（存在/392×248/RGB/std>1/损坏 0）、动作 dx 精确 ±2d（≤0.01）、标签公式不匹配 0、任务对唯一且与历史无重复、无合成图像（仅采集真实 PNG）、无残留 pid、QGIS canonical；**collected-ok = ≥27/30 有效轨迹（终局 |x−target|≤2.0）且 viewport_calibration_ok=30/30 且全部动作步 dx_exact 且 30/30 reset 且无残留且 QGIS canonical；partial = 22–26 有效或 viewport 校准 27–29 且清理/恢复通过；fail 其他**；0 训练；保存 manifest+JSON+`M395_RESULTS.md`。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集/不启动 GUI）；执行时一次采集 ≤20 分钟，1 次采集（cap null）、0 训练；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与 `artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/` PNG/manifest；QGIS 最小化/恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口；不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **collected-ok**：≥27/30 有效且 viewport_calibration_ok=30/30 且 all_dx_exact 且 resets 30/30 且无残留且 QGIS canonical 且图像损坏 0 且标签不匹配 0；
- **partial**：22–26 有效或 viewport 校准 27–29 且清理/恢复通过；
- **fail**：其他。

## 2. 边界
- 显式全屏+`5` 视口；仅 Inkscape 对象水平位置任务；0 训练；后续 M396 用 v5 数据重训 single-head v7 并做 live 评测；不重训 Florence。
