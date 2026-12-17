# M271 结果：M264 协议 + 本地化关闭按钮发现（`{取消,关闭}`）泛化到 **4 个新安全 QGIS 任务** **4/4 strong**；12 步活跃中位 **25.31ms = 101.05× vs 8B screenshot-only**

> 日期：2026-12-18　预注册：`M271_PREREG.md`（4 新任务；4/4 + 活跃中位 ≤25.575ms = strong）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **37.7 秒**（计 0.6 训练分钟）；live 脚本 **1.54 分钟**；今日训练预算 **2.3/600 分钟**、采集 **0/2**。

---

## 1. 结果（4 新任务；QGIS 3.44.15 pid 30708；step1/2 无 bridge UIA MenuItem-only；step3 Button-only 池发现 enabled `{取消,关闭}`（优先取消）并用实际文本评分；修正 dialog_h 关闭）

| 新任务 | Step1 | Step2 | 发现的关闭按钮 | Step3 top1 | closed | 恢复 | 完整成功 |
|---|---|---|---|---|---|---|---:|---|
| Project→`Snapping Options…` | ✅ `Project` | ✅ → `Project Snapping Settings` | `['关闭']` → chosen `关闭` | `关闭` `[1788,663,21,21]` | ✅ | ✅ | **True** |
| Settings→`Keyboard Shortcuts…` | ✅ `Settings` | ✅ → `Keyboard Shortcuts` | `['关闭','关闭']` → chosen `关闭` | `关闭` `[1440,525,34,30]` | ✅ | ✅ | **True** |
| Processing→`History…` | ✅ `Processing` | ✅ → `Processing History` | `['关闭','关闭']` → chosen `关闭` | `关闭` `[1427,543,34,30]` | ✅ | ✅ | **True** |
| Layer→`Embed Layers and Groups…` | ✅ `Layer` | ✅ → `Select Layers and Groups to Embed` | `['关闭','取消']` → chosen `取消`（优先） | `取消` `[1303,826,80,20]` | ✅ | ✅ | **True** |

- **预注册判定 strong**：4/4 完整成功、恢复 4/4、0 fallback、0 错误点击、helper 空、`still_before/after_cleanup` 空、覆盖参考 **12/12 top1 一致/12/12 目标存在**。
- 12 步活跃中位 **25.31ms**（obs 24.36 + score 0.92；均值 27.19；p25–p75 24.02–27.02；min–max 12.13–50.23）；按步骤中位 menu_open 23.77 / dialog_open 32.57 / cancel_close 25.20ms；step1/2 UIA MenuItem 中位 24.22ms。
- 成本比值：vs 8B screenshot-only 2,557.5ms = **101.05×**（阈值 25.575ms，余量 0.265ms，**单次 4-task 边缘过 1/100**）；vs 8B+candidate 教师 83,953ms = **3,317.0×**；task_seconds 10.12–10.23s/任务（含 2.5s settle 等，非端到端实时性口径）。
- 对比 M270：同样 Step1/2 5/5 成功，但 Step3 用固定 `取消` 仅 1/5；M271 从 Button-only 池发现本地化关闭文本（3 个对话框为 `关闭`，1 个为 `取消`）后 4/4 全部关闭成功，证明**泛化失败主因是按钮词表而非观测/策略**。

## 2. 边界

- 4 个新 QGIS 安全任务单次运行（n=4/12 步；仅打开菜单→对话框→关闭，不改状态/不保存/不输入）；本地化关闭按钮发现仅 `{取消,关闭}` 白名单内；排除 Plugins 因 M270 发现外部网络瞬态 `Fetching repositories` 窗；活跃步不含固定等待/点击/参考/清理；**M264–M268 系列已表明 1/100 活跃步未稳定复现**（M264 101.29×/M266 95.04×/M268 90.85×），M271 的 101.05× 亦为单次边缘结果（余量 0.265ms），不推翻“1/100 未稳定复现”的系列结论；输入不对称/单软件/精确可访问名 caveat 仍在；0 采集、未重训 Florence。

## 3. 下一步（`M272`：更新 M5 报告 v1.9 纳入 M270 失败边界与 M271 泛化成功）

- 将 M270（5 新任务 1/5 fail：3 对话框用 `关闭` 而非 `取消`，Plugins Fetching repositories 空按钮池；step1/2 5/5、恢复 5/5、0 错误点击；26.02ms 仅诊断）与 M271（4 新任务 + `{取消,关闭}` 发现后 4/4 strong、12 步中位 25.31ms=101.05× 边缘、覆盖 12/12、0 fallback/helper）追加进 `M5_REAL_GUI_REPORT.md`（v1.9；M5-11/新泛化说明/成本边界/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M271：泛化到 4 新任务 + 本地化关闭按钮发现 {取消,关闭}（优先取消）→ 4/4 strong，恢复 4/4，覆盖 12/12，0 fallback/helper；12 步活跃中位 25.31ms（obs 24.36+score 0.92；按步骤 23.77/32.57/25.20）= 101.05× vs screenshot-only（单次边缘）、3316.99× vs teacher；下一步 M272 更新 M5 报告 |
