# M379 预注册（Inkscape 像素策略 v3 live 评测重试：强化前台聚焦 `HWND_TOPMOST`+`SwitchToThisWindow`+fg 校验；10 新任务 seed 4244；0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 8.0/600 分钟；采集 6、cap null；本步 **0 训练、0 采集**——live 不保存截图）；live ≤15 分钟
> 背景：`M378` live **partial 7/10**——有效策略 episode **7/8 成功**；task1/3 为 reset 层 `selection_failed`（点击红域后 Right1+CtrlS 解析 x 未变，疑似前台焦点/点击未落到 Inkscape），task9 为 pred_x 偏差 −4.1 导致 dose=0 死区 err4。本步不改策略/控制器，仅强化 reset 前台聚焦（HWND_TOPMOST + SwitchToThisWindow + `GetForegroundWindow()==hwnd` 校验，每次重试前重新置顶聚焦），在 10 个新任务（seed 4244）上重测。
> `moves:` M5-V 主场景多样性（Sprint 2）：消除 reset 选中失败（前台焦点）以检验 Inkscape 像素策略 v3 能否达到 live strong ≥8/10。
> `expected_delta:` 策略 `policy_inkscape_v3.pt`（129,024 参数，392×248 输入，x_head×400）；10 新 tasks（seed 4244；排除 M369/M371/M373/M374/M375 全部已有对及 M378 seed4243 任务对）；每 task：新临时 SVG；最小化 QGIS；启动 Inkscape；`find_main_window` 等待屏内主窗 ≥900×600；**`ShowWindow(SW_RESTORE)` + `SetWindowPos(HWND_TOPMOST)` + `SetForegroundWindow` + ctypes `SwitchToThisWindow(hwnd, True)` + 标题栏点击兜底，循环确认 `GetForegroundWindow()==hwnd`（≤4 次）**；记录 `foreground_before/after/fg_ok`；点击左侧空白画布 + `5` + 等 0.65s；中心裁剪红域（≥15,000）点击选中（第2次尝试改 bbox 中心）+ 选中校验 Right1+CtrlS（+2）→ Left1+CtrlS 回起点，**每次重试前重新置顶/聚焦**（最多 3 次）；鼠标移开；≤8 步：截窗 visible→392×248 RGB + target_x/400 → 模型 pred_x → `dose=clamp(round((target_x−pred_x)/2),−15,15)` → 方向键 |dose| 次 → Ctrl+S 等 0.9s → 外部解析 SVG `rect@x`（不喂策略）→ |x−target_x|≤2.0 成功停；每 task 清理本次 pid+子进程；结束恢复 QGIS 并 bridge 核对 canonical；**strong = ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7/10；fail ≤5/10 或恢复失败**；0 训练/0 采集（不保存截图）；保存 `M379_RESULTS.md`+JSON。
> `stop_rule:` 一次 live 评测 ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；评测期间最小化 QGIS 结束恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口（置顶聚焦、空白点击、`5`、中心红 rect 点击、方向键、Ctrl+S）；不保存截图、不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 协议
- 同 M378 策略与控制器（不调参），仅 reset 聚焦强化：每次任务开始及每次选中重试前调用 `focus_window`（HWND_TOPMOST + SetForegroundWindow + ctypes SwitchToThisWindow + 标题栏点击 + 校验 fg）；任务进程结束时置顶窗口随之销毁。
- 任务生成 seed 4244，排除全部历史任务对（v1/v2/v3/v4 manifests + seed4242 + seed4243 M378 任务）。

## 2. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/选中/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 3. 边界
- 单 Inkscape 对象水平位置任务；0 训练/0 采集；不宣称跨应用/成本；不重训 Florence。
