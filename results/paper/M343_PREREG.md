# M343 预注册（blocking-instrument 只读探针）：非地图原生应用 + Electron 隔离候选（不依赖 UIA 的主场景候选选择）

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、0 采集**）；live ≤20 分钟
> 背景：M5-V 主场景 = 不依赖 UIA 的应用（策略观测仅像素/截图；独立终局验证器可用但不作策略输入）。已装候选：Scribus（SLA）、Inkscape（SVG）、KiCad（s-expr）、FreeCAD（FCStd/API）、Blender（bpy）、GIMP（XCF/PNG）、Pinta（待稳启动），以及 Electron：VS Code（临时 profile + scratch workspace，验证器工作区文件/CDP）、Obsidian（临时 vault，`.canvas` JSON；本步仅定位不启动个人配置）。本步只读启动空文档/隔离 profile，测窗口渲染/UIA/验证器可行性并排序（≥4 个测量为 probe-ok）。
> `moves:` M5-V 主线（不依赖 UIA 的真实应用，像素为主）：探测非地图原生应用与 Electron 隔离候选，选至少 1–2 个具有机械化终局验证器的 M5-V 对象。
> `expected_delta:` 每候选记录：exe、启动 s、win32gui 物理窗口 rect/title、渲染 std/颜色、UIA 具名数、终局 verifier 类型、隔离/安全 notes；**probe-ok = ≥4 个应用窗口测量成功且给出排序；partial=2–3；fail<2**；0 训练/0 采集。
> `stop_rule:` 每 app 仅空文档/临时 profile 启动一次（VS Code 用 `%TEMP%\m343_vscode_*` 隔离 + scratch workspace；Obsidian 仅定位 exe 不启动以免碰个人 vault）；不登录/不联网/不写用户文件/不改用户配置；仅终止本次启动 pid；失败一次记录继续下一个，不重试循环；0 训练/0 采集；QGIS pid 10408 不触碰。

## 1. 候选与协议
- 候选：Scribus、Inkscape、KiCad、FreeCAD、Blender、GIMP、VS Code（临时 `--user-data-dir`/`--extensions-dir` + `artifacts/computer_use/m5v/vscode_scratch`）、Obsidian（仅定位）。
- 每 app：`Popen` → win32gui 找新 pid 可见顶层窗 ≤15s（物理坐标）→ focus → 等 2.5s → 截屏窗口（裁剪屏幕交集）统计 mean/std/量化色 → UIA 2 层具名计数（≤3s）→ 关闭/终止仅本次 pid → 记录 remaining。
- verifier 预期：Scribus SLA XML、Inkscape SVG/`--query-all`、KiCad `.kicad_sch/.kicad_pcb` s-expr、FreeCAD FCStd/API、Blender bpy、GIMP XCF/PNG、VS Code workspace file/CDP、Obsidian `.canvas`/`.md`。

## 2. 判定（锁定）
- **probe-ok**：≥4 个候选窗口测量成功并输出含 verifier/渲染/UIA/隔离的排序与 top 1–2 推荐；
- **partial**：2–3 个；**fail**：<2 个。

## 3. 边界
- 只读启动/关闭空文档或隔离 profile；不保存/不登录/不编辑用户数据；0 训练/0 采集；不宣称任务/策略成立。
