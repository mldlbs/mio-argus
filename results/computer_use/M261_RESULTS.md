# M261 结果：QGIS 3 步闭环 **无 bridge、仅 UIA MenuItem** 观测 **5/5 strong**；15 步活跃中位 **30.26 ms**（84.5× vs 8B screenshot-only，仍略低于 1/100 阈值）

> 日期：2026-12-17　预注册：`M261_PREREG.md`（5 tasks；5/5 + 活跃中位 ≤50ms = strong）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **33.3 秒**（计 0.6 训练分钟）；live 脚本 **1.58 分钟**；今日训练预算 **22.4/600 分钟**、采集 **1/2**。

---

## 1. 结果（同 M234/M242/M259 5 个安全任务；QGIS 3.44.15 pid 30708；step1/2 主观测 = 仅 UIA MenuItem，无 bridge structure；step3 对话框窗口作用域不变）

| 指标 | M261 | M259 对照 | M242 对照 |
|---|---:|---:|---:|
| 完整 3 步成功 | **5/5 = 100%（strong）** | 5/5 | 5/5 |
| Step1 菜单选择/打开 | 5/5 / 5/5 | 5/5 / 5/5 | 5/5 / 5/5 |
| Step2 菜单项选择/对话框打开 | 5/5 / 5/5 | 5/5 / 5/5 | 5/5 / 5/5 |
| Step3 `取消` 选择/关闭 | 5/5 / 5/5（0 fallback） | 5/5 / 5/5 | 5/5 / 5/5 |
| 恢复 | 5/5 | 5/5 | 5/5 |
| **15 步活跃中位（obs+score）** | **30.26 ms**（均值 41.14；p25–p75 25.45–48.80；min–max 19.68–97.32） | 90.99 ms | 245.25 ms |
| 观测中位 / 评分中位 | 29.13 ms / 1.45 ms | 88.19 / 2.05 ms | 244.20 / 1.68 ms |
| step1/2 UIA MenuItem 中位（bridge=0） | 25.52 ms | 27.00 ms（+bridge 62.91） | — |
| 按步骤中位：菜单打开 / 对话框打开 / 取消关闭 | 22.29 / 30.26 / 52.94 ms | 86.03 / 96.25 / 90.99 ms | 245.25 / 297.34 / 52.57 ms |
| 候选覆盖（参考 targeted+bridge，不计 active） | **10/10 top1 一致，10/10 目标在主池**（step1 14 vs ref 22；step2 20–33 vs ref 236–249） | 10/10，10/10 | — |

- 预注册判定 **strong**：5/5 完整成功 + 恢复 5/5 + 15 步活跃中位 30.26ms ≤50ms；0 错误点击、0 fallback；
- 成本比值：vs M223 8B screenshot-only 2,557.5ms = **84.52×**（**仍未达 1/100**，阈值 ≤25.575ms；当前差 4.68ms / 1.18×）；vs M226 8B+候选教师 83,953ms = **2,774.4×**（达 1/100）；较 M242 245.25ms 快 **8.11×**，较 M259 90.99ms 快 **3.01×**；
- 去 bridge 后 step1/2 主观测仅 14 个菜单栏 MenuItem 与 20–33 个打开菜单 MenuItem；目标/ top1 10/10 一致，安全闭环保持；剩余成本主要 step3 对话框 `取消` 观测中位 52.94ms（`M36.all_qgis_candidates` 窗口作用域），以及 step1/2 UIA MenuItem ~25.5ms。

## 2. 边界

- 同 5 个 QGIS 安全菜单→对话框→`取消` 任务；只移除 bridge structure 调用（无候选时该步失败），不改变策略/训练/live 标签；参考 targeted+bridge 观测仅覆盖校验、不计 active；单软件单机/明确可访问名；**1/100 vs screenshot-only 仍未达**（84.52×，差 1.18×）；不把 M4 Tk ~1/112 混用；0 采集、未重训 Florence。

## 3. 下一步（`M262`：更新 M5 报告加入 M261 成本结果）

- 将 M261（无 bridge UIA MenuItem-only 观测：5/5 strong、活跃中位 30.26ms=84.52× vs screenshot-only、2,774.4× vs candidate teacher、覆盖 10/10、剩余 step3 52.94ms）追加进 `M5_REAL_GUI_REPORT.md`（v1.5；更新 M5-11/成本行/复现脚本/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M261：无 bridge UIA MenuItem-only 观测 5/5 strong，15 步活跃中位 30.26ms（obs 29.13 + score 1.45；UIA 25.52；bridge 0；step1/2 14 / 20–33 候选；覆盖 10/10），84.52× vs 8B screenshot-only（未达 1/100）、2774.4× vs candidate teacher；下一步 M262 更新 M5 报告 |
