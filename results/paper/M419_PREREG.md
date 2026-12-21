# M419 预注册（GIMP 3 任务族标定：选中校验 + 方向键剂量-响应 d∈{1,3,6,10}；0 训练/0 采集）

> 日期：2026-12-21（今日训练 1.9/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**）；live ≤12 分钟
> 背景：M418 已确认第四非地图类别候选 GIMP 3 链路（probe-ok）：headless GIMP Python 生成 XCF（400×300 白底 + `probe_red` 180×120 `#d33a3a` @ offsets (60,60)）；GUI 排除 splash、红域检测 area 21,004、像素点击 Move 工具图标（窗口局部 (32,103)）+ 拖拽 +60px + Ctrl+S → headless offsets x 60→115（Δ +55）。本步标定 GIMP 任务族：**Move 工具像素点击后方向键 Right×d 是否移动图层**（d∈{1,3,6,10}，期望 offsets.x = 60+d）与 d=1 选中校验（Right1 → +1，Left1 → 回 60）；若方向键无效则记录 partial 并在下一步转拖拽剂量标定。
> `moves:` M5-V 主场景多样性：标定第四非地图类别 GIMP 3 任务族（选中校验 + 方向键剂量-响应，headless XCF offsets 外部校验）。
> `expected_delta:` 对每个 d∈{1,3,6,10}：headless GIMP Python 生成全新 `artifacts/computer_use/m5v/gimp_scratch/m419_dose{d}.xcf`（同 M418 场景：白底 + `probe_red` 180×120 `#d33a3a` @ (60,60)）；校验初始 offsets (60,60)；最小化 QGIS；启动 GIMP GUI；等待主窗（标题不含 `启动`/`Starting` 且 ≥900×600，排除 splash）；关闭小对话框（`关于 GIMP` 等，UIA 按钮或 Esc）；`MoveWindow` 到 [120,80,1800,1050]；`focus_fixed`；红域检测 area≥5,000；**像素点击 Move 工具图标（窗口局部 (32,103)）** → 点击红域中心 → 按 `Right`×d（0.15s 间隔）→ Ctrl+S 等 1.8s；清理本次 pid+子进程；headless 读取 `probe_red` offsets 计算 dx（期望 **dx == d 精确 ≤0.01**；若首次未移动重试最多 3 次，每次重新像素点击 Move 工具并点击红域中心）；**d=1 选中校验**：Right×1 验证 +1 后，按 `Left`×1 → Ctrl+S → offsets 应回到 60.0；每 run 记录 dialogs/focus/render/red/click/offsets/sha/cleanup；结束恢复 QGIS 并 bridge 核验 `win maximize` + `set_extent` canonical（scale 318059.20 + extent 完全一致）；**calib-ok = 红域检测 + 四剂量 dx 全部精确 == d（≤0.01）+ d=1 选中校验回到 60 + 无残留 + QGIS canonical；partial = 选中校验通过但剂量偏差或方向键无效；fail = 打开/清理失败**；0 训练/0 采集；保存 `M419_RESULTS.md`+JSON。
> `stop_rule:` 一次标定 ≤12 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/gimp_scratch/` 临时 XCF/脚本/截图及本次启动 GIMP pid；只操作本次启动窗口；不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical 并核验；失败记录 blocker；不重训 Florence。

## 1. 判定（锁定）
- **calib-ok**：红域检测 + 四剂量 dx 精确 == d + d=1 选中校验回 60 + 无残留 + QGIS canonical；
- **partial**：选中校验通过但剂量偏差或方向键无效；
- **fail**：打开/清理失败。

## 2. 边界
- 仅标定（blocking-instrument）；0 训练/0 采集；不宣称 GIMP 策略/数据；不重训 Florence。
