# M325 结果（blocking-instrument 只读诊断）：`capture_uia` 按类型耗时 **spread**（Button 28.3% / TreeItem 19.4% / CheckBox 14.1%；无单一类型 ≥50%）

> 日期：2026-12-19　预注册：`M325_PREREG.md`（QGIS pid 10408；10 重复×10 control_type；无点击/输入；判定 single-type-dominant（≥50%）/ two-type-dominant / spread）
> 成本：**0 采集、0 训练**（无需 M220 重训）；live 约 10 秒；今日训练预算 **3.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408；只读；10 重复）

| control_type | median ms | share（分项中位和） | n_kept（末次/中位） | n_raw（末次） |
|---|---:|---:|---:|---:|
| **Button** | **44.77** | **28.29%** | 64 | 71 |
| **TreeItem** | **30.66** | **19.38%** | 49 | 49 |
| **CheckBox** | **22.65** | **14.11%** | 27 | 30 |
| MenuItem | 14.36 | 9.08% | 14 | 14 |
| ListItem | 12.38 | 7.82% | 11 | 11 |
| Edit | 10.96 | 6.93% | 4 | 7 |
| TabItem | 7.65 | 4.83% | 2 | 2 |
| RadioButton | 7.43 | 4.70% | 0 | 0 |
| ComboBox | 7.36 | 4.65% | 0 | 1 |
| ToolButton | 0.01 | 0.01% | 0 | 0 |

- **判定 spread**：Button 单项 28.29%（<50%）；Top2 Button+TreeItem = 47.67%（<50%）；Top3（Button+TreeItem+CheckBox）= 61.78%。分项中位和 **159.06ms**，整 `M244.capture_uia` 中位 **172.44ms**（差约 13.4ms 为 dedupe/封装开销）；保留约 171 控件。各类型耗时与控件数大致成比例（~0.6–0.9ms/控件）。
- **与 M323 对比**：M323 序列内 `capture_uia` 中位 249.52ms，本次独立 10 重复为 172.44ms（低约 77ms；可能为当时会话负载/随时序波动，记录观测差异、不主张已优化）；即使 172ms 仍远高于 25.575ms 1/100 阈值。
- **含义**：~250ms（或 172ms）全池 UIA 观测成本分散在 Button/TreeItem/CheckBox/MenuItem 等多个类型（含约 171 个控件），**无单一类型主导**，简单过滤单一类型无法把成本降一个量级；未测任何优化实现、0 训练/0 采集、无输入/保存/写文件；QGIS 状态未变。

## 2. 边界

- 只读计时诊断（QGIS pid 10408 主窗，10 reps）；不改实现、不重测活跃步/比值；本次 172.44ms 与 M323 249.52ms 差异原因未定位（负载/缓存/时序）；0 训练/0 采集；不重训 Florence；不主张成本已改善。

## 3. 下一步（`M326`：更新 M5 报告 v1.36 纳入 M325 类型分布与差异说明）

- 将 M325（spread；Button 44.77ms/28.29%、TreeItem 30.66ms/19.38%、CheckBox 22.65ms/14.11%、Top3 61.78%；分项和 159.06ms、整池 172.44ms vs M323 会话 249.52ms）更新进 `M5_REAL_GUI_REPORT.md`（v1.36）与 `READER_MAP.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M325：capture_uia 按类型耗时 spread（Button 28.29% / TreeItem 19.38% / CheckBox 14.11%，Top2 47.67%；分项和 159.06ms、整池 172.44ms；无单一类型主导）；0 训练/0 采集；下一步 M326 更新 M5 报告 |
