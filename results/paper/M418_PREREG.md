# M418 预注册（第四非地图类别候选探针——GIMP 3 光栅图像编辑：像素点击 + 方向键移动图层 + headless XCF 外部校验；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-21（今日训练 1.9/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M5-V 已有三个非地图类别 live 各 30/30（Inkscape 30/30 + Scribus 30/30 + Blender 30/30 = 90/90，113 步）与本地推理成本测量（M416）。本步探测第四非地图类别候选：`%LOCALAPPDATA%\Programs\GIMP 3`（GIMP 3.2.6，已确认 `gimp-console-3.exe` 支持 python-fu-eval 批处理）或 FreeCAD 26.3/KiCad（若 GIMP 失败则下一步转候选）。用 headless GIMP Python 生成最小 XCF（400×300 白底 + 红色图层 `probe_red` 180×120 位于 (60,60)），GUI 打开、像素检测红块、点击中心、按 `M`（移动工具）+ `Right`×5、Ctrl+S，headless 读取图层 offsets 外部校验。
> `moves:` M5-V 主场景多样性：探测第四非地图类别（GIMP 3 光栅编辑）的可验证像素动作→XCF 外部校验链路。
> `expected_delta:` 写 `artifacts/computer_use/m5v/gimp_scratch/m418_gen.py` 并用 `gimp-console-3.exe -i -d -f --batch-interpreter=python-fu-eval` 生成 `m418_probe.xcf`（`Gimp.Image.new(400,300,RGB)`；白色背景层；`probe_red` 图层 180×120 填充 `#d33a3a`、`set_offsets(60,60)`；`Gimp.file_save`）；headless 读取初始 `probe_red.get_offsets()` 期望 (60,60) 并记录 sha；最小化 QGIS（按标题）；启动 `gimp-3.exe m418_probe.xcf`；枚举本次 pid+后代可见窗口（主窗 + 可能的首次启动欢迎/提示对话框）；对额外对话框用 UIA 读取并安全关闭（优先 关闭/取消/确定/Close/Cancel/OK；不登录/不联网）；`focus_fixed` 置前主窗；等待渲染（最多 25s）；探针截图仅存 `gimp_scratch/m418_probe.png`（不入数据集）；**像素检测红色连通域**（R≥150、R−G≥60、R−B≥60；area≥5,000）；按 `m`（移动工具）→ 点击红域中心 → `Right`×5（0.15s 间隔）→ Ctrl+S 等 1.5s；清理本次 pid+子进程；headless GIMP 读取 `probe_red.get_offsets()` 期望 x=65（+5 px；记录实际 delta）与文件 sha 变化；恢复 QGIS 并 bridge 核对 canonical；**probe-ok = GUI 窗口渲染 + 红域像素可检测（area≥5,000）+ 方向键后 XCF 外部校验 offsets.x 增加 >0（期望 +5）+ 无残留 pid + QGIS canonical；partial = 打开/渲染但红域检测或移动/外部校验未成立；fail = 无法打开/清理失败**；0 训练/0 采集；保存 `M418_RESULTS.md`+JSON。
> `stop_rule:` 一次探针 ≤10 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/gimp_scratch/` 临时 XCF/脚本/探针截图及本次启动 GIMP pid；只操作本次启动窗口；不登录/不联网/不碰用户文件与配置；仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录 blocker 并下一步转 FreeCAD/KiCad 候选；不重训 Florence。

## 1. 判定（锁定）
- **probe-ok**：GUI 渲染 + 红域 area≥5,000 + 方向键后 headless XCF offsets.x 增加 >0 + 无残留 + QGIS canonical；
- **partial**：打开/渲染但红域检测或移动/外部校验未成立；
- **fail**：无法打开/清理失败。

## 2. 边界
- 仅探针（blocking-instrument）；0 训练/0 采集；不宣称 GIMP 任务/数据成立；不重训 Florence。
