# M277 预注册：M275 组合协议 **3× 重复（4 新任务 ×3 = 12 episodes / 36 步）** 墙钟与可靠性稳定性验证

> 日期：2026-12-18（今日训练预算 3.5/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：`M275` 在 4 个新安全任务（Snapping Options / Keyboard Shortcuts / Processing History / Embed Layers and Groups）组合本地化关闭发现 `{取消,关闭}`（优先取消）与事件驱动等待（100ms 轮询，settle cap4s / close cap2s）：4/4 strong、覆盖 12/12、0 fallback/helper、`task_seconds` 中位 **6.70s**（6.65–6.95；对照 M271 10.12–10.23s）、settle_wait 中位 0.0s、close_wait 0.0s；但单次 n=4。本步用同协议 3× 重复（4 tasks×3 = **12 episodes/36 步**，单次 M220 重训）检验 task_seconds ~6.7s 与 12/12 成功/恢复的稳定性（含本地化关闭按钮发现与事件轮询）。
> `moves:` M5 端到端墙钟 + 泛化稳健性：3× 重复 M275 组合协议，检验 6.7s 墙钟与 12/12 闭环成功是否稳定（不改变任务/观测/按钮发现/事件轮询/判据）。
> `expected_delta:` 4 新任务 ×3 重复：完整 3 步成功 **12/12** 且恢复 12/12、覆盖 36/36；36 步 `task_seconds` 中位 **<9.0s** = **strong**（复现 M275 6.70s 墙钟降本）、**12/12 且 9.0≤中位<10.1s** = **partial**、**<12/12 或 中位≥10.1s** = **fail**；记录每 repeat（4 episodes）task_seconds 中位/等待、发现关闭按钮、helper/cleanup、fallback、active_ms（诊断）；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；同 M275 4 新安全任务/白名单；只点白名单菜单/菜单项与发现 `{取消,关闭}`；事件轮询 100ms cap4s/2s；若某 episode 超时/无合法关闭按钮/安全闸失败如实记 fail 并清理；每 episode 结束 esc_fast+close_dialogs 并验证恢复 12/12；若 <12/12 或 task 中位≥10.1s 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（4 新任务 ×3 重复 = 12 episodes；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~33-45s；无 live 标签）；
- 任务 repeat×3：`Project→Snapping Options…`、`Settings→Keyboard Shortcuts…`、`Processing→History…`、`Layer→Embed Layers and Groups…`；ITEM_WHITELIST 锁定这 4 项；MENU_WHITELIST=M42；
- 每 episode 同 M275：
  1. 清理 esc_fast + focus；
  2. Step1：无 bridge UIA MenuItem-only 主观测 → filter_mb → M220 评分 `Click the '<menu>' menuitem` → 安全闸 → 点击 → 等 0.75s → 主观测菜单打开 → 参考 targeted+bridge 覆盖（不计 active）；
  3. Step2：实时无 bridge UIA MenuItem-only 主观测 → M220 评分 `Click the '<item>' menuitem` → 安全闸/参考覆盖 → 点击 → 事件轮询 visible_windows 每 100ms 直到 useful new window（cap 4s），记录 settle_wait_s、`dialog_h=max面积`、helper 单列；
  4. Step3：Button-only 窗口作用域主观测 → 池中筛选 enabled ∈ {取消,关闭}（优先取消）得实际文本 → 指令 `Click the '<text>' button` → M220 同池评分 → 安全闸 top1==chosen 且 ∈ {取消,关闭} enabled/屏内 → 参考 all-desc 覆盖 → 点击 → 事件轮询每 100ms 直到真实 dialog_h 不在可见窗（cap 2s），记录 close_wait_s；`dialog_closed = (dialog_h not in wins_after3)`；helper 单列/cleanup；仅真实 dialog_h 仍在时 fallback；
  5. 清理/恢复：esc_fast + focus + new_wins 残留 close/log + `still_before/after_cleanup` + `restored = still_after empty and dd_end<=base_dd and ping_ok`；
  6. 记录每 episode `task_seconds`、settle/close waits、active（诊断）、完整成功/恢复/发现按钮/helper/fallback；汇总每 repeat（4 episodes）task_seconds 与总体 36 步统计。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 **12/12** + 恢复 12/12 + 36 步 `task_seconds` 中位 **<9.0s** | **strong（复现 M275 6.70s 墙钟降本）** |
| 完整 3 步 **12/12** + **9.0s ≤ task_seconds 中位 < 10.1s** | **partial** |
| **<12/12 或 task 中位 ≥10.1s 或恢复 <12/12** | **fail** |

- 0 采集、未重训 Florence；不外推其他任务/软件；端到端 task_seconds 与活跃步 active_ms 分开报告（active 仅诊断，不作端到端实时性证明）；best case 墙钟仍远大于 active step，不宣称 Skydive 式实时性；单软件/精确可访问名/输入不对称 caveat 仍在。

## 3. 边界

- 同 M275 4 个 QGIS 新安全任务 ×3 重复；只重复既有 M275 组合协议（本地化关闭发现 + 事件轮询），不改变观测/策略/训练/live 标签；参考观测不计 active 但计入 task_seconds；菜单展开 0.75s 与 cleanup 固定等待未优化；0 采集；不重训 Florence；不重复 Notepad close-tab。
