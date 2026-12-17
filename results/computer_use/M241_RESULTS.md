# M241 结果：优化观测 **262.7 ms（strong）**，活跃单步 **263.6 ms**（较 M240 2,021.9ms 提速 **7.4×**）；候选集合完全一致；成本比：vs 8B screenshot **9.70×**、vs 8B+candidate teacher **318×**

> 日期：2026-12-17　预注册：`M241_PREREG.md`（blocking-instrument；优化观测中位 ≤500ms strong、0.5–1s partial、>1s 或 top1 不一致 fail；0 采集/0 点击；≤10 分钟）
> 成本：**0 采集 / 0 点击**；确定性 M220 配方 CPU 重训 **35.6 秒**（计 0.6 训练分钟）；脚本总 **1.34 分钟**；今日训练预算 **12.6/600 分钟**、采集 **1/2**。

---

## 1. 结果（同 live QGIS main state，235 候选；缓存 `qg` wrapper + 定向六类 UIA + bridge structure）

| 观测实现 | 中位 (ms) | 均值 | p25–p75 | 候选 keys vs 当前 | Project top1 |
|---|---:|---:|---:|---:|---|
| 当前 `qgis_observation`（10 iters） | 1,950.9 | — | — | 基线（235 项） | Project |
| **优化 A `cached_all`**（缓存 wrapper + `descendants()` 过滤六类） | **314.18** | 318.05 | 308.98–321.76 | **keys_equal=True, Jaccard 1.0** | Project |
| **优化 B `targeted`**（按六类 `descendants(control_type=ct)`） | **262.73** | 266.93 | 256.20–276.87 | **keys_equal=True, Jaccard 1.0** | Project |

- 最佳优化 `targeted`：观测中位 **262.73 ms**（p25 256.2 / p75 276.87 / min 246.92 / max 300.95），相对 M240 2,020.6ms 约 **7.7× 加速**；候选 235 项与当前实现**集合完全相等（Jaccard 1.0）**，menubar 22 项，`Project` top1 一致；
- 优化后 menubar 评分中位 **0.90 ms**（10 次，min 0.61 / max 1.22）；**活跃单步** = 262.73 + 0.90 = **263.63 ms**（同会话当前基线 active 1,951.79 ms）；
- 成本比值（如实）：
  - vs M223 8B screenshot-only 2,557.5ms → **9.70×**（比 M240 1.265× 大幅改善，但仍 **未达 1/100**；`meets_1_over_100_vs_8b_screenshot=false`）；
  - vs M226 8B+191候选列表教师 83,953ms → **318.45×**（**达到 1/100**；`meets_1_over_100_vs_candidate_teacher=true`）；
- 预注册判定：优化观测中位 ≤500ms 且候选/top1 一致 ⇒ **strong**（`verdict_best_obs=strong`）；0 点击/0 采集，QGIS 状态不变。

## 2. 判定与边界

- **已验证**：瓶颈归因（Desktop UIA 窗口扫描/全 descendants）确认；缓存主窗 wrapper + 定向六类型 UIA + bridge structure 把观测 2.02s→0.263s（7.7×），候选集合完全一致（235/235，Jaccard 1.0）且 `Project` top1 一致；
- **成本边界仍部分存在**：对 screenshot-only 8B 仅快 9.7×（未达 1/100；UIA 观测 ~263ms 仍占绝对主导，策略评分 0.9ms）；对 8B+candidate-list 教师快 318×（达到 1/100）。不能宣称整体达到 1/100 cost vs 纯 8B；不得混用 M4 Tk ~1/112；
- 单 QGIS main state/235 候选/20 次 optimized、10 次 baseline；观测 263ms 为同机负载；0 采集/0 点击、未重训 Florence。

## 3. 下一步（`M242`）

- **优化观测接入真实闭环并测每步活跃延迟**：把 M241 的缓存 `qg` + 定向 UIA 观测用于 live 3 步任务（同 M234 的 5 个安全对话框任务：Project→Properties…、Settings→Custom Projections…、Settings→Interface Customization…、Settings→Options…、Raster→Raster Calculator…，step3 仍用对话框窗口作用域 + `取消`），逐步骤计时观测/评分，验证：
  - 完整 3 步成功 ≥4/5 = strong（应保持 M234 5/5）；
  - 每步活跃延迟中位（obs+score）≤500ms（预期 ~100–300ms；报告实际）且对比旧脚本 active；
  - 0 采集、live ≤30 分钟、确定性 M220 重训 ~0.6 分钟；恢复必须 100%；若失败/回归记 blocker；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M241：优化观测 targeted 262.73ms strong（cached_all 314.18ms；keys_equal=True Jaccard 1.0，top1 Project 一致）；活跃单步 263.63ms（vs M240 2021.9ms，7.4× 加速）；成本比 9.70× vs 8B screenshot（未达 1/100）、318× vs 8B+candidate 教师（达 1/100）；下一步 M242 优化观测接入 live 3 步闭环并逐步骤测延迟 |
