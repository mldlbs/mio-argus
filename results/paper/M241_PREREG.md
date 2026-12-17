# M241 预注册（blocking-instrument）：优化 live QGIS 观测延迟（缓存主窗 wrapper + 定向 UIA），复测活跃单步/成本

> 日期：2026-12-17（今日训练预算 12.0/600 分钟；采集 1/2；本步 **0 采集 / 0 点击**；确定性 M220 配方 CPU 重训约 0.6 训练分钟；≤10 分钟）
> 背景：`M240` 实测 live 活跃单步中位 **2,021.9 ms**，其中 `qgis_observation`（Desktop UIA 窗口扫描 + 全控件枚举）占 **2,020.6 ms（99.9%）**，策略评分仅 1.04–8.44 ms；成本比 vs 8B screenshot-only 1.265×、vs 8B+candidate 教师 41.5×，**未达 1/100**。本步优化环境反馈观测：缓存一次 QGIS 主窗 `qg` UIA wrapper，跳过每次 Desktop 可见窗口扫描和 bridge `truth`，并比较（a）缓存 wrapper 的全量 `descendants()` 过滤六类控件、（b）按控件类型 `descendants(control_type=...)` 定向查询；保留 bridge `structure` 的 actions/widgets；验证候选/`Project` top1 一致后重算活跃单步与成本比。
> `moves:` M5 真实 GUI 成本：M240 证明观测是 99.9% 瓶颈；优化环境反馈收集延迟是逼近 1/100 成本目标的直接工程路径。
> `expected_delta:` 最佳优化观测中位 **≤500 ms = strong**（活跃单步 ≤0.55s；vs 8B screenshot-only ≥4×、vs 8B+candidate 教师 ≥150×）；0.5–1.0 s = partial；>1.0s 或 Project top1 不一致 = fail/blocker；同时报告当前 vs 优化观测中位/分位、候选集合一致性、候选数、active step 与两种 8B 成本比。
> `stop_rule:` 一次预注册测量（≤10 分钟）；0 采集/0 点击；确定性 M220 重训 ≤1 训练分钟；固定协议/目标，不调参/不挑子集；若优化观测 >1s 或 top1 不一致记 blocker；不重训 Florence。

## 1. 测量协议（锁定）

- 先重训 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，seed20261216；CPU ~34-45s；计训练预算）；
- 预取一次 `qg = M20.find_qgis_window()` wrapper（后续复用，不重复找窗）；
- **当前基线**：10 次 `RC.qgis_observation()` + `cb.dedupe(...,[2560,1440])`，计时中位/分位，作为同会话参照（M240 30 次中位 2020.59ms）；
- **优化 A（cached_all）**：跳过 Desktop 可见窗扫描与 `truth`；只做 bridge `structure` 构建 actions/widgets 候选（逻辑同 record_chain）+ 复用缓存 `qg.descendants()` 过滤六类控件 `("MenuItem","TreeItem","Button","TabItem","Edit","ListItem")`（去重、enabled/rect 规则同 record_chain qgis_observation），最后 dedupe；20 次计时；
- **优化 B（targeted）**：同样 bridge `structure`，但 UIA 改为对六类控件分别调用 `qg.descendants(control_type=ct)` 收集（避免枚举全部 descendants）；20 次计时；
- 取中位更优者为 best optimized；在同一 QGIS main state 与当前基线最后一次快照对比：候选集合 `(text, rect)` 一致性/交集/数量；用模型对过滤后 menubar 候选评 `Click the 'Project' menuitem`，验证 top1 仍为 `Project`；再测 10 次优化后 menubar 评分中位；
- **活跃单步** = best optimized obs median + menubar scoring median；对照 M223 8B screenshot-only 2557.5ms、M226 8B+candidate 教师 83953ms 计算比值；0 点击/0 采集，QGIS 状态不变。

## 2. 判据（锁定）

| 最佳优化观测中位 | 判定 |
|---|---|
| **≤500 ms** | strong（活跃单步 ≤0.55s；成本比显著改善） |
| 0.5–1.0 s | partial |
| >1.0 s 或 Project top1 不一致/关键候选缺失 | fail / blocker |

- 候选集合一致性如实报告（集合相等或交集/召回）；只报告真实实测，不把观测耗时与评分耗时混口径；0 采集、未重训 Florence；不外推其他应用。

## 3. 边界

- 只测观测+评分活跃时间，不含固定等待/点击；单 QGIS main state（约 235 候选）；20 次样本；同机当前负载；
- 优化仅改变观测实现（缓存 wrapper/定向 UIA/跳过无关 Desktop 扫描/truth），不改变候选逻辑目标或模型；0 采集/0 点击；未重训 Florence。
