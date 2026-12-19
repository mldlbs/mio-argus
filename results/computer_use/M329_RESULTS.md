# M329 结果（blocking-instrument 只读诊断）：受限池 API 耗时 **enumeration-dominant**（枚举 55.31ms / 55.7%、window_text 26.03、rectangle 10.34、is_enabled 7.58、dedupe 0.10；池 Button 71 + CheckBox 30 → 保留 91）

> 日期：2026-12-19　预注册：`M329_PREREG.md`（QGIS pid 10408；10 重复；判定 enumeration-dominant ≥50% / per-control-api-dominant ≥50% / mixed）
> 成本：**0 采集、0 训练**（无需 M220 重训）；live 约 5 秒；今日训练预算 **3.5/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408；只读；10 重复）

| 分项 | 中位 ms | 占比（分项和） |
|---|---:|---:|
| **descendants(Button+CheckBox) 枚举** | **55.31** | **55.67%** |
| 逐控件 `window_text()` | 26.03 | 26.19% |
| 逐控件 `rectangle()` | 10.34 | 10.41% |
| 逐控件 `is_enabled()` | 7.58 | 7.63% |
| `cb.dedupe` | 0.10 | 0.10% |
| 分项和 | 99.36 | 100% |
| 整受限捕获参照（同 M327 逻辑，含二次枚举） | **108.81** | — |

- **池构成（每重复一致）**：Button 71、CheckBox 30 → 空文本过滤 10 → 保留 **91**，dedupe 后 91，enabled 71，small=0，dup=0。
- **判定 enumeration-dominant**：枚举占 55.67% ≥50%；逐控件 API（wt+rect+en）合计 44.33%；dedupe ~0.1%。跳过 `is_enabled()` 理论仅节省 ~7.58ms（~7.6%）；即使全省略逐控件属性读取，剩余枚举仍约 55.3ms（>25.575ms 1/100 阈值约 2 倍）。
- 参照整受限捕获中位 **108.81ms**（高于 M327 active 中 obs 81.72ms；本次为诊断脚本含重复枚举/诊断开销，且时序有波动，不替换 M327 的 obs/active 数字，仅作分项归因）。
- 0 训练/0 采集；无点击/输入/保存/写文件；QGIS 状态未变。

## 2. 边界

- 只读计时诊断，不改实现、不重测活跃步；单次会话 QGIS pid 10408；10 重复；参照 108.81ms 与 M327 obs 81.72ms 的差异未定位（诊断脚本额外枚举/波动）；0 训练/0 采集；不重训 Florence；不主张成本改善。

## 3. 下一步（`M330`：更新 M5 报告 v1.38 纳入 M329 分项归因）

- 将 M329（enumeration-dominant：枚举 55.31ms/55.67%、window_text 26.03、rectangle 10.34、is_enabled 7.58、dedupe 0.10；池 71 Button + 30 CheckBox → 91 保留、71 enabled；跳过 is_enabled 省 ~7.6%；参照整捕获 108.81ms vs M327 obs 81.72ms）更新进 `M5_REAL_GUI_REPORT.md`（v1.38）与 `READER_MAP.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M329：受限 Button+CheckBox 池 API 拆分 enumeration-dominant（枚举 55.31ms/55.67%、window_text 26.03、rectangle 10.34、is_enabled 7.58、dedupe 0.10；池 71+30→91、enabled 71；跳过 is_enabled 仅省 ~7.6%）；0 训练/0 采集；下一步 M330 更新 M5 报告 |
