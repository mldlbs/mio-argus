# M365 预注册（Sprint 2 非地图/非 Electron 应用启动；blocking-instrument）：Inkscape 临时 SVG 文档窗渲染标定（0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 5.0/600 分钟；采集 2/2；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M5-V 主场景要求应用多样性（用户明确要求非地图、含 Electron 类）；QGIS 跨 extent 路线连续 3 次 fail 后按 §5 冻结并换路。VS Code 隔离 Electron 标定连续 2 次 partial（M344/M345：文件未变）已挂起；M343 探针显示 **Inkscape** exe 可用、SVG/`--query-all` 终局验证清晰，但启动窗偏屏（y>1440）未测到渲染。本步为 Sprint 2 blocking-instrument：验证 Inkscape 临时 SVG 文档窗能否移回屏内并渲染，为像素-only 可逆任务标定做准备。
> `moves:` M5-V 主场景多样性（Sprint 2）：为非地图/非 Electron 应用（Inkscape 矢量绘图）建立像素观测可用的窗口/渲染/终局验证基线。
> `expected_delta:` 在 `artifacts/computer_use/m5v/inkscape_scratch/` 生成临时 SVG（400×300，含 1 rect + 1 circle）；启动 `C:\Program Files\Inkscape\bin\inkscape.exe <svg>`；win32gui 找新 pid 文档窗（≤8s）；若 rect 偏屏/越界用 `MoveWindow(hwnd,80,80,1200,800)`+`SetForegroundWindow` 移回屏内；等 2.5s；截窗渲染 stats（mean/std/颜色数），UIA 2 层具名数；验证 `inkscape.com --query-all <svg>` CLI 返回对象几何；关闭/终止仅本次启动 pid+子进程并核对无残留；**open-render-ok = 文档窗在屏内（可见区域≥800×500）且渲染 std≥5 且颜色≥20 且 SVG XML 可解析且 CLI 可用且无残留 pid；partial = 渲染成功但某项缺失；fail = 渲染失败/窗口无法移回**；0 训练/0 采集；保存 `M365_RESULTS.md`+JSON。
> `stop_rule:` 一次探针 ≤10 分钟；0 训练、0 采集；仅生成/使用 `artifacts/computer_use/m5v/inkscape_scratch/` 下临时 SVG 与本次启动的 Inkscape 进程；不点击/不输入/不保存用户文件、不碰个人配置/vault/网络；结束核对无残留 pid；仅本次启动 pid 可终止；失败记录，下一步换 Scribus/KiCad/FreeCAD 候选（M343 已测启动窗渲染），不重训 Florence。

## 1. 步骤
1. 生成 `artifacts/computer_use/m5v/inkscape_scratch/m365_probe.svg`（400×300；rect fill `#d33`、circle fill `#36c`，带 id）；`xml.etree` 解析校验记录对象数/尺寸；
2. `subprocess.Popen([inkscape.exe, svg])`；记录 pid；
3. 轮询 win32gui 可见窗口匹配 pid 或其后代，取面积最大且 w≥250,h≥150 的文档窗（记录 title/class/rect）；
4. 若 rect 与屏幕 2560×1440 交集不足/偏屏：`win32gui.MoveWindow(hwnd, 80, 80, 1200, 800, True)` → `SetForegroundWindow`（异常记录）；
5. 等 2.5s，读取 rect 并截可见区域渲染 stats + UIA walk_named(2 层)；
6. `subprocess.run([inkscape.com, "--query-all", svg], timeout=15)` 记录 returncode/stdout 行数/前几条；
7. 结束：对本次启动 pid 及其子进程 terminate/kill（仅这些），等 1s，psutil 核对无残留；
8. 判定写入 JSON+MD。

## 2. 判定（锁定）
- **open-render-ok**：文档窗可见区域 ≥800×500 且 std_gray ≥5 且 quantized colors ≥20 且 SVG 可解析（≥2 对象）且 CLI returncode==0 且有输出行 且 无残留 pid；
- **partial**：渲染成功（std≥5/颜色≥20）但 CLI/尺寸/清理某项不满足；
- **fail**：窗口找不到或渲染失败（std<5 或颜色<20）或无法移回屏内；记录原因。

## 3. 边界
- 仅只读探针 + 生成临时 SVG；不点击/不输入/不保存；不修改用户文件/配置；0 训练/0 采集；不宣称像素任务/策略成立；不重训 Florence。
