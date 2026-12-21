# M433 预注册（可选第六非地图类别候选 FreeCAD 26.3 链路探针；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M5-V 已有四类别 120/120 live + KiCad 第五候选 probe-ok/calib-ok 边界（M428/M429）；M432 健康检查 canonical。本步可选探测第六候选 FreeCAD 26.3（`%LOCALAPPDATA%\Programs\FreeCAD 26.3\bin\freecadcmd.exe`/`freecad.exe`，已确认 freecadcmd Python 可 headless 生成 `.FCStd` zip，Document.xml 含 `PropertyPlacement Px`）。
> `moves:` M5-V 主场景多样性：可选第六候选 FreeCAD 26.3 链路探针（3D CAD）。
> `expected_delta:` 写 `artifacts/computer_use/m5v/freecad_scratch/m433_gen.py` 用 freecadcmd 生成 `m433_probe.FCStd`（Part::Box ProbeBox 10×10×10 @ Base (0,0,0)）；解析 zip Document.xml `Placement PropertyPlacement Px` 初始 0.0 与 sha；最小化 QGIS；启动 `freecad.exe m433_probe.FCStd`；枚举本次 pid+后代可见窗口，处理首次启动模态（UIA 按钮安全关闭，不登录/不联网）；等主窗（≥900×600）；MoveWindow [120,80,1800,1050]；`focus_fixed`；等待渲染（最多 25s）；探针截图仅存 `freecad_scratch/m433_probe.png`；尝试简单像素/键盘动作（点击 3D 视图中心 + 方向键 Right×5 + Ctrl+S；若无效再尝试鼠标拖拽 +60px + Ctrl+S）；清理本次 pid+子进程；解析 `.FCStd` Document.xml `Placement Px` 是否变化（期望 >0）；恢复 QGIS canonical（win maximize + set_extent + 校验 extent）；**probe-ok = 窗口渲染 + 动作后 Document.xml Placement Px 增加 >0 + 无残留 + QGIS canonical；partial = 打开/渲染但像素动作未改变文档（记录 blocker：FreeCAD 无简单像素移动/方向键控制）；fail = 无法打开/清理失败**；0 训练/0 采集；保存 `M433_RESULTS.md`+JSON。
> `stop_rule:` 一次探针 ≤10 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/freecad_scratch/` 临时 `.FCStd`/脚本/截图及本次启动 FreeCAD pid；只操作本次启动窗口；不登录/不联网/不碰用户文件与配置；仅终止本次 pid+子进程；恢复 QGIS canonical 并核验；若像素移动不可行记录 blocker，不强行扩展；不重训 Florence。

## 1. 判定（锁定）
- **probe-ok**：窗口渲染 + 动作后 `.FCStd` Document.xml Placement Px 增加 >0 + 无残留 + QGIS canonical；
- **partial**：打开/渲染但像素动作未改变文档（记录 blocker）；
- **fail**：无法打开/清理失败。

## 2. 边界
- 仅探针（blocking-instrument）；0 训练/0 采集；不宣称 FreeCAD 任务/数据成立；不重训 Florence。
