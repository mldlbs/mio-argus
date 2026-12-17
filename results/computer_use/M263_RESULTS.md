# M263 结果：QGIS step3 **对话框 Button-only 观测** 活跃中位 **22.56 ms（113.4× vs 8B screenshot-only）**，但按预注册 **4/5 fail**（Raster 任务 transient helper 窗口导致 closed 判据误判）

> 日期：2026-12-17　预注册：`M263_PREREG.md`（5 tasks；5/5 + 活跃中位 ≤25.575ms = strong；<5/5 = fail）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **35.2 秒**（计 0.6 训练分钟）；live 脚本 **1.63 分钟**；今日训练预算 **23.0/600 分钟**、采集 **1/2**。

---

## 1. 结果（同 M234/M261 5 个安全任务；QGIS 3.44.15 pid 30708；step1/2 无 bridge UIA MenuItem-only；step3 改为 dialog_h Button-only）

| 指标 | M263 | M261 对照 |
|---|---:|---:|
| 完整 3 步成功 | **4/5 = 80%（按预注册 fail）** | 5/5 strong |
| Step1 菜单选择/打开 | 5/5 / 5/5 | 5/5 / 5/5 |
| Step2 菜单项选择/对话框打开 | 5/5 / 5/5 | 5/5 / 5/5 |
| Step3 `取消` 选择/点击 | 5/5 / 5/5 | 5/5 / 5/5 |
| Step3 对话框判关闭（按预注册 all new_wins 判据） | **4/5**（Raster False，fallback 后恢复） | 5/5 |
| 恢复 | 5/5 | 5/5 |
| **15 步活跃中位（obs+score）** | **22.56 ms**（均值 26.57；p25–p75 20.24–28.98；min–max 16.84–46.05） | 30.26 ms |
| 观测中位 / 评分中位 | 21.39 ms / 0.97 ms | 29.13 / 1.45 ms |
| step1/2 UIA MenuItem 中位 | 23.73 ms | 25.52 ms |
| 按步骤中位：菜单打开 / 对话框打开 / 取消关闭 | 20.85 / 28.49 / 20.44 ms | 22.29 / 30.26 / 52.94 ms |
| step3 Button-only 分解 | wrap 中位 ~1.7ms；desc 中位 ~16–18ms（Raster 42.75ms） | — |
| 候选覆盖（参考观测不计 active） | **15/15 top1 一致，15/15 目标在主池**（step3 候选 5–13，Raster 40） | 10/10 |

- 成本比值（按 15 步活跃中位 22.56ms）：vs M223 8B screenshot-only 2,557.5ms = **113.36×（达到 1/100 阈值 ≤25.575ms）**；vs M226 8B+候选教师 83,953ms = **3,721.3×**；较 M261 30.26ms 快 **1.34×**、较 M242 245.25ms 快 **10.87×**；
- **但预注册判定 fail**：完整 3 步仅 4/5（要求 5/5）。失败点：task5 `Raster→Raster Calculator…` 的 Step3 top1 `取消` `[1569,964,80,20]` 正确选中并点击，`clicked=True`；但 `new_wins` 同时包含 `{'title':'','cls':'FlutterMultiWindow'}` 瞬态 helper 窗口与 `Raster Calculator` 对话框；预注册 `dialog_closed = all(h not in wins_after3 for h in new_wins)` 因空标题 helper 仍可见判 False，触发 fallback（close_hwnd + close_dialogs），随后 restored=True；0 错误点击。
- 结论：Button-only step3 观测带来了 **22.56ms / 113× vs screenshot-only** 的成本结果，但“5/5 完整闭环”尚未按预注册成立；需复核 Raster 对话框本身是否已关闭/helper 窗口是否瞬态（M264 修正闭环判据：仅检查所选真实 `dialog_h` 消失 + 记录并清理 helper，再预注册复测）。

## 2. 边界

- 同 5 个 QGIS 安全任务；只改 step3 为 Button-only + 窗口作用域；**不宣称 M263 达成 5/5 strong 或 1/100 里程碑**（4/5 fail，虽 active median 22.56ms ≤25.575ms）；参考观测不计 active；单软件单机；0 采集、未重训 Florence。

## 3. 下一步（`M264`：修正 helper 判据后复测 step3 Button-only 闭环）

- 预注册 M264：同 5 任务；step1/2 M261 无 bridge UIA MenuItem；step3 Button-only 同 M263；修正 `dialog_closed` = 所选真实 `dialog_h` 不在 `wins_after3`（空标题/瞬态 helper 窗口单独记录，不计入真实对话框关闭判据，并在 cleanup 中关闭），`restored` 仍要求 new_wins 全部清理、dd_end≤base_dd、ping_ok；判据 5/5 + 活跃中位 ≤25.575ms = strong（达到 1/100 vs screenshot-only），5/5 + 25.575<中位<30.26ms = partial，<5 或 ≥30.26ms = fail；0 采集、确定性重训 ~0.6 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M263：step3 Button-only 观测 4/5 fail（active median 22.56ms、113.4× vs screenshot-only、3721× vs teacher、覆盖 15/15；task5 Raster 因 transient FlutterMultiWindow 空标题 helper 被计入 closed 判据而误判 False，fallback 后 restored 5/5）；次步 M264 修正判据复测 |
