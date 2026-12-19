# M331 预注册：trial 内受限控件池缓存（Button+CheckBox 捕获一次、6 步复用）于 checkable 三动作序列（3 trials=18 步）

> 日期：2026-12-19（今日训练预算 3.5/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 30s 计 0.5 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running）
> 背景：M327 受限观测（仅 Button+CheckBox）每步重新枚举，活跃步中位 85.89ms（obs 81.72 + score 4.42）= 29.78× vs screenshot-only；M329 证实剩余成本 enumeration-dominant（枚举 55.31ms 为主）。本步测试 **trial 内缓存**：baseline 后捕获一次受限池（cache_build_ms），6 步复用（每步 obs=0，只做 `M245.score_click_action` 打分与点击；checked 仍每步 bridge 轮询验证）。报告每步瞬时 active（score）与摊销 active（score + cache_build/6），检验能否在 18/18 步/restored 3/3 下达到 ≥100× 摊销阈值（≤25.575ms）。
> `moves:` M5 成本改进检验：trial 内缓存受限控件池，检验 checkable 三动作序列摊销活跃步能否达到 ≥100×（≤25.575ms）且正确性不降。
> `expected_delta:` 3 trials×6 步=18 步：缓存构建 ms、候选数、每步 score_ms、瞬时 active=score_ms、摊销 active=score+cache/6；18/18 步 checked 命中、restored 3/3、0 错误点击；**strong = 18/18 & restored 3/3 且摊销 active 中位 ≤25.575ms（≥100×）；partial = 18/18 & restored 3/3 且摊销 25.575–50ms；fail = 其他（含缺目标/错点/恢复失败）**；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/写文件；仅 whitelist Temporal/MapTips/Unplaced 正向序列；缓存于每 trial baseline 后构建一次；每步 100ms 轮询 checked cap2s；每 trial baseline 恢复，失败中止；记录实际结果不重复循环；不重训 Florence。

## 1. 协议（fresh QGIS pid 10408；3 trials 正向 `[T,T,M,M,U,U]`）
- 确定性 M220 ranker（~30s CPU 重训，计 0.5 训练分钟）；
- 每 trial：esc/focus → baseline checked → 受限捕获一次（Button+CheckBox，同 M327 过滤/dedupe）计时 **cache_build_ms** 并缓存 cands（记录 n_cands）→ 6 步：**obs_ms=0**，直接 `M245.score_click_action(model, mu, sd, idf, cached_cands, action)`（score_ms）→ 100ms 轮询 checked cap2s → 记录瞬时 active_ms=score_ms、摊销 active_ms=score_ms + cache_build_ms/6、wait_ms、checked 翻转/step_ok → 最终 baseline checked 恢复 + ping；
- 若缓存缺失目标/错误选择/点击失败 → step_ok=False 记录失败原因，不重建缓存（按预注册固定协议）；0 采集。

## 2. 判据（锁定）
- **strong**：3/3 restored 且 18/18 步成功，摊销 active 中位 **≤25.575ms**（≥100× vs screenshot-only 2,557.5ms）；
- **partial**：3/3 restored 且 18/18 步成功，摊销 active 中位 25.575–50ms；
- **fail**：<18/18 步成功 或 restored<3/3 或摊销中位 >50ms。

## 3. 边界
- 仅 3 checkable actions 正向序列 3 trials/18 步；缓存假设 trial 内控件矩形/文本稳定（除 checked 状态，靠 bridge 轮询）；不主张其他动作/动态布局/其他软件；摊销口径含 cache_build/6（不含 poll/点击/截图/settle）；0 采集；不重训 Florence；非端到端实时性主张。
