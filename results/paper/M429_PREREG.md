# M429 预注册（KiCad 10 pcbnew 任务族标定：选择校验 + 像素移动剂量-响应 Δpx∈{20,40,80}；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**）；live ≤12 分钟
> 背景：M428 已确认第五非地图类别候选 KiCad 10 链路（probe-ok）：headless pcbnew Python 生成 `.kicad_pcb`（footprint `Probe:ProbeFP` + 20×10mm SMD pad @ (60,60)mm）；GUI 处理配置向导、红 pad 检测 area 2,941、点击 pad 弹出选择菜单选 footprint 行、`M` 移动 +80px 点击 + Ctrl+S → footprint `(at 60 60)`→`(at 81 60)`（Δ +21mm）。本步标定像素移动剂量-响应（Δpx∈{20,40,80} → footprint dx_mm 映射）与选择校验（+40px 后 −40px 回 60）。
> `moves:` M5-V 主场景多样性：标定第五非地图类别 KiCad 10 pcbnew 任务族（选择校验 + 像素移动剂量-响应，`.kicad_pcb` footprint `at` 外部校验）。
> `expected_delta:` 对每个 Δpx∈{20,40,80}：headless pcbnew Python 生成全新 `artifacts/computer_use/m5v/kicad_scratch/m429_dose{Δ}.kicad_pcb`（同 M428 footprint+pad @ (60,60)mm）；校验初始 `(at 60 60)`；最小化 QGIS；启动 pcbnew GUI（向导已配置）；等主窗（≥900×600）；MoveWindow [120,80,1800,1050]；`focus_fixed`；红 pad 检测 area≥1,500；点击 pad 中心 → 弹出菜单点击 footprint 行 (cx+100,cy+60) → 按 `M` → 鼠标移动 +Δpx → 点击放置 → Ctrl+S 等 1.5s → 清理本次 pid+子进程 → 解析 `.kicad_pcb` footprint `(at x y)` 计算 dx_mm（记录 px→mm 映射，期望 dx>0 且同 Δ 精确可复现）；**选择校验**：对 Δ=40 的 run，移动 +40px 后重新红 pad 检测/点击/popup 选 footprint/`M` 移动 −40px 点击 + Ctrl+S → footprint x 应回 60.0（±0.01mm）；每 run 记录 red/dialogs/focus/render/click/at/sha/cleanup；结束恢复 QGIS canonical（win maximize+set_extent+校验 extent）；**calib-ok = 红 pad 检测 + 三剂量 dx 全部 >0 且同 Δ 可复现（记录 px→mm 比例）+ 选择校验回 60 + 无残留 + QGIS canonical；partial = 选择校验通过但剂量不可复现/偏差；fail = 打开/清理失败**；0 训练/0 采集；保存 `M429_RESULTS.md`+JSON。
> `stop_rule:` 一次标定 ≤12 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/kicad_scratch/` 临时 `.kicad_pcb`/脚本/截图及本次启动 pcbnew pid；只操作本次启动窗口；不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical 并核验；失败记录 blocker；不重训 Florence。

## 1. 判定（锁定）
- **calib-ok**：红 pad 检测 + 三剂量 dx>0 可复现（px→mm 比例记录）+ 选择校验回 60 + 无残留 + QGIS canonical；
- **partial**：选择校验通过但剂量不可复现/偏差；
- **fail**：打开/清理失败。

## 2. 边界
- 仅标定（blocking-instrument）；0 训练/0 采集；不宣称 KiCad 策略/数据；不重训 Florence。
