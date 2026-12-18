# M327 预注册：类型受限 UIA 观测（仅 Button+CheckBox）于 checkable 三动作序列（3 trials=18 步；检验正确性与活跃步成本）

> 日期：2026-12-19（今日训练预算 3.0/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 30s 计 0.5 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running）
> 背景：M323 全 UIA 池活跃步中位 **258.26ms**（obs 249.52 + score 7.50，9.90× vs screenshot-only → fail）；M325 分类型诊断 spread（Button 44.77ms/28.29%、CheckBox 22.65ms/14.11%，合计 42.4%；TreeItem 19.4% 非动作控件）。本步测试把 `capture_uia` 限制为仅 `Button`+`CheckBox`（同过滤/dedupe）后，checkable 三动作序列是否仍 18/18 步成功、restored 3/3，并将活跃步中位降至 <100ms。
> `moves:` M5 成本改进检验：测试类型受限 UIA 观测（Button+CheckBox）在 checkable 状态序列上的正确性与活跃步降本（对照 M323 258.26ms）。
> `expected_delta:` 3 trials×6 步=18 步：受限观测 obs_ms + score_ms = active_ms；每步 checked 命中、最终 restored 3/3、0 错误点击；汇总 active_ms 中位/均值/min/max 与 M323 对比；**strong = 3/3 restored & 18/18 步成功 且 active 中位 <100ms；partial = 3/3 restored & 18/18 且 100–150ms；fail = <18/18 或 restored<3/3 或 ≥150ms**；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 Temporal/MapTips/Unplaced 正向序列；仅 Button+CheckBox 观测；每步 100ms 轮询 checked cap2s；每 trial baseline 恢复，失败中止；记录实际结果不重试循环；不重训 Florence。

## 1. 协议（fresh QGIS pid 10408；3 trials 正向序列 `[T,T,M,M,U,U]`）
- 确定性 M220 ranker（~30s CPU 重训，计 0.5 训练分钟）；
- 受限观测函数：对 `qg.descendants(control_type=ct)` 仅遍历 `ct ∈ {"Button","CheckBox"}`，取非空 `window_text`、宽高 ≥4 的控件，按 `(text, rect)` 去重（与 M244.capture_uia 相同过滤，dedupe 用 `candidate_bench.dedupe(out, [2560,1440])`）；计时 obs_ms；
- 每 trial：esc/focus → baseline checked → 6 步：受限 obs → `M245.score_click_action`（score_ms）→ 100ms 轮询 checked cap2s → 记录 active_ms=obs+score / wait_ms / top1 / checked 翻转 / step_ok → 最终 baseline checked 恢复 + ping；
- 记录受限观测候选数 n_cands；0 采集。

## 2. 判据（锁定）
- **strong**：3/3 restored 且 18/18 步成功，active 中位 **<100ms**；
- **partial**：3/3 restored 且 18/18 步成功，active 中位 100–150ms；
- **fail**：<18/18 步成功 或 restored<3/3 或 active 中位 ≥150ms。

## 3. 边界
- 仅 3 个 checkable actions 正向序列 3 trials/18 步；仅 Button+CheckBox 观测；不主张对其他动作/其他软件正确；不含 poll/点击/截图/settle；0 采集；不重训 Florence；非端到端实时性主张。
