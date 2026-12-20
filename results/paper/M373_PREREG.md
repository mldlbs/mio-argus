# M373 预注册（Inkscape v2 数据采集：固定 `5` Zoom Page 视口 + 392×248 窗口截图；采集上限已放开；0 训练）

> 日期：2026-12-20（今日训练预算 6.0/600 分钟；采集 collet_cap=null 无上限；本步 **0 训练、预计 1 次采集会话**）
> 背景：M371 live fail 4/10——dose=0 死区（pred_x 偏差 4–8 单位）与越界发散；诊断：M369 196×124 全窗截图红/暖色 UI 像素污染严重（红 mask 6.5k–20.8k px 跨 y 0..123）且各 task 启动视口缩放/原点不一致 → 像素→SVG x 映射含歧义。本步重新采集 v2：**聚焦后按 `5`（Zoom Page）固定页面视口** + 保存 **392×248 RGB**（4× 像素），提高可辨识度与一致性。
> `moves:` M5-V 主场景多样性（Sprint 2）：修正像素→x 映射噪声（视口标准化 + 高分辨率截图），为 Inkscape v2 策略训练提供干净数据。
> `expected_delta:` 30 新 tasks（seed 7；与 M369 30 对及 M371 10 对不重叠；start_x∈[12,198]、target_x=start_x+2k、k∈±{3..35}、target∈[6,214]）；每 task 新临时 SVG `m373_task{tid:02d}.svg`；最小化 QGIS pid 7508；启动 Inkscape；置前并点击空白画布（可见区左侧空白）+ 按 `5`（Zoom Page）→等 0.5s；最大红连通域（面积≥5000）定位点击选中 rect、鼠标移开；**每步前保存窗口截图 392×248 RGB PNG** 至 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v2/`；oracle ≤8 步：dose=clamp(round(|target−x|/2),1,15)、方向 Right/Left、Ctrl+S 等 0.9s、解析 SVG `rect@x`（校验 |dx−±2d|≤0.01）；≤8 步或 |x−target|≤2.0 停；task 末仅清理本次 Inkscape pid+子进程；30/30 起点核对；结束恢复 QGIS 并核对 canonical；**collected-ok = ≥27/30 有效轨迹（终局 |x−target|≤2.0）且全部步 |dx_actual−sign·2d|≤0.01 且 30/30 起点核对 且无残留 pid 且 QGIS canonical；partial = 22–26 有效且清理/恢复通过；fail <22 或 reset/清理失败**；1 次采集会话、0 训练；保存 `manifest.json`（含每 task `zoom5_pressed`、red bbox/area、steps png/x_before/x_after/action）与结果 JSON。
> `stop_rule:` 一次采集 ≤20 分钟；采集 1 次（cap null 允许）、0 训练；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v2/` PNG/manifest；采集期间最小化 QGIS 结束恢复并 bridge 核对 canonical；只操作本次启动 Inkscape 窗口（空白聚焦、`5`、红 rect 点击、方向键、Ctrl+S），只终止本次 pid+子进程；不碰用户文件/个人配置/网络；失败记录/中止；不重训 Florence。

## 1. 任务与协议
- 任务生成：seed 7，30 个不重复 (start_x,target_x)，规则同 M369，并排除 M369 manifest 与 M371 seed4242 任务对；
- 每 task：
  1. 新 SVG `m373_taskXX.svg`（rect id=`probe_rect` x=start_x y=40 180×120 fill #d33a3a；circle #3366cc）并解析核对起点；
  2. 启动 Inkscape；1.3s 后找窗口；1.0s 后再刷新；置顶/恢复；点击可见区左侧空白画布 (vx+120, vy+vh//2) 聚焦；按 `5`；等 0.5s；记录；
  3. 截图定位最大红连通域（重试最多 5 次×0.8s；面积≥5000）；点击中心选中；鼠标移到空白；
  4. oracle 循环 ≤8 步：保存 **392×248** 截图 PNG → 计算 dose/dir → 方向键 → Ctrl+S 0.9s → 解析 rect@x；直到 |x−target|≤2.0；
  5. 终止本次 pid+子进程，记录 remaining；核对 manifest；
- 会话结束后恢复 QGIS（SW_RESTORE）+核对 bridge canonical。

## 2. 判定（锁定）
- **collected-ok**：≥27/30 有效轨迹 且所有步 dx 精确 ±2d（≤0.01）且 30/30 起点核对 且无残留 pid 且 QGIS canonical；
- **partial**：22–26 有效且清理/恢复通过；
- **fail**：<22 或起点核对/清理/QGIS 恢复失败。

## 3. 边界
- 数据仅供 M374 v2 策略训练（高分辨率 392×248 输入）；本步 0 训练；不宣称 live 成功；不重训 Florence。
