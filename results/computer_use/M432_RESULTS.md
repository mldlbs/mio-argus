# M432 结果：M5-V 只读健康检查/维护 **health-ok**——QGIS canonical（scale 318059.20 + extent 精确一致）、无残留应用进程、unpushed=0

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M432_PREREG.md`（health-ok = QGIS ping/canvas ok 且 scale+extent canonical 且无残留应用进程；health-record-only = 任一异常仅记录）
> 成本：**0 训练、0 采集**（只读检查）；不启动 GUI/不联网/不修改环境。

---

## 1. 检查结果

- **QGIS bridge**：ping ok（QGIS 3.44.15-Solothurn，pid 23908）；canvas ok，rect [300,123,1956,1241]，scale **318059.1985124024**，extent **`[115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]`** → **canonical = true**。
- **残留应用进程**：Inkscape/Scribus/Blender/GIMP/pcbnew/FreeCAD/KiCad 枚举 **0 个**。
- **git**：`unpushed = 0`；`git status --short` 90 行（均为先前存在的无关 dirty 文件，如 AGENTS.md、duck_*、部分 results 等；未改动/未提交）。
- **判定 health-ok**；结果 `results/computer_use/m432_health_check.json`。

## 2. 边界

- 仅只读健康检查；无新实验/采集/训练；不重训 Florence。

## 3. 下一步（`M433`：可选第六候选 FreeCAD 26.3 链路探针；blocking-instrument；0 训练/0 采集）

- 预注册草案：FreeCAD 26.3（`%LOCALAPPDATA%\Programs\FreeCAD 26.3\bin\freecadcmd.exe`/`freecad.exe`）：headless freecadcmd Python 生成最小 `.FCStd`（Part Box 位于 x=start；外部校验解压 `.FCStd` zip 的 `Document.xml` 读取 `Placement`/`Base x`）；GUI 打开、处理首次启动模态、窗口渲染、像素检测目标对象、尝试简单像素/键盘动作、外部解析 Document.xml 变化；**probe-ok = 窗口渲染 + 对象像素可检测 + 动作改变外部文档校验 + 无残留 + QGIS canonical 精确；partial/fail 记录**；0 训练/0 采集；保存 `M433_RESULTS.md`+JSON。
- 若 FreeCAD 像素移动不可行则记录 blocker（不强行扩展）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M432：M5-V 只读健康检查 **health-ok**（QGIS canonical scale 318059.20 + extent 精确；无残留 Inkscape/Scribus/Blender/GIMP/pcbnew/FreeCAD/KiCad 进程；unpushed=0；git status 90 行均为既有无关 dirty 文件；0 训练/0 采集）；下一步 M433 可选 FreeCAD 第六候选探针 |
