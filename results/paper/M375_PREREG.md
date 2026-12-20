# M375 预注册（Inkscape v4 采集修复：等待屏内主文档窗 ≥900×600 后再操作 + 红域面积/点击重试；30 tasks seed 9；392×248；0 训练）

> 日期：2026-12-20（今日训练预算 6.0/600 分钟；采集计数 5、cap null 无上限；本步 **0 训练、1 次采集会话**）
> 背景：M374 v3 采集 fail 20/30——任务 1–9 `find_window_for_pids` 返回离屏小瞬态窗 [819,1869,752,293]（y=1869 > 屏幕 1440），中心裁剪无红域；task21 红域 23,208 px 点击未选中；其余 20 有效任务 32 步全精确。本步修复窗口选择并重采 v4。
> `moves:` M5-V 主场景多样性（Sprint 2）：修复瞬态离屏窗口误选（M374 主因），获取完整固定 `5` 视口 + 392×248 Inkscape 训练数据。
> `expected_delta:` 30 新 tasks（seed 9；排除 M369/M371/M373/M374 全部已有 (start,target) 对）；每 task 新临时 SVG；启动 Inkscape 后**轮询 ≤12s 重新枚举本次 pid+后代可见窗口，仅接受屏内可见区 ≥900×600 的主文档窗**（忽略 [819,1869,752,293] 类离屏/小瞬态窗），记录 `window_wait_s`/`window_rect`；置前后点击左侧空白画布 + 按 `5`（Zoom Page）+ 等 0.65s 重新确认窗口屏内；中心裁剪区（x 8%–92%, y 8%–88%）红连通域（8-连通；若面积<15,000 则等待 0.6s 重截最多 4 次）；点击红域中心（第2次尝试改 bbox 中心）+ 选中校验（Right1+Ctrl+S 应 +2 → Left1+Ctrl+S 应回 start；最多 3 次尝试/重截/重定位）；失败记 invalid 不空转；通过后 oracle ≤8 步（2.0 单位/键，方向键+Ctrl+S 0.9s+解析 `rect@x`）；每步前保存 **392×248 RGB PNG** 至 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/`；task 末仅清理本次 pid+子进程；30/30 起点核对；期间最小化 QGIS、结束恢复并 bridge 核对 canonical；**collected-ok = ≥27/30 有效轨迹（终局 |x−target|≤2.0）且全部步 dx 精确 ±2d（≤0.01）且 30/30 reset 且无残留 pid 且 QGIS canonical；partial = 22–26 有效且清理/恢复通过；fail <22 或 reset/清理失败**；目标墙钟 ≤15 分钟；保存 v4 manifest + 结果 JSON。
> `stop_rule:` 一次采集 ≤20 分钟；采集 1 次（cap null 允许）、0 训练；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/` PNG/manifest；采集期间最小化 QGIS 结束恢复并 bridge 核对 canonical；只操作本次启动 Inkscape 窗口（空白聚焦、`5`、中心裁剪红 rect 点击、方向键、Ctrl+S），只终止本次 pid+子进程；不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 修复与协议
- 主窗等待函数 `find_main_window`: 每 0.3s 枚举本次 pid+后代可见窗口，计算 `visible_rect` 与屏幕交集；仅接受可见宽≥900 且高≥600 的窗口，取可见面积最大；超时 12s 记 `main_window_not_found`；
- 红域检测：中心裁剪（visible x 8%–92%, y 8%–88%），8-连通最大红色（R>150,G<90,B<90）；面积≥15,000 才点击，否则等 0.6s 重截（≤4 次）；第2次选中尝试点 bbox 中心、第3次重新聚焦后点质心；
- 选中校验同上：Right1+Ctrl+S→x==start+2；Left1+Ctrl+S→x==start；校验中每次保存需 0.9s；
- 任务生成 seed 9，排除所有已有对（v1/v2/v3 manifest + seed4242 M371 对）。

## 2. 判定（锁定）
- **collected-ok**：≥27/30 有效 且所有步 dx 精确 ±2d（≤0.01）且 30/30 reset 且无残留 pid 且 QGIS canonical；
- **partial**：22–26 有效且清理/恢复通过；
- **fail**：<22 或 reset/清理失败。

## 3. 边界
- 数据仅供 M376 392×248 像素策略 v2 训练；本步 0 训练；不宣称 live 成功；不重训 Florence。
