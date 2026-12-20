# M398 预注册（显式全屏+`5` 视口校准 v7 live 复现；10 新任务 seed 4253；0 训练/0 采集）

> 日期：2026-12-21（防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，**0 训练/0 采集/不运行 live**；下一轮执行）
> 背景：M397 在显式全屏+`5`+red_area 校准视口下 v7 single-head 取得 **live strong 10/10**（10 新任务 seed4252；全部 1–2 步、17 步、err 0–2；校准 10/10；选中 10/10 首次；无 reset/死区失败）。本步同策略/同 M397 协议，换 10 新任务 seed 4253 复现，检验可重复性。
> `moves:` M5-V 主场景多样性：复现显式视口 v7 live strong 10/10，确认非单次种子侥幸。
> `expected_delta:` 策略 `policy_single_head_v7_m396.pt`（127,009 参数，x_norm=400；M396 partial 校验）；10 新 tasks（seed 4253；排除 manifests v1–v4 + M386 closed-loop + fullscreen_v5 manifest + seeds4242–4252 全部已有对）；同 M397 协议：最小化 QGIS（按标题）→ 启动 Inkscape → `find_main_window` → `ensure_fullscreen`（visible≥2500×1350）→ `focus_window_no_restore` → 窗口内空白点击 → `5` → 等 0.65s → `ensure_fullscreen` → **视口校准 red_area∈[200,000,350,000]**（重试≤3）→ 点击红域 + 选中校验 Right1+CtrlS(+2)/Left1+CtrlS(回起点)（focus_no_restore，最多 3 次）→ 选中后再次 `ensure_fullscreen`+focus_no_restore，记录 `policy_window_rect` → ≤8 步：392×248 截图 + target_x/400 → pred_x → dose 公式 → 方向键 → Ctrl+S 0.9s → 解析 `rect@x` → |x−target|≤2.0 成功停；每 task 清理 pid；结束恢复 QGIS 并 bridge 核对 canonical；**strong ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M398_RESULTS.md`+JSON。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集/不启动 GUI）；执行时一次 live ≤15 分钟，0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；QGIS 最小化/恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口；不保存截图、不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/选中/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 Inkscape 对象水平位置任务；显式全屏+`5` 视口；10 tasks seed4253；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
