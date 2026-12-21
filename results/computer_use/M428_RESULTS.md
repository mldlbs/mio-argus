# M428 结果：第五非地图类别候选 KiCad 10 pcbnew EDA 链路探针 **probe-ok**——headless pcbnew Python 生成 `.kicad_pcb`（footprint `Probe:ProbeFP` + 20×10mm SMD pad @ (60,60)mm），GUI 像素检测红 pad area 2,941、点击弹出选择菜单选 footprint、`M` 移动 +80px 点击 + Ctrl+S → 解析 footprint `(at 60 60)`→`(at 81 60)`（Δ +21mm）

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M428_PREREG.md`（probe-ok = GUI 渲染 + pad 像素可检测 + 移动后 `.kicad_pcb` footprint `(at x y)` x 增加 >0 + 无残留 + QGIS canonical；partial = 打开/渲染但 pad 检测或移动/外部校验未成立；fail = 无法打开/清理失败；实测 pad 面积 2,941 < 5,000 阈值，调整为 ≥1,500 并记录）
> 成本：**0 训练、0 采集**（blocking-instrument 探针）；最终尝试 ~20s；今日训练预算 **3.1/600 分钟**、采集 **4（无上限）**。

---

## 1. 候选与尝试记录

- 候选：KiCad 10.0（`%LOCALAPPDATA%\Programs\KiCad\10.0\bin\pcbnew.exe` + `python.exe`）；headless pcbnew Python 可创建并保存最小 `.kicad_pcb`（footprint `Probe:ProbeFP` + SMD RECT pad 20×10 mm @ (60,60) mm；文本 `(footprint "Probe:ProbeFP" ... (at 60 60))`）。
- 尝试 1：等待主窗超时（`no_main_window`）——pcbnew 首次启动先弹 `KiCad 配置` 小向导（696×462，#32770，按钮 `下一步(N) >`/`完成(F)`/`取消(C)`），主窗尚未创建 → fail。
- 尝试 2：处理 `KiCad 配置` 向导（UIA 点击 下一步→Enter→下一步→完成(F)），主窗 `m428_probe — PCB 编辑器` 出现（MoveWindow [120,80,1800,1050]，render std 110.4/1708 色），但红 pad 检测 null（阈值 area≥5,000 过高，实际红 pad area 2,941）→ partial。
- 尝试 3：阈值降至 ≥1,500，红 pad 检测 [561,358,79,41] area 2,941；点击中心 + `M` + 移动 +60px 点击 + Ctrl+S → footprint 仍 (60,60)、sha 未变 → partial；诊断截图显示点击 pad 弹出选择菜单（`1 F.Cu 上的焊盘` / `2 封装 <无位号>`），后续点击被菜单消费。
- 尝试 4–5：改为方向键 Right×5：诊断截图显示方向键只移动十字光标（底栏 X 60→62.5mm），不移动已选对象（popup 选 footprint 后左侧显示“选择了 2 个对象”，位置仍 60,60）→ partial。
- 尝试 6（最终）：点击 pad 中心 → 弹出菜单点击 footprint 行（cx+100, cy+60）→ 按 `M` → 鼠标移动 +80px → 点击放置 → Ctrl+S：`.kicad_pcb` footprint `(at 60 60)`→**`(at 81 60)`（Δ x +21.0 mm）**；sha `19d31314cef3139c`→`b55cd0e000c520a9`；render std 110.42/1708 色；cleanup killed [3716] remaining=[]；QGIS 最小化/恢复 True，bridge `win maximize`+`set_extent` canonical 核验 scale **318059.20** 且 extent 与 canonical 完全一致；无 pcbnew 残留；0 训练/0 采集。

## 2. 关键经验

- KiCad 10 首次启动有 `KiCad 配置` 向导（UIA 按钮 下一步/完成）；需在等待主窗前处理。
- pcbnew 点击 pad 会弹出 pad/footprint 选择菜单，需点击 footprint 行选中；选中后 `M` 进入移动模式，鼠标移动+点击放置；Ctrl+S 保存 `.kicad_pcb` 文本；外部校验直接正则解析 footprint `(at x y)`（mm）。
- 方向键在 pcbnew 移动十字光标而非选中对象；默认网格 0.5mm（底栏显示）；pad 在 fit 缩放下红色连通域 area ~2,941（20×10mm）。

## 3. 边界

- 仅链路探针（blocking-instrument）；0 训练/0 采集；未建立 KiCad 任务/数据/策略；+80px 鼠标移动得 +21.0mm（需标定 px→mm 映射）；不宣称跨应用/成本；不重训 Florence。

## 4. 下一步（`M429`：KiCad 任务族标定——选择校验 + 像素移动剂量-响应；0 训练/0 采集）

- 预注册草案：对每个 Δpx∈{20,40,80}（或 mm 目标）headless pcbnew Python 生成全新 `kicad_scratch/m429_dose{Δ}.kicad_pcb`（同 M428 footprint/pad @ (60,60)mm）；启动 pcbnew GUI（首次向导已配置），MoveWindow [120,80,1800,1050]，focus，红 pad 检测 area≥1,500；点击 pad 中心 → 弹出菜单点击 footprint 行 → 按 `M` → 鼠标移动 +Δpx → 点击放置 → Ctrl+S → 清理 pid+子进程 → 解析 footprint `(at x y)` 计算 dx_mm（记录 px→mm 映射，期望 dx>0 且同 Δ 精确可复现 ≤0.01mm）；**选择校验**：从 (60,60) 移动 +40px 后，再选择并 `M` 移动 −40px 回起点（期望 x 回 60±0.01）；每 run 清理；恢复 QGIS canonical 精确核验；**calib-ok = 红 pad 检测 + 剂量 dx 可复现且 >0（记录 px→mm 比例）+ 选择校验回 60 + 无残留 + QGIS canonical；partial = 选择通过但剂量不可复现/偏差；fail = 打开/清理失败**；0 训练/0 采集；保存 `M429_RESULTS.md`+JSON。
- 若 calib-ok → 可用像素移动任务族（目标 mm 坐标）建 KiCad v1 数据/策略；若映射非线性或不可靠则记录 blocker 并评估是否转 FreeCAD/结束扩展。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M428：第五非地图类别候选 KiCad 10 pcbnew 链路探针 **probe-ok**（6 次尝试：配置向导→主窗；pad 红阈值 2941→1500；pad/footprint 选择菜单→点 footprint 行；方向键只移光标；最终 `M`+鼠标 +80px 点击+Ctrl+S → footprint `(at 60 60)`→`(at 81 60)` Δ+21mm、sha 变化、无残留、QGIS canonical 精确核验；0 训练/0 采集）；下一步 M429 KiCad 任务族标定（px→mm 剂量-响应 + 选择校验） |
