# M430 结果：M5-V 第五候选 KiCad 标定结论与边界收口 **consolidation-ok**

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M430_PREREG.md`（consolidation-ok = 报告 M5-17 行 + v1.79 + GOAL v1.51 + 状态 detail/attention 更新 + `check_status_numbers.py` 通过 + 0 训练/0 采集）
> 成本：**0 训练、0 采集**（仅文档/状态）；不启动 GUI/不联网。

---

## 1. 完成项

- `results/paper/M5_REAL_GUI_REPORT.md`（v1.79）：新增 **M5-17** 行——第五候选 KiCad 10 pcbnew 链路 **probe-ok（M428）+ 任务族标定 calib-ok（M429）**：headless pcbnew Python 生成 `.kicad_pcb`（footprint `Probe:ProbeFP` + 20×10mm SMD pad @ (60,60)mm）；GUI 处理配置向导、红 pad area 2,941、选择菜单选 footprint 行、`M` 像素移动 + Ctrl+S → footprint `(at x y)` 外部校验；Δpx 20/40/80 → dx **+5.0/+10.5/+21.0mm**（≈0.2625 mm/px）；选择校验回 60.0mm；**明确边界：连续像素移动非离散方向键、尚未建 KiCad 数据集/策略/live、不宣称第五类别 live**；变更记录追加 v1.79。
- `results/paper/GOAL_MILESTONES.md`：追加 **v1.51**。
- `results/paper/AUTONOMY_STATE.json`（v654）：`M5_V_main.detail`/`attention` 记录 M429 结论与边界；next_action 设为 M431（最终只读证据核验/摘要）。
- `experiments/paper/check_status_numbers.py`：**OK: 19 numbers and every cited file verified**（exit 0）。
- 0 训练 / 0 采集；不重训 Florence。

## 2. 边界

- 仅文档/状态收口；无新实验/数据；不重训 Florence。

## 3. 下一步（`M431`：M5-V 最终只读证据核验/摘要；blocking-instrument；0 训练/0 采集）

- 预注册草案：只读核验（0 训练/0 采集；不启动 GUI/不联网）：检查关键结果/JSON/脚本文件存在（M395–M430 results、M5_REAL_GUI_REPORT.md、GOAL_MILESTONES.md、AUTONOMY_STATE.json、四类别数据 manifest、检查点）；运行 `check_status_numbers.py`；输出紧凑摘要：四非地图类别 live 120/120（150 步、127,009 参数策略 + 外部校验）、M416 本地前向成本（GPU 0.39–0.49 ms / CPU 0.83–1.06 ms，仅模型前向、三类别测量）、M426 跨类别零样本专用性边界（within 0.0001/1.0 vs cross 1.6155/0.1458）、KiCad 第五候选 probe-ok/calib-ok 边界（未 live）；保存 `M431_RESULTS.md`。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M430：M5-V 第五候选 KiCad 结论/边界收口 **consolidation-ok**（报告 M5-17 行 + v1.79；GOAL v1.51；状态 detail/attention 更新；check_status_numbers OK；0 训练/0 采集）；下一步 M431 最终只读证据核验/摘要 |
