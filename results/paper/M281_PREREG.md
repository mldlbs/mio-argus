# M281 预注册：QGIS **动作中断/恢复试点**（策略打开对话框后注入外部 Esc 中断，5 trials）

> 日期：2026-12-18（今日训练预算 5.1/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：现有 M264–M279 已验证优化观测、事件等待、本地化关闭与跨任务泛化，但所有闭环都是“由策略点击关闭”；**动作中断/纠正**（Skydive 明确维度）未测。本步在 5 个原 M234 安全任务上：用 M220 策略（无 bridge UIA MenuItem-only 观测 + 安全闸）完成 Step1 打开 `文件` 类主菜单、Step2 点击安全菜单项打开模态对话框；一旦检测到 `dialog_h`，**不执行策略关闭点击**，而是模拟外部中断注入 **1 次 Esc**；每 100ms 轮询 visible_windows 最多 2.0s，直到真实 `dialog_h` 消失；验证恢复（dialog_h 消失、helper/新窗清理、主窗/菜单状态 dd_end≤baseline、bridge ping 正常）并记录恢复延迟；最后 esc_fast 清理。检验“策略打开对话框后外部中断能否安全恢复且无残留/错误点击”。
> `moves:` M5 执行可靠性/中断恢复（Skydive 方向缺口）：从“策略自己取消”扩展到“外部 Esc 中断策略已打开的模态对话框”，验证安全恢复/清理/恢复延迟。
> `expected_delta:` 5 trials（5 原安全任务：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Interface Customization…`、`Settings→Options…`、`Raster→Raster Calculator…`）：**5/5 完整中断恢复** = **strong**、4/5 = **partial**、≤3/5 = **fail**；完整中断恢复 = Step1 菜单选中/安全/点击/菜单打开 + Step2 菜单项选中/安全/点击/对话框打开 + 注入 1 次 Esc 后 ≤2.0s 真实 dialog_h 消失（interrupt_recovered）+ 恢复/清理（无残留新窗、dd_end≤baseline、ping 正常）；记录每步 top1/rect/class/type、reference 覆盖 10/10、`interrupt_recovery_ms`、helper/fallback/still、0 错误点击；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；同原 5 个安全任务/白名单；只打开菜单/对话框，随后注入 1 次 Esc（不点击关闭按钮）；Esc 后轮询 cap 2.0s；任何恢复/清理失败立即 fallback close_hwnd/close_dialogs 并记录，若 restored<5/5 立即中止；结束确认无残留新窗/ping ok；不重训 Florence；不重复 Notepad close-tab。

## 1. 协议（5 原安全任务；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~33-45s；无 live 标签）；
- 任务：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Interface Customization…`、`Settings→Options…`、`Raster→Raster Calculator…`；白名单同 M264；
- 每任务：
  1. `esc_fast` 清理 + focus；
  2. 基线：targeted 观测确认 dd baseline；
  3. Step1：无 bridge UIA MenuItem-only 主观测 → `filter_mb` → 参考 targeted 覆盖 → M220 评分 `Click the '<menu>' menuitem` → 安全闸（精确文本/白名单/enabled/屏内/y≤60）→ 点击 → 等 0.75s；
  4. Step2：无 bridge UIA MenuItem-only 主观测（菜单打开；`dd_open>baseline` 验证菜单打开）→ 参考 targeted 覆盖 → M220 评分 `Click the '<item>' menuitem` → 安全闸（精确文本/ITEM_WHITELIST/enabled/y>45/屏内）→ 点击 → 每 100ms 轮询 visible_windows 最多 4.0s 直到 useful new window（记录 settle_wait、`dialog_h=max面积新窗`、helper 单列）；无新窗则失败；
  5. **外部中断**：不点击关闭按钮；注入 **1 次 Esc**；记录 t0 后每 100ms 轮询 visible_windows 直到真实 `dialog_h` 不在可见窗（cap 2.0s），记录 `interrupt_recovery_ms`、`interrupt_recovered`；记录同批其它新窗残留；若未恢复则 fallback close_hwnd(dialog_h)+close_dialogs；不把 fallback 算中断成功；
  6. 恢复/清理：`esc_fast` + focus + 新窗残留 close/log + `still_before/after_cleanup` + ping_ok + `dd_end<=base_dd` + 主窗可见；`restored` 要求无残留新窗/helper、ping_ok、dd 恢复；`interrupt_success = step1/2 安全点击+菜单/对话框打开+ interrupt_recovered+ !fallback + restored`；
  7. 记录每 trial 结果/延迟/覆盖/helper/cleanup。

## 2. 判据（锁定）

| 5 trials 完整中断恢复 | 判定 |
|---|---|
| **5/5**（全部 interrupt_recovered + restored，0 错误点击/残留） | **strong** |
| **4/5**（restored 5/5） | **partial** |
| **≤3/5 或 restored <5/5** | **fail** |

- 0 采集、未重训 Florence；不外推其他应用/中断类型（只测策略打开安全对话框后的单次 Esc 中断，不测点击中途竞态/多指令切换/键盘输入）；参考覆盖 10/10；中断/恢复 latency 仅诊断指标，不宣称端到端实时性；输入不对称/单软件 caveat 仍在。

## 3. 边界

- 同 M264 5 个 QGIS 安全任务；中断为注入 1 次 Esc、cap 2s，无新模型/训练/Live 标签；不点击关闭按钮（仅 Esc 恢复）；排除 Plugins 网络瞬态与未测应用；0 采集；不重训 Florence；不重复 Notepad close-tab。
