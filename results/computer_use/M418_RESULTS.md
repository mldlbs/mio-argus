# M418 结果：第四非地图类别候选 GIMP 3 光栅编辑链路探针 **probe-ok**——headless GIMP Python 生成 XCF（白底+红色图层 `probe_red` @ (60,60)），GUI 像素检测红域 area 21,004、点击 Move 工具 + 拖拽 +60px + Ctrl+S → headless 读取 `probe_red` offsets x 60→115（Δ +55）

> 日期：2026-12-21（今日训练 1.9/600、采集 3 cap null）　预注册：`M418_PREREG.md`（probe-ok = GUI 渲染 + 红域 area≥5,000 + 方向键后 headless XCF offsets.x 增加 >0 + 无残留 + QGIS canonical；partial = 打开/渲染但红域检测或移动/外部校验未成立；fail = 无法打开/清理失败；实测改为像素拖拽动作，见尝试记录）
> 成本：**0 训练、0 采集**（blocking-instrument 探针）；最终尝试 ~30s；今日训练预算 **1.9/600 分钟**、采集 **3（无上限）**。

---

## 1. 候选与尝试记录

- 候选：`%LOCALAPPDATA%\Programs\GIMP 3`（GIMP 3.2.6，`gimp-console-3.exe` + `gimp-3.exe`）；headless Python `gimp-console-3.exe -i -d -f --batch-interpreter=python-fu-eval` 可创建/保存/读取 XCF。
- 尝试 1：窗口等待把 `GIMP 启动` splash（1025×700）当成主窗，随后把真正主窗 `GNU 图像处理程序` 当对话框点 `关闭` → fail；修复：等待标题不含 `启动/Starting` 且 ≥900×600 的主窗，仅关闭小对话框（`关于 GIMP`）。
- 尝试 2：主窗找到（标题 `m418_probe.xcf-1.0 ... GIMP`，MoveWindow [120,80,1800,1050]），render std 56.4/2794 色，红域 area 21,004；点击红域中心 + 按键 `m` + Right×5 + Ctrl+S → XCF offsets 仍 (60,60)（sha 未变）→ partial；诊断截图显示活动工具仍是**画笔**（`m` 键未切换 Move 工具）。
- 尝试 3–4：改为拖拽 +60px；按键 `m` 无效、像素点击工具箱图标坐标 (19,67) 也点错（裁剪放大确认 Move 图标实际在窗口局部 (32,103)）→ offsets 仍 60 → partial。
- 尝试 5（最终）：像素点击 Move 工具图标（窗口局部 (32,103)）→ 点击红域中心选中 `probe_red` 图层 → 从红域中心拖拽 +60px → Ctrl+S：XCF `probe_red` offsets **x 60→115（Δ +55）**、y 60 不变；sha `195137195312ccc7`→`cf8a66dc94050e2f`；窗口渲染 mean 76.23/std 56.37/2768 色；cleanup killed [34928] remaining=[]；QGIS 最小化/恢复 True，bridge 核验 scale **318059.20** 且 extent 与 canonical 完全一致（恢复时 `win maximize` + `set_extent` canonical；修复了尝试 1 后观察到的 QGIS canvas rect 1289/extent y 39.368 漂移）。

## 2. 关键经验

- GIMP 3.2 首次启动有 `GIMP 启动` splash 与 `关于 GIMP` 对话框；主窗标题含文件名与 `GIMP`；需等待 splash 消失/排除。
- GIMP 3 单键工具快捷键（`m`）在此环境未切换工具；**像素点击工具箱 Move 图标（窗口局部 (32,103)）**可靠；拖拽画布移动图层；Ctrl+S 直接保存 XCF；headless `Gimp.file_load` + `layer.get_offsets()` 是可靠外部校验（探针图/裁剪仅存 `gimp_scratch/`，不入数据集）。

## 3. 边界

- 仅链路探针（blocking-instrument）；0 训练/0 采集；未建立 GIMP 任务/数据/策略；拖拽 60px 得 Δ +55px（非 1:1，后续需标定）；不宣称跨应用/成本；不重训 Florence。

## 4. 下一步（`M419`：GIMP 任务族标定——选中校验 + 剂量-响应 d∈{1,3,6,10}；0 训练/0 采集）

- 预注册草案：对每个 d∈{1,3,6,10}：headless GIMP 生成全新 `gimp_scratch/m419_dose{d}.xcf`（同 M418：400×300 白底 + `probe_red` 180×120 `#d33a3a` @ (60,60)）；启动 GIMP GUI，等主窗（排除 splash），关闭小对话框（关于 GIMP 等），MoveWindow [120,80,1800,1050]，focus_fixed，红域检测 area≥5,000；**像素点击 Move 工具图标 (32,103)** → 点击红域中心 → 按 `Right`×d（0.15s 间隔）→ Ctrl+S 等 1.8s → 清理 pid+子进程 → headless 读取 `probe_red` offsets 计算 dx（期望 dx == d 精确 ≤0.01；若方向键不移动记录实际并判 partial）；**d=1 选中校验**：Right×1 → +1 → Left×1 → 回 60；每 run 清理；恢复 QGIS canonical（win maximize + set_extent + 校验 extent）；**calib-ok = 红域检测 + 四剂量 dx 精确 == d + d=1 选中校验回 60 + 无残留 + QGIS canonical；partial = 选中校验通过但剂量偏差或方向键无效；fail = 打开/清理失败**；0 训练/0 采集；保存 `M419_RESULTS.md`+JSON。
- 若方向键无效（partial）→ M420 改为拖拽剂量-响应标定（drag Δpx∈{20,40,60,80} → offsets dx 映射）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M418：第四非地图类别候选 GIMP 3 链路探针 **probe-ok**（5 次尝试：splash/主窗误判→过滤标题；`m` 键未切工具+Move 图标坐标错→裁剪定位 (32,103)；最终 Move 工具像素点击 + 拖拽 +60px + Ctrl+S → XCF `probe_red` offsets x 60→115 Δ+55、sha 变化、无残留、QGIS canonical 精确核验；0 训练/0 采集）；下一步 M419 GIMP 任务族标定（方向键剂量-响应） |
