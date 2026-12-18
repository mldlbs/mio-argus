# M283 预注册：动作中断/恢复试点复测（**5 个稳定安全任务**，排除 M281 trial3 瞬态）

> 日期：2026-12-18（今日训练预算 6.2/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 1.0-1.1 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：`M281` 中断试点 fail/aborted n=3：trial1/2（Project Properties、Custom Projections）策略打开对话框后注入 1 次外部 Esc，dialog_h ~102.7ms 消失、restored、0 fallback/helper/错误点击；trial3 `Interface Customization` 策略精确点击后 4s 内未检出对话框且 `dd_end=1`→restored=False 按 stop rule 中止。本步按记录方案在 **5 个稳定安全任务**（排除 trial3 瞬态 Interface Customization）复测同一中断协议：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Options…`、`Raster→Raster Calculator…`、`Project→Snapping Options…`；policy 完成菜单/菜单项打开对话框；不点击关闭，注入 1 次外部 Esc；100ms 轮询 cap2s 直到真实 dialog_h 消失；验证恢复/清理/覆盖。
> `moves:` M5 执行可靠性/中断恢复：在 5 个稳定任务上重试 M281 中断协议，检验外部 Esc 中断后安全恢复是否可达 5/5（排除已记录的 Interface Customization 瞬态打开失败）。
> `expected_delta:` 5 trials：完整中断恢复 **5/5** = **strong**、4/5 = **partial**、≤3/5 = **fail**；完整 = Step1/2 安全点击+菜单/对话框打开 + 注入 1 次 Esc 后 ≤2.0s dialog_h 消失（interrupt_recovered）+ restored/无残留/无错误点击；记录 Esc 恢复 ms、settle、helper/still/fallback、覆盖参考 10/10；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；只打开白名单菜单/对话框后注入 1 次 Esc（不点击关闭）；Esc 后轮询 cap 2.0s；恢复/清理失败 fallback close_hwnd/close_dialogs 并记录；若 restored<5/5 立即中止；结束确认无残留新窗/ping ok；不重训 Florence；不重复 Notepad close-tab。

## 1. 协议（5 稳定任务；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~45-65s；无 live 标签）；
- 任务：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Options…`、`Raster→Raster Calculator…`、`Project→Snapping Options…`（均排除 Interface Customization/Plugins）；ITEM_WHITELIST 锁定这 5 项；
- 每任务同 M281：
  1. `esc_fast` 清理 + focus；targeted 基线 dd；
  2. Step1：无 bridge UIA MenuItem-only 主观测 → filter_mb → 参考 targeted 覆盖 → M220 评分 `Click the '<menu>' menuitem` → 安全闸（精确/白名单/enabled/y≤60/屏内）→ 点击 → 等 0.75s；
  3. Step2：无 bridge UIA MenuItem-only 主观测（菜单打开 dd_open>baseline）→ 参考 targeted 覆盖 → M220 评分 `Click the '<item>' menuitem` → 安全闸（精确/ITEM_WHITELIST/enabled/y>45/屏内）→ 点击 → 每 100ms 轮询 visible_windows 最多 4s 直到 useful new window（记录 settle、dialog_h=max面积、helper 单列）；无新窗失败；
  4. **外部中断**：不点击关闭按钮；注入 **1 次 Esc**；每 100ms 轮询 visible_windows 直至真实 dialog_h 消失（cap 2s），记录 `interrupt_recovery_ms`、`interrupt_recovered`、其它新窗残留；未恢复则 fallback close_hwnd(dialog_h)+close_dialogs，fallback 不算中断成功；
  5. 恢复/清理：esc_fast + focus + 残留新窗 close/log + `still_before/after_cleanup` + ping_ok + `dd_end<=base_dd` + dialog_h 消失；`restored` 要求无残留新窗/helper、ping_ok、dd 恢复；完整成功 = step1/2 安全点击+菜单/对话框打开+interrupt_recovered+!fallback+restored；
  6. 记录每 trial 结果/Esc 恢复 ms/覆盖/helper/fallback/cleanup。

## 2. 判据（锁定）

| 5 trials 完整中断恢复 | 判定 |
|---|---|
| **5/5**（全部 interrupt_recovered + restored，0 错误点击/残留） | **strong** |
| **4/5**（restored 5/5） | **partial** |
| **≤3/5 或 restored <5/5** | **fail** |

- 0 采集、未重训 Florence；不外推其他应用/中断类型（只测安全对话框打开后单次 Esc 中断，不测点击中途竞态/多指令/键盘输入）；Esc 恢复 latency 仅诊断，不宣称端到端实时性；输入不对称/单软件 caveat 仍在。

## 3. 边界

- 5 个稳定 QGIS 安全任务（排除 M281 瞬态 Interface Customization 与 Plugins 网络瞬态）；中断为注入 1 次 Esc、cap 2s；无新模型/训练/live 标签；0 采集；不重训 Florence；不重复 Notepad close-tab。
