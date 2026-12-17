# M275 预注册：4 新任务组合 **本地化关闭按钮发现 `{取消,关闭}` + 事件驱动等待**（端到端墙钟降本泛化）

> 日期：2026-12-18（今日训练预算 2.9/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：`M271` 在 4 个新安全任务（Snapping Options / Keyboard Shortcuts / Processing History / Embed Layers and Groups）用本地化关闭按钮发现（`{取消,关闭}` 优先取消）4/4 strong，但 `task_seconds` 仍 10.12–10.23s（固定 2.5s settle + 1.0s close）；`M273` 在原 5 任务用 100ms 事件轮询替代固定等待后 5/5 strong、`task_seconds` 中位降到 7.32s。本步把两者组合到 4 个新任务，测端到端墙钟降本是否泛化：step3 从 Button-only 池发现 enabled `{取消,关闭}`（优先取消）并用实际文本生成指令；step2 点击菜单项后每 100ms 轮询 `visible_windows` 直到新窗（cap 4s）；step3 点击关闭后每 100ms 轮询直到真实 `dialog_h` 消失（cap 2s）；其余观测/关闭判据/cleanup 同 M271。
> `moves:` M5 端到端执行延迟 + 泛化：把 M271 新任务本地化关闭发现与 M273 事件驱动等待组合，测 4 新任务的 task_seconds 是否从 ~10.1s 降到 <9.0s 且保持 4/4 闭环成功/恢复。
> `expected_delta:` 4 新任务 ×3 步：完整 3 步成功 **4/4** 且恢复 4/4、覆盖 12/12；`task_seconds` 中位 **<9.0s** = **strong**（对照 M271 10.12–10.23s）；**4/4 且 9.0≤中位<10.1s** = **partial**；**<4/4 或 中位≥10.1s** = **fail**；记录 settle_wait/close_wait 分布、发现按钮/关闭、fallback/helper/cleanup、active_ms（诊断）；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；同 M271 4 个新安全任务；只点白名单菜单/菜单项与发现的 `取消`/`关闭`；轮询 100ms、对话框出现 cap 4s、关闭 cap 2s；若 cap 超时/无合法关闭按钮/安全闸失败如实记 fail 并清理；每任务结束 esc_fast+close_dialogs 并验证恢复 4/4；若 <4/4 或 task 中位≥10.1s 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（4 新任务；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~33-45s；无 live 标签）；
- 任务：`Project→Snapping Options…`、`Settings→Keyboard Shortcuts…`、`Processing→History…`、`Layer→Embed Layers and Groups…`；ITEM_WHITELIST 锁定这 4 项；MENU_WHITELIST=M42；
- 每任务：
  1. 清理 esc_fast + focus；
  2. Step1：无 bridge UIA MenuItem-only 主观测 → filter_mb → M220 评分 `Click the '<menu>' menuitem` → 安全闸 → 点击 → 等 0.75s → 主观测菜单打开 → 参考 targeted+bridge 覆盖（不计 active）；
  3. Step2：实时无 bridge UIA MenuItem-only 主观测 → M220 评分 `Click the '<item>' menuitem` → 安全闸/参考覆盖 → 点击 → **事件轮询** visible_windows 每 100ms 直到 useful new window（cap 4s），记录 settle_wait_s、`dialog_h=max面积`、helper 单列；
  4. Step3：Button-only 窗口作用域主观测 → 池中筛选 enabled ∈ {取消,关闭}（优先取消）得实际文本 chosen_close_text → 指令 `Click the '<chosen_close_text>' button` → M220 在同池评分 → 安全闸要求 top1==chosen 且 ∈ {取消,关闭} enabled/屏内 → 参考 all-desc 覆盖 → 点击 → **事件轮询** 每 100ms 直到真实 dialog_h 不在可见窗（cap 2s），记录 close_wait_s；`dialog_closed = (dialog_h not in wins_after3)`；helper 单列/cleanup；仅真实 dialog_h 仍在时 fallback；
  5. 清理/恢复：esc_fast + focus + new_wins 残留 close/log + `still_before/after_cleanup` + `restored = still_after empty and dd_end<=base_dd and ping_ok`；
  6. 记录每任务 task_seconds（含全部等待/参考/清理）、settle_wait_s/close_wait_s、active_ms（诊断）、完整成功/恢复/发现按钮/helper/fallback。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 **4/4** + 恢复 4/4 + `task_seconds` 中位 **<9.0s** | **strong（端到端墙钟降本 + 新任务泛化）** |
| 完整 3 步 **4/4** + **9.0s ≤ task_seconds 中位 < 10.1s** | **partial** |
| **<4/4 或 task 中位 ≥10.1s 或恢复 <4/4** | **fail** |

- 0 采集、未重训 Florence；不外推其他未测任务/软件；端到端 task_seconds 与活跃步 active_ms 分开报告（active 仅诊断，不作端到端实时性证明）；输入不对称 caveat 仍在；best case 墙钟仍远大于 active step，不宣称 Skydive 式实时性。

## 3. 边界

- 4 个新 QGIS 安全菜单→对话框任务；仅组合 M271 本地化关闭发现与 M273 事件轮询，不改变观测/策略/训练/live 标签；参考观测不计 active 但计入 task_seconds；菜单展开 0.75s 与 cleanup 固定等待未优化；0 采集；不重训 Florence；不重复 Notepad close-tab。
