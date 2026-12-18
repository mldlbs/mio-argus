# M327 结果：类型受限 UIA 观测（Button+CheckBox）active 中位 **85.89ms**（vs M323 258.26ms，约 −67%；29.8× vs screenshot-only）且 18/18 步/restored 3/3 → 预注册 **strong**（<100ms），但仍远未达 1/100

> 日期：2026-12-19　预注册：`M327_PREREG.md`（3 trials×6=18 步；strong=18/18+restored 3/3 且 active 中位 <100ms；partial 100–150ms；fail 其他）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **27.8 秒**（计 0.5 训练分钟）；live 脚本约 1 分钟（trial 3.28–3.35s）；今日训练预算 **3.5/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408；受限观测仅 Button+CheckBox；正向 `[T,T,M,M,U,U]` ×3 trials=18 步）

| Trial | 步/restored | active_ms（6 步） | obs_ms 中位 | score_ms 中位 | trial_seconds |
|---|---|---:|---:|---:|---:|
| 1 | 6/6、True | 78.63 / 83.06 / 84.45 / 99.36 / 106.78 / 86.01 | 80.0 | 4.3 | 3.35 |
| 2 | 6/6、True | 81.10 / 89.28 / 78.82 / 96.45 / 97.37 / 84.00 | 81.9 | 4.4 | 3.28 |
| 3 | 6/6、True | 79.75 / 85.76 / 101.22 / 99.58 / 83.94 / 91.14 | 82.4 | 4.5 | 3.28 |

- **预注册判定 strong**：3/3 restored、18/18 步成功（checked 全部命中预期、0 错误点击、ping 3/3）；active_ms 中位 **85.89ms**（均值 89.26，min 78.63，max 106.78）→ <100ms 阈值；obs_ms 中位 **81.72ms**（73.91–102.31）、score_ms 中位 **4.42ms**（3.73–5.30）；候选数 91–93。
- **与 M323 对比**：全 UIA 池 active 中位 258.26ms（obs 249.52）→ 受限观测 85.89ms（obs 81.72），约 **−67%**（3.0× 提速），正确性仍 18/18 步、restored 3/3；但比值 2557.5/85.89 = **29.78×** vs 8B screenshot-only，**仍未达 80–100× 或 1/100**（系瓶颈由 UIA 全池转为约 90 个 Button/CheckBox 控件的 UI Automation 枚举成本 ~82ms）。
- 0 采集、未重训 Florence；无输入/保存/写文件；QGIS 状态恢复基线（checked 3/3）。

## 2. 边界

- 仅 3 个 checkable actions 正向序列 ×3 trials/18 步；仅 Button+CheckBox 受限观测（对需要 MenuItem/TreeItem 等的任务不适用，未测）；active 口径不含 poll/点击/截图/settle；trial_seconds 3.28–3.35s 含轮询/esc/focus；0 采集；不重训 Florence；29.8× 仍远低于 1/100，不主张成本目标达成。

## 3. 下一步（`M328`：更新 M5 报告 v1.37 纳入 M327 类型受限观测 strong 结果）

- 将 M327（strong：18/18 步、restored 3/3；active 中位 85.89ms = obs 81.72 + score 4.42；vs M323 258.26ms 约 −67%；29.78× vs screenshot-only 仍未达 80–100×；候选 91–93）更新进 `M5_REAL_GUI_REPORT.md`（v1.37）与 `READER_MAP.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M327：类型受限 UIA 观测（Button+CheckBox）checkable 三动作序列 18/18 步、restored 3/3；active 中位 85.89ms（obs 81.72 + score 4.42）vs M323 258.26ms（−67%）→ 预注册 strong（<100ms），但 29.78× vs screenshot-only 仍未达 80–100×/1/100；下一步 M328 更新 M5 报告 |
