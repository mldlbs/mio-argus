# M401 预注册（Scribus 像素动作→SLA 外部校验链路确认；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-21（今日训练 0/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M400 Scribus DTP 链路探针 probe-ok——UIA 按钮 rect 点击 `关闭` 成功关闭 `警告` 模态，主窗在屏内渲染（std 32.09/1505 色），SLA 23 页/22 对象可解析，无残留、QGIS canonical；但像素动作→SLA 未确认（`fg_ok=false`，点击未落到 Scribus）。本步为 blocking-instrument：用 `focus_window_no_restore` 置前主窗，像素检测白色页面区域并把页 0 对象（XPOS 589.6008/YPOS 56.0016/W 338.4/H 576；页面 432×648 pt）映射到屏幕，点击对象中心 → Right×5 → Ctrl+S → 解析 SLA `PAGEOBJECT[OwnPage=0]` 的 XPOS 变化，确认外部校验链路。
> `moves:` M5-V 主场景多样性：确认第二非地图类别 Scribus DTP 的可验证像素动作→SLA XML 外部校验链路。
> `expected_delta:` 复制模板 SLA → `artifacts/computer_use/m5v/scribus_scratch/m401_probe.sla`；最小化 QGIS（按标题）；启动 Scribus；枚举本次 pid+后代窗口，检测 `警告` 并用 UIA 按钮 bounding rect 点击 `关闭`/`确定` 关闭；等待主窗绘制；`focus_window_no_restore`（topmost+SetForegroundWindow+SwitchToThisWindow+标题栏点击）置前主窗并记录 `fg_ok`；截取主窗探针图（仅存 `scribus_scratch/m401_probe.png`，不入数据集）并用白色阈值+连通域检测页面 bbox（面积≥80,000、宽高比≈0.667 优先）；按对象相对页面位置 (0.525, 0.5) 点击对象中心；Right×5（0.12s 间隔）→ Ctrl+S 等 1.2s；解析 SLA 前后全部 PAGEOBJECT 坐标/文件 sha/大小；清理本次 pid+子进程；恢复 QGIS 并 bridge 核对 canonical；**link-ok = 主窗置前且 SLA 任一 PAGEOBJECT XPOS 增加 >0（预期 5 键×步长，记录实际 delta）且文件已保存（sha 变化）；partial = 主窗置前/渲染但 SLA 无变化（点击未选中或编辑模式）；fail = 无主窗/渲染失败/清理失败**；0 训练/0 采集；保存 `M401_RESULTS.md`+JSON。
> `stop_rule:` 一次探针 ≤10 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/scribus_scratch/` 临时 SLA 副本与探针截图及本次启动 Scribus pid；只操作本次启动窗口；不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical；若 link 失败记录 blocker 并下一步转 KiCad/FreeCAD/Electron 候选；不重训 Florence。

## 1. 判定（锁定）
- **link-ok**：主窗置前且 SLA PAGEOBJECT XPOS 增加 >0 且文件保存（sha 变化）；
- **partial**：主窗置前/渲染但 SLA 无变化；
- **fail**：无主窗/渲染失败/清理失败。

## 2. 边界
- 仅探针；0 训练/0 采集；不宣称 Scribus 任务成立；不重训 Florence。
