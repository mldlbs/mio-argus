# M433 结果：可选第六候选 FreeCAD 26.3 链路探针 **partial**——headless `.FCStd` 生成成功、GUI 渲染（std 40.21/2337 色），但简单像素动作（点击中心+Right×5+Ctrl+S、拖拽 +60px+Ctrl+S）未改变 Document.xml Placement Px（0→0）→ 记录 blocker

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M433_PREREG.md`（probe-ok = 窗口渲染 + 动作后 `.FCStd` Document.xml Placement Px 增加 >0 + 无残留 + QGIS canonical；partial = 打开/渲染但像素动作未改变文档（记录 blocker）；fail = 无法打开/清理失败）
> 成本：**0 训练、0 采集**（blocking-instrument 探针）；live ~25s；今日训练预算 **3.1/600 分钟**、采集 **4（无上限）**。

---

## 1. 结果

- **headless 生成**：`freecadcmd.exe` Python 成功生成 `freecad_scratch/m433_probe.FCStd`（Part::Box `ProbeBox` 10×10×10 @ Base (0,0,0)；zip 含 `Document.xml` + `ProbeBox.Shape.brp`；Document.xml `Placement PropertyPlacement Px=0.0`）。
- **GUI**：`freecad.exe m433_probe.FCStd` 启动；主窗 `FreeCAD 26.3.0`（Qt6113QWindowOwnDCIcon，rect [372,196,1816,1039]）；首次启动对话框 `FreeCAD` 以 Esc 安全关闭；focus fg_ok=true；render mean 227.63 / **std 40.21** / **2337 色**；探针截图仅存 `freecad_scratch/m433_probe.png`。
- **像素动作尝试**：① 点击 3D 视图中心 + `Right`×5 + Ctrl+S → Document.xml Placement Px **0.0→0.0**；② 鼠标拖拽 +60px + Ctrl+S → Px **0.0→0.0**；sha `1199354ea84aace3` 前后相同 → **未改变文档**（FreeCAD 3D 视图无简单方向键/拖拽对象移动；需属性编辑器/变换工具等更复杂交互）。
- **清理/环境**：cleanup remaining=[]；无 FreeCAD 残留；QGIS 最小化/恢复 True，bridge `win maximize`+`set_extent` canonical 核验 scale **318059.20**、extent 精确一致。
- **预注册判定 partial**：窗口渲染成功但像素动作→文档外部校验未成立 → **记录 blocker：FreeCAD 26.3 无简单像素移动链路，不强行扩展第六类别**。

## 2. 边界

- 仅探针（blocking-instrument）；0 训练/0 采集；未建立 FreeCAD 任务/数据/策略；不宣称第六类别 live；不重训 Florence。

## 3. 下一步（`M434`：M5-V FreeCAD 第六候选 blocker 与边界收口；blocking-instrument 文档/状态；0 训练/0 采集）

- 预注册草案：blocking-instrument 文档/状态收口（0 训练/0 采集；不启动 GUI/不联网）：在 `M5_REAL_GUI_REPORT.md` 新增 M5-18 行（FreeCAD 26.3 第六候选探针 partial/blocker：headless `.FCStd` 生成 + GUI 渲染 std 40.21/2337 色，但点击/方向键/拖拽均未改变 Document.xml Placement Px → 无简单像素移动链路，未建数据/策略/live）+ 变更记录 v1.80；`GOAL_MILESTONES.md` 追加 v1.52；`AUTONOMY_STATE.json` M5_V_main detail/attention 记录 M433 blocker；`check_status_numbers.py` 验证；保存 `M434_RESULTS.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M433：可选第六候选 FreeCAD 26.3 链路探针 **partial/blocker**（headless `.FCStd` 生成成功、GUI 渲染 std 40.21/2337 色、首启对话框 Esc 关闭；点击中心+Right×5+Ctrl+S 与拖拽 +60px+Ctrl+S 均未改变 Document.xml Placement Px 0→0；无残留；QGIS canonical 精确；0 训练/0 采集）；下一步 M434 FreeCAD blocker/边界收口 |
