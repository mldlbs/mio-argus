# M270 预注册：M264 优化 3 步协议泛化到 **5 个新安全 QGIS 任务**（5 tasks ×3 步 = 15 活跃步）

> 日期：2026-12-18（今日训练预算 1.1/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：M264–M268 成本结果全部在相同 5 个 M234 任务上（Raster Calculator 等）；M264 修正协议 5/5 strong 25.25ms（101.29×），M266/M268 重复 15/15 成功但中位 26.91/28.15ms（partial）。本步不再微调同配置，改测 **泛化**：把 M264 协议（step1/2 无 bridge UIA MenuItem-only；step3 对话框 Button-only；修正 `dialog_h` 关闭判据）用于 **5 个未见安全任务**：`Project→Snapping Options…`、`Settings→Keyboard Shortcuts…`、`Plugins→Manage and Install Plugins…`、`Processing→History…`、`Layer→Embed Layers and Groups…`（仅打开菜单→打开对话框→点击 `取消` 关闭，不保存/不输入）；观察闭环成功与活跃延迟。
> `moves:` M5 泛化/稳健性：在 5 个新 QGIS 安全菜单/对话框任务上测试 M264 优化观测与关闭判据是否保持闭环成功与低延迟，避免只对原 5 任务过拟合。
> `expected_delta:` 5 个新安全任务 ×3 步：完整闭环成功 **5/5** 且 15 步主活跃中位（obs+score，不含等待/点击/参考/清理）**≤25.575ms** = **strong（在新任务复现 1/100 活跃步阈值 vs 8B screenshot-only）**；**5/5 且 25.575<中位<30.26ms** = **partial**；**<5/5 或 中位≥30.26ms** = **fail**；若某任务菜单项不可用/无 `取消` 按钮/安全闸失败，如实记录为失败（不视为 strong）；参考观测（不计 active）检查 15/15 top1/target 覆盖；记录每任务 top1/rect/class/type、对话框按钮文本、helper/cleanup、恢复；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；只点白名单菜单/菜单项与打开对话框的 `取消`；每任务结束 esc_fast+close_dialogs 并验证恢复 5/5；任何恢复失败立即中止并记 blocker；若 <5/5 或中位≥30.26ms 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（5 新任务；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~33-45s；无 live 标签）；
- 任务：`Project→Snapping Options…`、`Settings→Keyboard Shortcuts…`、`Plugins→Manage and Install Plugins…`、`Processing→History…`、`Layer→Embed Layers and Groups…`；MENU_WHITELIST=M42 白名单；ITEM_WHITELIST 锁定为新 5 项归一化文本（不包含旧任务项，防误点）；
- 每任务同 M264：
  1. `esc_fast` 清理 + focus；
  2. Step1：无 bridge UIA MenuItem-only 主观测 → `filter_mb` → M220 评分 `Click the '<menu>' menuitem` → 安全闸（白名单/enabled/屏内）→ 点击 → 等 0.75s → 主观测菜单打开 → 参考 targeted+bridge 覆盖（不计 active）；
  3. Step2：实时无 bridge UIA MenuItem-only 主观测 → M220 评分 `Click the '<item>' menuitem` → 安全闸（ITEM_WHITELIST/y>45/屏内）→ 点击前参考覆盖 → 点击 → 等 2.5s → 新窗检测，`dialog_h=max 面积新窗`，helper 单列；
  4. Step3：Button-only 窗口作用域主观测 → M220 评分 `Click the '取消' button` → 参考 all-desc 覆盖 → 点击 → 等 1.0s → `dialog_closed = (真实 dialog_h not in wins_after3)`；helper 不计入、cleanup 关闭；仅真实 dialog_h 仍在时 fallback；
  5. 清理/恢复：esc_fast + focus + new_wins 残留 close/log + `still_before/after_cleanup` + `restored = still_after empty and dd_end<=base_dd and ping_ok`；
  6. 记录每任务完整 3 步成功/恢复/helper/cleanup；参考覆盖期望 15/15。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 **5/5** + 恢复 5/5 + 15 步活跃中位 **≤25.575ms** | **strong（新任务复现 1/100 active-step vs 8B screenshot-only 2557.5ms）** |
| 完整 3 步 **5/5** + **25.575 < 中位 < 30.26ms** | **partial** |
| **<5/5 或 中位 ≥30.26ms 或恢复 <5/5** | **fail** |

- 0 采集、未重训 Florence；不外推其他未测任务/软件；活跃步口径不含等待/点击/参考/清理（task_seconds 含 2.5s settle 等，不作端到端实时性主张）；输入不对称 caveat 仍在；报告 vs 2,557.5ms/83,953ms 比值。

## 3. 边界

- 5 个新 QGIS 安全菜单→对话框任务；step3 仍只找 `取消`（若某些对话框仅本地化 `关闭`/其他按钮，该任务失败并如实记录，后续另立 prereg 决定是否扩展按钮白名单）；不改变策略/训练/live 标签；参考观测不计 active；0 采集；不重训 Florence；不重复 Notepad close-tab。
