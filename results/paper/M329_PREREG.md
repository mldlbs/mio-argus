# M329 预注册（blocking-instrument 只读诊断）：受限 Button+CheckBox 控件池构成与各 UIA API 耗时拆分（定位 M327 剩余 ~82ms）

> 日期：2026-12-19（今日训练预算 3.5/600 分钟；采集 0/2；本步 **0 采集、0 训练**（无需 M220 重训））；live ≤10 分钟；fresh QGIS pid 10408 running
> 背景：`M327` 类型受限 UIA 观测（仅 Button+CheckBox）active 中位 85.89ms（obs 81.72 + score 4.42，29.78× vs screenshot-only，strong <100ms 但远未达 1/100）。本步只读拆分受限观测内部成本：`descendants("Button")`、`descendants("CheckBox")`、逐控件 `window_text()`、`rectangle()`、`is_enabled()` 和 `cb.dedupe`，并记录池构成（Button/CheckBox 数、enabled 数、空文本数、过滤后保留数）与跳过 `is_enabled` 的潜在节省。
> `moves:` M5 成本边界澄清：定位 M327 剩余 ~82ms 中枚举 vs 逐控件 API 读取 vs dedupe 的占比，判断是否存在不改模型的降本空间。
> `expected_delta:` 10 次重复×受限观测拆分：各 API 中位 ms、池构成（Button/CheckBox 数量、保留数、enabled 数）、整受限捕获中位与分项和；判定 dominant（enumeration-dominant ≥50% / per-control-api-dominant ≥50% / mixed）及跳过 is_enabled 理论节省 ms；0 训练/0 采集。
> `stop_rule:` 一次预注册只读诊断（≤10 分钟）；0 训练/0 采集；不点击/不输入/不保存/不写文件；仅对 QGIS pid 10408 主窗做 UIA 枚举与属性读取；失败一次记录停止；不重训 Florence；不重复中断/close-tab 路线。

## 1. 协议（fresh QGIS pid 10408；10 重复）
- 每重复：
  1. 计时 `qg.descendants(control_type="Button")` 与 `qg.descendants(control_type="CheckBox")`（分别记 ms/原始数）；
  2. 对两类型合并列表逐控件计时：`window_text()` 总和、`rectangle()` 总和、`is_enabled()` 总和（仅非空文本且宽高≥4 且未重复者调用 is_enabled，与 M327 一致）；记录空文本数、尺寸过滤数、重复数、保留数、enabled 数；
  3. 计时 `cb.dedupe(out, [2560,1440])`；
  4. 计时整受限捕获（M327 逻辑）作参照；
- 汇总各分项中位/均值/占比、池构成中位、跳过 is_enabled 潜在节省。

## 2. 判定（锁定）
- 枚举（两 descendants 之和）≥50% → `enumeration-dominant`；
- 逐控件属性（window_text+rectangle+is_enabled）之和 ≥50% → `per-control-api-dominant`；
- 否则 `mixed`；按实际数值记录，不夸大优化。

## 3. 边界
- 只读计时诊断，不改实现、不重测活跃步/端到端；单会话 QGIS pid 10408；0 训练/0 采集；不重训 Florence。
