# M374 预注册（Inkscape v3 采集修复：中心裁剪红连通域定位 + 点击选中校验；30 tasks seed 8；392×248；0 训练）

> 日期：2026-12-20（今日训练预算 6.0/600 分钟；采集 cap null 无上限，已用 4；本步 **0 训练、预计 1 次采集会话**）
> 背景：M373 v2 采集 fail 16/30——13 个任务整窗最大红连通域为固定 58,434 px、中心 [2482,511] 的右缘 UI 红色元素，点击未选中 rect → 8 步 dx=0 空转；task1 红域未找到；16/16 有效任务 1–3 步精确。本步修复采集脚本并重采干净 v3 数据。
> `moves:` M5-V 主场景多样性（Sprint 2）：修复红元素误检与未选中空转，获得固定 `5` 视口 + 392×248 的干净 Inkscape 轨迹数据。
> `expected_delta:` 30 新 tasks（seed 8；排除 M369/M371/M373 已有任务对）；每 task 新临时 SVG `m374_task{tid:02d}.svg`；最小化 QGIS；启动 Inkscape；置前 + 点击左侧空白画布 + 按 `5`（Zoom Page）；截图后仅在有窗口可见区**中心裁剪区**（x∈[8%,92%], y∈[8%,88%]）内找最大红连通域（8-连通；面积≥5000；记录窗口 rect/裁剪/中心/面积）并点击中心选中；**选中校验**：鼠标移开 → 按 Right 1 → Ctrl+S 0.9s → 解析 `rect@x` 应为 start+2（误差≤0.01）；若未选中再中心定位点击重试最多 2 次；确认后按 Left 1 → Ctrl+S 0.9s → 解析 `rect@x` 回到 start（误差≤0.01）；仍失败则该 task 记 `selection_failed` 不空转；通过后 oracle ≤8 步（2.0 单位/键，方向键 + Ctrl+S 0.9s + 解析）→ 每步前保存 392×248 RGB PNG 到 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3/`；task 末仅清理本次 pid；30/30 reset 核对；结束恢复 QGIS 并核对 canonical；**collected-ok = ≥27/30 有效轨迹（终局 |x−target|≤2.0）且全部步 |dx_actual−±2d|≤0.01 且 30/30 reset 且无残留 pid 且 QGIS canonical；partial = 22–26 有效且清理/恢复通过；fail <22 或 reset/清理失败**；0 训练；保存 v3 manifest + 结果 JSON；目标墙钟 ≤15 分钟。
> `stop_rule:` 一次采集 ≤20 分钟；采集 1 次（cap null 允许）、0 训练；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3/` PNG/manifest；采集期间最小化 QGIS 结束恢复并 bridge 核对 canonical；只操作本次启动 Inkscape 窗口（空白聚焦、`5`、中心裁剪点击、方向键、Ctrl+S），只终止本次 pid+子进程；不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 采集修复要点
- 红连通域检测限制在可见窗口中心裁剪 `[x0=0.08*vw, x1=0.92*vw, y0=0.08*vh, y1=0.88*vh]`，排除左右/上下 UI 红元素；记录窗口 rect、裁剪区、命中面积/bbox/全局中心；
- 点击后选中校验（Right1+Ctrl+S 查 +2，Left1+Ctrl+S 回 start；最多 2 次重定位点击）；校验失败记 invalid 不空转 8 步；
- 任务 seed 8 排除 M369(v1 manifest)、M371(seed4242)、M373(v2 manifest) 全部已有 (start_x,target_x) 对；
- 输出 PNG 392×248 RGB；manifest 包含每 task reset_ok、window_rect、crop、red、selection_check（attempts/selected/right_dx/back_ok）、steps、final、valid。

## 2. 判定（锁定）
- **collected-ok**：≥27/30 有效轨迹 且所有步 dx 精确 ±2d（≤0.01）且 30/30 reset 且无残留 pid 且 QGIS canonical；
- **partial**：22–26 有效且清理/恢复通过；
- **fail**：<22 或 reset/清理失败。

## 3. 边界
- 数据仅供 M375 v2 策略训练（392×248 输入）；本步 0 训练；不宣称 live 成功；不重训 Florence。
