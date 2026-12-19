# M331 结果：trial 内缓存受限池（Button+CheckBox 捕获一次、6 步复用）摊销 active 中位 **22.58ms = 113.26×** vs screenshot-only，18/18 步/restored 3/3 → 预注册 **strong**

> 日期：2026-12-19　预注册：`M331_PREREG.md`（3 trials×6=18 步；strong=18/18+restored 3/3 且摊销中位 ≤25.575ms；partial 25.575–50ms；fail 其他）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **42.0 秒**（计 0.5 训练分钟）；live 脚本约 1 分钟（trial 3.00–3.03s）；今日训练预算 **4.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408；每 trial baseline 后受限捕获一次→6 步复用；checked 每步 bridge 轮询）

| Trial | 缓存构建 ms / n_cands / 摊销 | 步/restored | score_ms（6 步） | 摊销 active_ms = score + cache/6 |
|---|---:|---|---:|---:|
| 1 | 102.66 / 91 / 17.11 | 6/6、True | 5.43 / 4.43 / 5.73 / 4.79 / 4.24 / 4.62 | 22.54 / 21.54 / 22.84 / 21.90 / 21.35 / 21.73 |
| 2 | 114.60 / 91 / 19.10 | 6/6、True | 4.66 / 4.27 / 5.23 / 4.58 / 5.88 / 5.63 | 23.76 / 23.37 / 24.33 / 23.68 / 24.98 / 24.73 |
| 3 | 104.74 / 91 / 17.46 | 6/6、True | 4.92 / 5.00 / 4.49 / 7.80 / 5.16 / 4.77 | 22.38 / 22.46 / 21.95 / 25.26 / 22.62 / 22.23 |

- **预注册判定 strong**：3/3 restored、18/18 步 checked 命中（Temporal True→False→True→False；MapTips True→False→True→False；Unplaced False→True→False）、0 错误点击、ping 3/3；**摊销 active 中位 22.58ms**（均值 22.98；min 21.35 / max 25.26）≤25.575ms；比值 2,557.5/22.58 = **113.26×** vs screenshot-only。
- 分项：缓存构建 102.66–114.60ms（91 候选，摊销 17.11–19.10ms/步）；每步瞬时 active = score 中位 **4.86ms**（4.24–7.80）；trial_seconds 3.00–3.03s。
- **与系列对比**：M323 全池 258.26ms（9.90×）→ M327 受限逐帧 85.89ms（29.78×）→ **M331 trial 内缓存摊销 22.58ms（113.26×，预注册 strong）**；即把受限池捕获一次后 6 步复用、checked 仍逐轮询验证，在 18/18 步正确恢复下达到 ≥100× 摊销阈值。
- 0 采集、未重训 Florence；无输入/保存/写文件；QGIS 状态恢复基线（checked 3/3）。

## 2. 边界

- 仅 3 checkable actions 正向序列 ×3 trials/18 步；缓存假设 trial 内控件矩形/文本稳定（checked 状态仍逐步 bridge 轮询）；摊销依赖 6 步/trial（cache_build/6），若单步或短任务摊销更高（缓存构建 ~105ms 一次性）；不含 poll/点击/截图/settle（trial_seconds 3.0s 含轮询）；不主张动态布局/其他动作/软件泛化；0 采集；不重训 Florence；非端到端实时性主张；M259–M268 与 M331 为不同配置，不混用。

## 3. 下一步（`M332`：更新 M5 报告 v1.39 纳入 M331 strong 与缓存边界）

- 将 M331（strong：18/18 步/restored 3/3；摊销 active 中位 22.58ms = score 4.86 + cache/6 ~17.7ms = 113.26×；缓存构建 102.66–114.60ms/91 候选；瞬时 score 4.86ms；边界：trial 内控件稳定假设/短任务摊销/不含 poll 等）更新进 `M5_REAL_GUI_REPORT.md`（v1.39）与 `READER_MAP.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M331：trial 内缓存受限池（Button+CheckBox）18/18 步、restored 3/3；摊销 active 中位 22.58ms（score 4.86 + cache/6≈17.7）= 113.26× vs screenshot-only → 预注册 strong（≤25.575ms）；缓存构建 102.66–114.60ms/91 候选；下一步 M332 更新 M5 报告 v1.39 |
