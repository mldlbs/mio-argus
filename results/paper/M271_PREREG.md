# M271 预注册：M264 协议泛化到 **4 个新安全 QGIS 任务 + 本地化关闭按钮发现（`取消`/`关闭`）**（4 tasks ×3 步 = 12 活跃步）

> 日期：2026-12-18（今日训练预算 1.7/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：`M270` 在 5 个新任务上非常清楚：step1/2 5/5 成功、恢复 5/5、0 错误点击，但 step3 仅 1/5 成功：Snapping Options / Keyboard Shortcuts / Processing History 三个新对话框的关闭按钮为本地化 **`关闭`**（无 `取消`），固定 `取消` 指令→安全闸拒绝→fallback；`Manage and Install Plugins` 弹出外部网络瞬态 `Fetching repositories` 进度窗（Button-only 池空），不适合作为稳定安全任务。本步修正泛化：在 4 个稳定新任务（`Project→Snapping Options…`、`Settings→Keyboard Shortcuts…`、`Processing→History…`、`Layer→Embed Layers and Groups…`；排除 Plugins）复测 M264 观测协议；step3 从 Button-only 池中查找 enabled 且归一化文本 ∈ {`取消`,`关闭`} 的按钮（优先 `取消`，否则 `关闭`），用**实际发现的按钮文本**生成指令 `Click the '<text>' button` 再评分/安全闸/点击；其余（step1/2 无 bridge UIA MenuItem、修正 `dialog_h` 关闭判据、helper 清理/fallback）不变。
> `moves:` M5 泛化：把 step3 安全关闭策略从固定 `取消` 扩展为从环境 Button-only 池发现的本地化 `{取消,关闭}` 按钮，并测 4 个新任务闭环/延迟，验证 M264 协议能否跨任务泛化（不改变策略训练/观测类型）。
> `expected_delta:` 4 新任务 ×3 步：完整 3 步闭环成功 **4/4** 且恢复 4/4、12 步主活跃中位（obs+score，不含等待/点击/参考/清理）**≤25.575ms** = **strong（新任务复现 1/100 活跃步阈值 vs 8B screenshot-only）**；**4/4 且 25.575<中位<30.26ms** = **partial**；**<4/4 或 中位≥30.26ms** = **fail**；记录每任务发现的关闭按钮文本/池、top1/rect/class/type、helper/cleanup、恢复、覆盖 12/12；若某任务无 {取消,关闭} enabled 按钮或安全闸失败如实记 fail；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；只点白名单菜单/菜单项与发现的 `取消`/`关闭` 按钮；每任务结束 esc_fast+close_dialogs 并验证恢复 4/4；任何恢复失败立即中止并记 blocker；若 <4/4 或中位≥30.26ms 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（4 新任务；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~33-45s；无 live 标签）；
- 任务：`Project→Snapping Options…`、`Settings→Keyboard Shortcuts…`、`Processing→History…`、`Layer→Embed Layers and Groups…`；ITEM_WHITELIST 锁定这 4 项；MENU_WHITELIST=M42；
- 每任务：
  1. `esc_fast` 清理 + focus；
  2. Step1：无 bridge UIA MenuItem-only 主观测 → `filter_mb` → M220 评分 `Click the '<menu>' menuitem` → 安全闸 → 点击 → 等 0.75s → 主观测菜单打开 → 参考 targeted+bridge 覆盖（不计 active）；
  3. Step2：实时无 bridge UIA MenuItem-only 主观测 → M220 评分 `Click the '<item>' menuitem` → 安全闸 → 参考覆盖 → 点击 → 等 2.5s → 新窗检测，`dialog_h=max 面积新窗`，helper 单列；
  4. Step3：Button-only 窗口作用域主观测 → 在池中筛选 enabled 且 norm(text) ∈ {norm(`取消`),norm(`关闭`)}，优先 `取消` 否则 `关闭`，得到实际文本 `chosen_close_text` → 生成指令 `Click the '<chosen_close_text>' button` → M220 在同一池评分 → 安全闸要求 top1 归一化文本 == chosen 且文本 ∈ {取消,关闭} 且 enabled/屏内 → 参考 all-desc 覆盖（不计 active）→ 点击 → 等 1.0s → `dialog_closed = (真实 dialog_h not in wins_after3)`；helper 不计入、cleanup 关闭；仅真实 dialog_h 仍在时 fallback；若池中无合法关闭按钮，不点击并记 fail；
  5. 清理/恢复：esc_fast + focus + new_wins 残留 close/log + `still_before/after_cleanup` + `restored = still_after empty and dd_end<=base_dd and ping_ok`；
  6. 记录每任务完整成功/恢复/发现按钮/候选/关闭判据/覆盖/清理。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 **4/4** + 恢复 4/4 + 12 步活跃中位 **≤25.575ms** | **strong（新任务复现 1/100 active-step vs 8B screenshot-only 2557.5ms）** |
| 完整 3 步 **4/4** + **25.575 < 中位 < 30.26ms** | **partial** |
| **<4/4 或 中位 ≥30.26ms 或恢复 <4/4** | **fail** |

- 0 采集、未重训 Florence；不外推其他未测任务/软件；活跃步口径不含等待/点击/参考/清理（task_seconds 含 2.5s settle 等，不作端到端实时性主张）；输入不对称 caveat 仍在；报告 vs 2,557.5ms/83,953ms 比值。

## 3. 边界

- 4 个新 QGIS 安全菜单→对话框任务；仅扩展 step3 关闭按钮发现 {取消,关闭}（优先取消）；不改变观测/策略/训练/live 标签；参考观测不计 active；排除 Plugins 因外部网络瞬态 Fetching repositories 窗（M270 记录）；0 采集；不重训 Florence；不重复 Notepad close-tab。
