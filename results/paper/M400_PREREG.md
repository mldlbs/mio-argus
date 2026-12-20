# M400 预注册（M5-V 第二非地图类别 Scribus DTP 像素任务链路探针；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-21（今日训练预算 0/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：显式视口 v7 在 Inkscape（矢量）已 30/30 live strong；M5-V 需要更多非地图/非 Electron 应用类别可复用。M372 已证 Scribus 1.6.6 打开模板 SLA 文档窗渲染（doc-window-ok）但存在 `警告` 模态框 [1075,649,413,131] 未处理，且未验证像素操作→SLA 外部校验。本步为 blocking-instrument：读取/安全关闭警告框，确认主窗渲染，并测试像素操作→SLA XML 外部验证链路（或记录 blocker）。
> `moves:` M5-V 主场景多样性：在第二非地图类别（Scribus DTP）上验证可验证像素任务链路（警告处理 + 像素动作→SLA XML 外部校验）。
> `expected_delta:` 复制模板 `Lulu_and_Createspace_6x9_paper_book.sla` 到 `artifacts/computer_use/m5v/scribus_scratch/m400_probe.sla`；最小化 QGIS（按标题）；启动 `Scribus.exe m400_probe.sla`；轮询 ≤20s 枚举本次 pid+后代可见窗口，记录 title/rect；若存在 `警告` 模态框：通过 win32 子控件/UIA 2 层只读读取文本/按钮；置前并尝试 `Enter` 安全关闭（若仍在则 `Esc`，再尝试点击文本含 确定/OK/关闭/Close 的按钮中心），记录关闭结果；确认主文档窗在屏内渲染（render stats std/颜色）；解析 SLA XML（页/对象数、文件大小/mtime/sha）；**像素操作→SLA 校验测试**：置前主窗，像素点击页面画布中心，按 Right×5，Ctrl+S 等 0.8s，解析 SLA 对比 before/after（sha/对象 XPOS/YPOS/文件大小/是否被改写）；清理仅本次 pid+子进程；恢复 QGIS 并 bridge 核对 canonical；记录 `warning_dialog` 文本/按钮/关闭方法、`main_render`、`sla_before/after`、`pixel_action_changed`、cleanup；**probe-ok = 警告框关闭（或不存在）且主窗在屏内渲染 std≥5/颜色≥20 且 SLA XML 可解析 且 无残留 pid 且 QGIS canonical；partial = 主窗渲染但警告/像素→SLA 链路某项未完成；fail = 无主窗/渲染失败/清理失败**；0 训练/0 采集；保存 `M400_RESULTS.md`+JSON。
> `stop_rule:` 一次探针 ≤10 分钟；0 训练、0 采集；仅 `artifacts/computer_use/m5v/scribus_scratch/` 临时 SLA 副本与本次启动 Scribus pid；只操作本次启动窗口；不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录 blocker 并下一步转 KiCad/FreeCAD/Electron 候选；不重训 Florence。

## 1. 判定（锁定）
- **probe-ok**：警告关闭/不存在 + 主窗在屏内渲染（std≥5/colors≥20）+ SLA 可解析 + 无残留 pid + QGIS canonical；
- **partial**：主窗渲染成功但警告关闭/像素→SLA 某项未完成；
- **fail**：无主窗或渲染失败或清理失败。
- 像素→SLA 外部校验结果（`pixel_action_changed`）单独记录，作为下一步任务化依据。

## 2. 边界
- 仅探针；0 训练/0 采集；不宣称 Scribus 任务成立；不重训 Florence。
