# M325 预注册（blocking-instrument 只读诊断）：`capture_uia` 按控件类型的耗时分布（定位 M323 全 UIA 池 ~250ms 瓶颈）

> 日期：2026-12-19（今日训练预算 3.0/600 分钟；采集 0/2；本步 **0 采集、0 训练**（无需 M220 重训））；live ≤10 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0
> 背景：`M323` 一般 checkable 三动作序列活跃步中位 258.26ms（9.90× vs screenshot-only），其中 `capture_uia` 中位 **249.52ms**（96.6%）为瓶颈；`M244.capture_uia` 遍历 10 个 UIA control_type（Button/CheckBox/ToolButton/MenuItem/TabItem/Edit/ListItem/TreeItem/RadioButton/ComboBox）做 `descendants(control_type=...)`、过滤非空文本/尺寸并 dedupe。本步只读测量每类型耗时与有效项数，定位瓶颈类型。
> `moves:` M5 成本边界澄清：按 UIA control_type 分解 `capture_uia` ~250ms 瓶颈，判断是否单一类型主导（决定是否存在不改策略的打字/过滤优化空间）。
> `expected_delta:` 10 次重复 × 10 control_type：每类型 median ms / 有效控件数、总耗时中位、占比重（≥50% 主导类型）、warmup 记录；参考 M244 整函数耗时；判定 dominant type 与是否单一类型主导；0 采集。
> `stop_rule:` 一次预注册只读诊断（≤10 分钟）；0 训练/0 采集；不点击/不输入/不保存/不写文件；仅对 QGIS pid 10408 主窗做 UIA descendants 枚举；bridge/UI 失败一次记录停止；不重训 Florence；不重复中断/close-tab 路线。

## 1. 协议（fresh QGIS pid 10408；10 重复 × 10 UIA 类型）
- 定位 QGIS 主窗（`M20.find_qgis_window`）并聚焦；不做任何点击/输入；
- 每重复：对 `M244.TYPES` 每个 control_type 计时 `qg.descendants(control_type=ct)` + 复用 `capture_uia` 同样的过滤（非空 window_text、r.width/height≥4、去重），记录 n_raw、n_kept、ms；再计时一次整 `M244.capture_uia(qg)` 作为整池参照；各类型按固定顺序但每重复后记录值（报告 median，含首轮 warmup 标记但主统计用全部 10 次）。
- 汇总：每类型 median/p90 ms、总数、占总和比例；整池 total 中位 vs 分项和；dominant type = 最大占比类型。

## 2. 判定（锁定）
- 报告 dominant type 与占比；若单一类型占分项和 ≥50% → `single-type-dominant`；若 2 类型合计 ≥50% 且单项 <50% → `two-type-dominant`；否则 `spread`；按实际记录不夸大优化结论。

## 3. 边界
- 只读计时诊断，不改实现、不重测活跃步/成本比值（那只在后续 prereg 新实验中做）；QGIS pid 10408、单次会话；0 训练/0 采集；不重训 Florence。
