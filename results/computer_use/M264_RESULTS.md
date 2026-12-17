# M264 结果：修正关闭判据后 QGIS 3 步闭环 **5/5 strong**；15 步活跃中位 **25.25 ms** = **101.29× vs 8B screenshot-only（首次达到 1/100 阈值 ≤25.575ms）**

> 日期：2026-12-17　预注册：`M264_PREREG.md`（5 tasks；5/5 + 活跃中位 ≤25.575ms = strong；3,721× vs candidate teacher 等参照不变）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **33.2 秒**（计 0.6 训练分钟）；live 脚本 **1.61 分钟**；今日训练预算 **23.6/600 分钟**、采集 **1/2**。

---

## 1. 结果（同 M234/M261/M263 5 个安全任务；QGIS 3.44.15 pid 30708；step1/2 无 bridge UIA MenuItem-only；step3 dialog_h Button-only；关闭判据 = 真实 dialog_h 消失，helper 单列）

| 指标 | M264 | M263 对照 | M261 对照 |
|---|---:|---:|---:|
| 完整 3 步成功 | **5/5 = 100%（strong）** | 4/5 fail | 5/5 |
| Step1 菜单选择/打开 | 5/5 / 5/5 | 5/5 / 5/5 | 5/5 / 5/5 |
| Step2 菜单项选择/对话框打开 | 5/5 / 5/5 | 5/5 / 5/5 | 5/5 / 5/5 |
| Step3 `取消` 选择/点击/真实对话框关闭 | 5/5 / 5/5 / **5/5**（0 fallback） | 5/5 / 5/5 / 4/5（helper 误判） | 5/5 / 5/5 / 5/5 |
| 恢复 | **5/5** | 5/5 | 5/5 |
| **15 步活跃中位（obs+score）** | **25.25 ms**（均值 26.69；p25–p75 19.88–28.94；min–max 15.97–42.86） | 22.56 ms | 30.26 ms |
| 观测中位 / 评分中位 | 24.23 ms / 0.94 ms | 21.39 / 0.97 | 29.13 / 1.45 |
| step1/2 UIA MenuItem 中位 | 23.89 ms | 23.73 ms | 25.52 ms |
| 按步骤中位：菜单打开 / 对话框打开 / 取消关闭 | 19.43 / 25.67 / 30.32 ms | 20.85 / 28.49 / 20.44 ms | 22.29 / 30.26 / 52.94 ms |
| step3 Button-only 分解 | wrap 1.55–2.25ms；desc 17.01–40.49ms；候选 5–40 | 同 | — |
| 候选覆盖（参考观测不计 active） | **15/15 top1 一致，15/15 目标在主池** | 15/15，15/15 | 10/10，10/10 |

- **预注册判定 strong**：5/5 完整成功 + 恢复 5/5 + 15 步活跃中位 25.25ms ≤25.575ms；0 错误点击、0 fallback。
- 本轮 `helper_new_windows` 5/5 为空、`still_before_cleanup`/`still_after_cleanup` 5/5 为空；Raster 任务真实 `Raster Calculator` dialog_h 点击 `取消` 后 1.0s 内消失（closed=True），验证 M263 的空标题 `FlutterMultiWindow` 为瞬态 helper，不计入真实对话框关闭判据。
- 成本比值（活跃步口径）：vs M223 8B screenshot-only 2,557.5ms = **101.29×（达到 1/100 阈值 ≤25.575ms）**；vs M226 8B+候选教师 83,953ms = **3,324.9×**；较 M261 30.26ms 快 **1.20×**、较 M259 90.99ms 快 **3.60×**、较 M242 245.25ms 快 **9.71×**。
- 口径透明：活跃步 = obs+score（不含固定等待/点击/参考观测/清理）；task_seconds ~10.1s（包含 2.5s 对话框 settle、0.75/1.0s 等待、参考观测与恢复），**不是**端到端墙钟实时性主张。

## 2. 边界

- 同 5 个 QGIS 安全菜单→对话框→`取消` 任务/单软件单机/精确可访问名；活跃中位 25.25ms 仅比阈值低 0.325ms（1/100 阈值 25.575ms），n=5/task 各 5 次，小样本波动可能跨过阈值；**输入不对称 caveat 仍在**：环境反馈用 UIA MenuItem/Button 候选+几何，8B 是 screenshot-only 1536×864（M223 29.14%），成本比不等于能力超越主张；不把 M4 Tk ~1/112 混用；0 采集、未重训 Florence；不外推其他任务/软件；不宣称端到端 10s 任务达到 25ms。

## 3. 下一步（`M265`：更新 M5 报告 v1.6 收口 M263/M264 成本结果）

- 将 M263（step3 Button-only 4/5 fail、22.56ms 113.4×、task5 transient FlutterMultiWindow helper 误判）与 M264（修正判据 5/5 strong、25.25ms、101.29× vs screenshot-only 首次达 1/100、3324.9× vs teacher、覆盖 15/15、helper 本轮为空、闭合判据 dialog_h）追加进 `M5_REAL_GUI_REPORT.md`（v1.6；更新 M5-11/成本边界/口径/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；保持小样本/活跃步口径/输入不对称 caveat；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M264：修正 helper 关闭判据后 step3 Button-only 观测 5/5 strong；15 步活跃中位 25.25ms（obs 24.23 + score 0.94；UIA 23.89；按步骤 19.43/25.67/30.32；覆盖 15/15）；101.29× vs 8B screenshot-only（首次达 1/100 阈值）、3324.9× vs teacher；0 fallback、helper 5/5 空；下一步 M265 更新 M5 报告 |
