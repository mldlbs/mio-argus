# M428 预注册（第五非地图类别候选探针——KiCad 10 pcbnew EDA：像素点击 + M 移动 + `.kicad_pcb` 文本外部校验；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M5-V 已有四个非地图类别 live 各 30/30（Inkscape/Scribus/Blender/GIMP = 120/120，150 步）与跨类别专用性边界（M426）。本步探测第五非地图类别候选：已确认本机安装 KiCad 10.0（`%LOCALAPPDATA%\Programs\KiCad\10.0\bin\pcbnew.exe` + `python.exe`，pcbnew Python 可 headless 创建 `.kicad_pcb`）与 FreeCAD 26.3；本步用 KiCad 做链路探针：headless pcbnew Python 生成最小 `.kicad_pcb`（单 footprint `Probe:ProbeFP` + 20×10 mm SMD pad 位于 (60,60) mm），GUI 打开、像素检测 pad、点击中心、按 `M` 移动并点击新位置、Ctrl+S，解析 `.kicad_pcb` footprint `(at x y)` 外部校验。
> `moves:` M5-V 主场景多样性：探测第五非地图类别（KiCad 10 EDA/PCB）的可验证像素动作→`.kicad_pcb` 文本外部校验链路。
> `expected_delta:` 写 `artifacts/computer_use/m5v/kicad_scratch/m428_gen.py` 并用 KiCad python.exe 生成 `m428_probe.kicad_pcb`（`pcbnew.BOARD()`；`FOOTPRINT` LIB_ID `Probe:ProbeFP` 位于 (60,60) mm；SMD RECT pad 20×10 mm 位于 (60,60)；`pcbnew.SaveBoard`）；解析初始 footprint `(at 60 60)` 与 sha；最小化 QGIS（按标题）；启动 `pcbnew.exe m428_probe.kicad_pcb`；枚举本次 pid+后代可见窗口（主窗 + 首次启动设置/欢迎对话框）；对额外对话框用 UIA 读取并安全关闭（优先 关闭/取消/确定/Close/Cancel/OK；不登录/不联网）；`MoveWindow` 到 [120,80,1800,1050]；`focus_fixed`；等待渲染（最多 25s）；探针截图仅存 `kicad_scratch/m428_probe.png`（不入数据集）；**像素检测红色/铜色 pad 连通域**（先用 R≥150,R−G≥60,R−B≥60 红阈值；area≥5,000）；点击 pad 中心 → 按 `m` → 鼠标移到中心 +60px 点击放置 → Ctrl+S 等 1.2s；清理本次 pid+子进程；解析 `.kicad_pcb` footprint `(at x y)` 期望 x 增加 >0（记录实际 delta）与文件 sha 变化；恢复 QGIS canonical（win maximize + set_extent + 校验 extent）；**probe-ok = GUI 窗口渲染 + pad 像素可检测（area≥5,000）+ 移动后 `.kicad_pcb` footprint at.x 增加 >0 + 无残留 pid + QGIS canonical；partial = 打开/渲染但 pad 检测或移动/外部校验未成立；fail = 无法打开/清理失败**；0 训练/0 采集；保存 `M428_RESULTS.md`+JSON。
> `stop_rule:` 一次探针 ≤10 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/kicad_scratch/` 临时 `.kicad_pcb`/脚本/截图及本次启动 pcbnew pid；只操作本次启动窗口；不登录/不联网/不碰用户文件与配置；仅终止本次 pid+子进程；恢复 QGIS canonical 并核验；失败记录 blocker 并下一步转 FreeCAD 候选；不重训 Florence。

## 1. 判定（锁定）
- **probe-ok**：GUI 渲染 + pad 像素可检测（area≥5,000）+ 移动后 `.kicad_pcb` footprint `(at x y)` x 增加 >0 + 无残留 + QGIS canonical；
- **partial**：打开/渲染但 pad 检测或移动/外部校验未成立；
- **fail**：无法打开/清理失败。

## 2. 边界
- 仅探针（blocking-instrument）；0 训练/0 采集；不宣称 KiCad 任务/数据成立；不重训 Florence。
