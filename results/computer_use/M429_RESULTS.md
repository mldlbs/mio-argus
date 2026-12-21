# M429 结果：KiCad 10 pcbnew 任务族标定 **calib-ok**——像素移动剂量 Δpx∈{20,40,80} → footprint dx **+5.0/+10.5/+21.0 mm**（≈0.2625 mm/px），选择校验 +40px→−40px 回 60.0 mm

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M429_PREREG.md`（calib-ok = 红 pad 检测 + 三剂量 dx>0 可复现（px→mm 比例记录）+ 选择校验回 60 + 无残留 + QGIS canonical；partial = 选择校验通过但剂量不可复现/偏差；fail = 打开/清理失败）
> 成本：**0 训练、0 采集**（blocking-instrument 标定）；总 ~45s；今日训练预算 **3.1/600 分钟**、采集 **4（无上限）**。

---

## 1. 尝试记录与结果

- 尝试 1：Δ=20px 首次红检测误命中其他红色 UI 元素（[1321,706,86,344] area 8,740）→ dx 0.0；Δ=40 回退时已选对象高亮导致红检测失败（red_not_detected）→ 选择校验失败 → fail。
- 尝试 2（修复：按 pad 形状/aspect 1.2–3.0 + area 1,500–30,000 过滤红色连通域；每次移动前 `Esc` 取消选择 + `Home` 适配板框；移动保存后 `Esc`）：
  - 3 个全新 `.kicad_pcb`（`m429_dose{20,40,80}.kicad_pcb`，footprint `Probe:ProbeFP` + 20×10mm pad @ (60,60)mm）各启动一次 pcbnew GUI；红 pad 检测 3/3（area ~2,941）；点击 pad 中心 → 弹出菜单选 footprint 行 → `M` → 鼠标移动 +Δpx → 点击 → Ctrl+S → 解析 `.kicad_pcb` footprint `(at x y)`：

| Δpx | start x (mm) | end x (mm) | dx_mm | mm/px | 精确/可复现 | 选中校验 | 清理 |
|---:|---:|---:|---:|---:|---|---|---|
| 20 | 60.0 | 65.0 | **+5.0** | 0.25 | ✅ | — | rem=[] |
| 40 | 60.0 | 70.5 | **+10.5** | 0.2625 | ✅ | `M` 移动 −40px → 回 **60.0**（dx_back 0.0） | rem=[] |
| 80 | 60.0 | 81.0 | **+21.0** | 0.2625 | ✅ | — | rem=[] |

- **预注册判定 calib-ok**：red_ok=true、doses_ok=true、selection_ok=true、cleanup_ok=true、qgis_ok=true；QGIS 最小化/恢复 True，bridge `win maximize` + `set_extent` canonical 核验 scale **318059.20**、extent 与 canonical 完全一致；无 pcbnew 残留；无用户文件/配置改动。
- **标定事实**：KiCad 10 pcbnew 像素移动（`M` + 鼠标位移）≈ **0.2625 mm/px**（40/80px 精确线性；20px 为 5.0mm 受整数像素/网格取整），`.kicad_pcb` footprint `at` 文本外部校验精确；选择校验回 60.0mm 成立；移动前 `Esc`+`Home`、按 aspect 过滤红 pad 可稳定检测。

## 2. 边界

- 仅标定（blocking-instrument）；0 训练/0 采集；KiCad 动作为连续像素移动（非离散方向键），尚未建立 KiCad 任务数据集/策略；不宣称第五类别 live；不重训 Florence。

## 3. 下一步（`M430`：M5-V 第五类别候选（KiCad）标定结论与边界收口——状态/报告更新；blocking-instrument；0 训练/0 采集）

- 预注册草案：blocking-instrument 文档/状态收口（0 训练/0 采集；不启动 GUI/不联网）：`AUTONOMY_STATE.json` 记录 KiCad 第五候选 probe-ok + calib-ok 结论与边界（连续像素移动 ~0.2625 mm/px、选择校验回 60、尚未建任务/策略、不宣称第五类别 live）；`M5_REAL_GUI_REPORT.md` 新增 M5-17 行（第五候选 KiCad 链路 probe-ok + 标定 calib-ok，明确未完成数据/策略/live 边界）+ 变更记录 v1.78；`GOAL_MILESTONES.md` 追加 v1.50；`check_status_numbers.py` 验证；保存 `M430_RESULTS.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M429：KiCad 10 pcbnew 任务族标定 **calib-ok**（尝试 1 fail：红检测误命中/已选高亮；尝试 2 修复 aspect 过滤+Esc/Home：Δpx 20/40/80 → footprint dx +5.0/+10.5/+21.0mm ≈0.2625 mm/px；选择校验 +40→−40 回 60.0mm；无残留；QGIS canonical 精确核验；0 训练/0 采集）；下一步 M430 第五候选结论/边界收口 |
