# M409 结果：第三非地图类别候选 Blender 3D 链路探针 **probe-ok**——headless 生成红色/品红立方体 .blend，GUI 像素检测品红块 area 8,888、点击中心 + `G`→`X`→`5`→`Enter` + Ctrl+S，headless 外部校验 `ProbeCube.location.x` 0.0→5.0

> 日期：2026-12-21（今日训练 1.2/600、采集 2 cap null）　预注册：`M409_PREREG.md`（probe-ok = GUI 渲染 + 红域 area≥5,000 + 键盘变换后 headless 读取 location.x 增加 >0 + 无残留 + QGIS canonical；partial = 打开/渲染但红域检测或变换/外部校验未成立；fail = 无法打开/清理失败）
> 成本：**0 训练、0 采集**（blocking-instrument 探针）；最终尝试 18.5s；今日训练预算 **1.2/600 分钟**、采集 **2（无上限）**。

---

## 1. 候选与尝试记录

- 原计划优先 draw.io：`C:\Program Files\draw.io` 目录为空（未安装可执行文件）→ 按预注册切换 Blender 5.3（`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`，已确认安装）。
- 尝试 1：GUI 窗口初始位于屏幕外 `[227,1432,1936,1168]`（可见仅 8px）→ fail；修复：`MoveWindow` 到 `[120,80,1800,1050]`。
- 尝试 2：窗口在屏内渲染（std 20.79/1648 色），但红域检测仅命中坐标轴线（area 1,273）；诊断截图发现 Blender 5.3 首次启动 **Quick Setup/Import Preferences 启动页**遮挡视口，且红色 X 轴线与红色立方体混淆 → 改为点击视口空白处关闭启动页、立方体改 **品红色（0.9,0.1,0.9）size 2.0**、专用品红检测。
- 尝试 3：品红块 area 4,999（刚低于 5,000 阈值），按键间隔过短（0.18s）→ x 仍 0.0 → partial；加大立方体 size 2.0 并放慢按键。
- 尝试 4–5：品红块 area 8,888，但 `render_stats` 后按键序列未启动 Grab，`X` 被解释为 Delete（诊断截图见 `Delete selected objects?`），x 仍 0.0 → partial；诊断确认在按键间/后截图与把 `render_stats` 移到变换之后时序列稳定。
- 尝试 6（最终）：品红块 area 8,888，点击中心 [865,585]（fg_ok=true）→ `G`、`X`、`5`、`Enter`（间隔 0.5/0.5/0.7s）→ Ctrl+S；headless Blender 读取 `ProbeCube.location.x` **0.0→5.0（Δ +5.0）**；sha `1cb0faf4107cbe0e`→`097d4ec0cdfe6f4c`；窗口渲染 mean 61.41 / std 22.03 / 1782 色；cleanup killed [33640] remaining=[]；QGIS 最小化/恢复 True，bridge canonical scale **318059.20** / canonical extent；无 Blender 残留；0 训练/0 采集。

## 2. 关键经验

- Blender 5.3 首次启动有 Quick Setup 启动页，需点击视口空白处关闭（Esc 无效）；窗口可能记忆到屏幕外，需要 `MoveWindow` 到屏内。
- 视口 X 轴线为红色，品红立方体 + 品红阈值检测（R≥120,B≥120,R−G≥50,B−G≥50）可稳定定位；立方体 size 2.0 时面积 ~8,888 px。
- 选中对象后 `G`→`X`→`5`→`Enter` 移动 +5 单位；Ctrl+S 保存 .blend；headless `blender -b file.blend --python-expr` 读取 `bpy.data.objects['ProbeCube'].location.x` 是可靠外部校验（探针图仅存 `blender_scratch/`，不入数据集）。

## 3. 边界

- 仅链路探针（blocking-instrument）；0 训练/0 采集；未建立 Blender 任务/数据/策略；不宣称跨应用/成本；不重训 Florence。

## 4. 下一步（`M410`：Blender 任务族标定——选中校验 + 剂量-响应 d∈{1,3,6,10}；0 训练/0 采集）

- 预注册草案：对每个 d∈{1,3,6,10}：headless Blender 生成全新 `m410_dose{d}.blend`（ProbeCube size 2.0 品红位于 (0,0,0)）；启动 Blender GUI，移动窗口到 [120,80,1800,1050]，置前，点击空白关闭启动页，等待品红块 area≥3,000，点击中心选中；按 `G`→`X`→`d`→`Enter` → Ctrl+S 等 1.5s；headless 读取 `ProbeCube.location.x` 计算 dx（期望 == d 精确 ≤0.01）；d=1 时做选中校验：先 +1 → 再 `G`→`X`→`-`→`1`→`Enter`（或 `-1`）→ 回 0；每 run 清理 pid+子进程；恢复 QGIS canonical；**calib-ok = 品红检测 + 四剂量 dx 精确 == d + 选中校验回 0 + 无残留 + QGIS canonical；partial = 选中通过但剂量偏差；fail = 打开/清理失败**；0 训练/0 采集；保存 `M410_RESULTS.md`+JSON。
- 若 calib-ok → M411 Blender 像素任务数据采集（30 tasks，392×248 观测 + 数值 target x，外部校验 .blend location.x）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M409：第三非地图类别候选 Blender 3D 链路探针 **probe-ok**（draw.io 未安装转 Blender 5.3；6 次尝试：屏幕外窗口→MoveWindow；启动页+红轴线→点空白关闭+品红立方体；面积阈值/按键时序→size2.0+稳定按键；最终品红 area 8,888、点击中心+G X 5 Enter+Ctrl+S → headless location.x 0→5.0、sha 变化、无残留、QGIS canonical；0 训练/0 采集）；下一步 M410 Blender 任务族标定 |
