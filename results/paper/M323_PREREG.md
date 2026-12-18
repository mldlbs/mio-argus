# M323 预注册：QGIS checkable 三动作序列的**活跃步成本**测量（3 trials=18 步；对照 8B screenshot-only 2,557.5ms）

> 日期：2026-12-19（今日训练预算 2.5/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 30s 计 0.5 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：M5 成本 cell：M4 合成 Tk 1/112；真实 GUI M259–M268 菜单/关闭任务活跃步中位 25–28ms（90–101× vs 8B screenshot-only 2,557.5ms，1/100 未稳定复现）。checkable 状态控制序列（M303/M305/M307 等）只报了 step_wait 与 trial_seconds，**未单独测活跃步（UIA 观测 + 策略打分，不含等待/点击/settle）成本**。本步按同一活跃步口径测 Temporal 三动作事件轮询正向序列 `[T,T,M,M,U,U]` ×3 trials=18 步。
> `moves:` M5 成本/延迟可追溯性：在 checkable 状态控制序列上测活跃步成本（obs+score）并对照 8B screenshot-only 2,557.5ms，检验 ~90–101× 结论是否扩展到状态控制序列。
> `expected_delta:` 3 trials×6 步=18 步：每步记录 capture_uia ms（obs_ms）、score_ms、active_ms=obs_ms+score_ms、wait_ms（轮询，另计）、step_ok；每 trial restored；汇总 active_ms 中位/均值/min/max 与比值（2,557.5 / active_ms）；**strong = 3/3 restored & 18/18 步成功 且 active 中位 ≥100×（≤25.575ms）；partial = 18/18 且比值 80–100×（25.575–31.97ms）；fail = <18/18 或比值 <80×**；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 Temporal/MapTips/Unplaced 正向序列；每步 100ms 轮询 cap2s；每 trial baseline 恢复，失败中止；记录实际结果不重试循环；不重训 Florence；不重复中断/close-tab 路线。

## 1. 协议（fresh QGIS pid 10408；3 trials 正向序列）
- 确定性 M220 ranker（~30s CPU 重训，计 0.5 训练分钟）；
- 每 trial：esc/focus → baseline checked/截图 → 6 步 `[T,T,M,M,U,U]`：`M244.capture_uia` 计时 obs_ms → `M245.score_click_action` 计时 score_ms（点击 moveTo/click 在 score_ms 外）→ 100ms 轮询 checked cap2s 计时 wait_ms → 记录 checked 翻转/step_ok；→ 最终 baseline checked 恢复 + ping；
- 指标：active_ms = obs_ms + score_ms（不含点击/poll/settle/截图）；比值 = 2,557.5 / active_median；参考基线 8B screenshot-only 2,557.5ms 来自 M259–M268 同口径。

## 2. 判据（锁定）
- **strong**：3/3 restored 且 18/18 步成功，active 中位 ≥100×（≤25.58ms）；
- **partial**：3/3 restored 且 18/18 步成功，active 中位比值 80–100×（25.58–31.97ms）；
- **fail**：<18/18 或 restored<3/3 或比值 <80×。

## 3. 边界
- 仅活跃步口径（obs+score，不含 poll/点击/截图/UIA 动作等待）；单序列 3 trials 18 步；fresh QGIS pid 10408；仅 checkable 状态翻转/恢复；0 采集；不重训 Florence；不主张端到端实时性或像素严格恢复。
