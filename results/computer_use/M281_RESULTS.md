# M281 结果：动作中断/恢复试点 **fail（2/3 完整中断恢复后 trial3 对话框未检出→中止）**；成功 trial Esc 恢复中位 102.72ms

> 日期：2026-12-18　预注册：`M281_PREREG.md`（5 trials；5/5 strong、4/5 partial、≤3 fail；restored<5/5 立即中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **64.5 秒**（计 1.1 训练分钟）；live 脚本 **1.74 分钟**；今日训练预算 **6.2/600 分钟**、采集 **0/2**。

---

## 1. 结果（原 5 个 M234 安全任务；QGIS 3.44.15 pid 30708；策略打开菜单/对话框后注入 1 次外部 Esc，不点击关闭按钮）

| Trial | 任务 | Step1/2 选择/点击 | 对话框检测（settle） | 外部 Esc 中断恢复 | 恢复/清理 | 完整成功 |
|---|---|---|---:|---|---:|---:|
| 1 | Project→`Properties…` | `Project` / `Properties…` clicked | ✅ 0.51s | ✅ dialog_h 消失 **102.66ms** | restored=True；still/helper=[]；fallback=False | **True** |
| 2 | Settings→`Custom Projections…` | `Settings` / `Custom Projections…` clicked | ✅ 0.81s | ✅ dialog_h 消失 **102.79ms** | restored=True；still/helper=[]；fallback=False | **True** |
| 3 | Settings→`Interface Customization…` | `Settings` / `Interface Customization…` clicked | ❌ cap 4s 无新窗（**4.08s**） | 未触发（无 dialog_h） | restored=False（dd_end=1 > base 0，菜单/状态未完全回基线） | **False** |

- **预注册判定 fail**：trial3 `dialog_opened=False`、`restored=False` → 按 stop rule 立即中止，n=3、完整中断恢复 2/3；**未达到 strong/partial**。
- 成功完成中断的 2 个 trial：策略打开对话框后未点击关闭按钮，1 次 Esc 在 ~103ms 内使真实 `dialog_h` 消失（轮询 100ms），0 fallback、0 helper/still 残留、ping 正常；覆盖参考 6/6 top1 一致/6 目标存在；0 错误点击（安全闸）。
- Trial3 失败点：Step2 `Interface Customization…` 已被策略正确选中/安全点击（top1 精确、rect `[182,147,244,25]`），但后续 4s 内未检测到 useful new window；`dd_end=1` 显示菜单可能未关闭/点击未生效（同任务在 M264/M271/M279 曾成功）；属**打开对话框的瞬态/点击失效或检测盲点**，不是 Esc 中断本身失败；本轮按预注册中止，未继续重试同配置。
- 诊断：**Esc 中断恢复成功样本的 `interrupt_recovery_ms` = 102.66 / 102.79ms（中位 102.72ms）**；settle_wait 成功样本 0.51/0.81s，失败 trial 4.08s cap；只作诊断，不作端到端实时性主张。

## 2. 判定与边界

- **成立（小样本）**：2 次完整中断恢复（策略开对话框 → 外部 1×Esc → dialog_h ~103ms 消失 → 无残留/恢复基线）；0 错误点击、0 采集。
- **不成立/未完成**：M281 整体 fail（trial3 对话框未打开/未检出 + restored=False 中止；n=3 非 5）；不能宣称 5/5 中断恢复；只测安全对话框打开后的单次 Esc 中断，不测点击中途竞态/多指令/键盘输入；QGIS 单软件单机；输入不对称 caveat 仍在；0 采集、未重训 Florence。

## 3. 下一步（`M282`：更新 M5 报告 v1.14 纳入 M281 中断恢复试点部分结果与失败边界）

- 将 M281（2 个成功 trial Esc 恢复 ~102.7ms、0 残留/0 错误点击；trial3 `Interface Customization…` 对话框 4s 未检出且 dd_end=1→restored=False，按 stop rule 中止，整体 fail 2/3）作为**未完成/负结果边界**追加进 `M5_REAL_GUI_REPORT.md`（v1.14；不加入成功主张，记 blocker/原因与后续修正方向）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M281：动作中断/恢复试点 fail（2/3 完整：Esc 后 dialog_h ~102.7ms 消失、0 fallback/helper/still/错误点击；trial3 Interface Customization 无新窗 4.08s + dd_end=1 -> restored=False 中止；n=3 非 5，覆盖 6/6）；不宣称中断恢复 strong；下一步 M282 更新 M5 报告边界 |
