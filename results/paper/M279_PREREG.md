# M279 预注册：统一协议覆盖 **9 个安全 QGIS 任务**（原 5 + 新 4；本地化关闭发现 + 事件驱动等待）单次验证

> 日期：2026-12-18（今日训练预算 4.1/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：原 5 个 M234 任务在 M264–M273 验证（M273 事件等待 5/5 strong、task 6.70–7.46s）；新 4 个任务（Snapping/Keyboard/History/Embed）在 M271（本地化关闭发现）4/4 strong、M275 组合事件等待 4/4 strong、M277 3× 重复 12/12 strong、task_seconds 中位 6.68s。本步把 **M277 统一协议** 同时应用到 **9 个安全任务**（原 5 + 新 4）单次运行：step1/2 无 bridge UIA MenuItem；step3 从 Button-only 池发现 enabled `{取消,关闭}`（优先取消）并用实际文本生成指令；事件轮询 settle 100ms cap4s / close 100ms cap2s；修正 `dialog_h` 关闭判据/helper 清理；验证同一 handler 是否跨 9 任务全成功且墙钟保持 <9s。
> `moves:` M5 统一协议/泛化整合：将 M271 本地化关闭发现、M273 事件等待、M264 观测统一到同一 9-task 运行，检验单一 handler 跨 9 任务闭环成功与端到端墙钟。
> `expected_delta:` 9 任务 ×3 步：完整 3 步成功 **9/9** 且恢复 9/9、覆盖 27/27；`task_seconds` 中位 **<9.0s** = **strong**；**9/9 且 9.0≤中位<10.1s** = **partial**；**<9/9 或 中位≥10.1s** = **fail**；记录每任务 task_seconds、settle/close wait、发现关闭按钮、helper/fallback/cleanup、active_ms（诊断）；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；9 个白名单安全任务（只开菜单→对话框→关闭）；只点白名单菜单/菜单项与发现 `{取消,关闭}`；事件轮询 100ms cap4s/2s；若超时/无合法关闭按钮/安全闸失败如实记 fail 并清理；每任务结束 esc_fast+close_dialogs 并验证恢复 9/9；若 <9/9 或 task 中位≥10.1s 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（9 安全任务；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~33-45s；无 live 标签）；
- 任务（原 5，M234/M264/M273）：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Interface Customization…`、`Settings→Options…`、`Raster→Raster Calculator…`；（新 4，M270/M271/M275/M277）：`Project→Snapping Options…`、`Settings→Keyboard Shortcuts…`、`Processing→History…`、`Layer→Embed Layers and Groups…`；ITEM_WHITELIST 锁定这 9 项；MENU_WHITELIST=M42；
- 每任务同 M275/M277：
  1. 清理 esc_fast + focus；
  2. Step1：无 bridge UIA MenuItem-only 主观测 → filter_mb → M220 评分 `Click the '<menu>' menuitem` → 安全闸 → 点击 → 等 0.75s → 主观测菜单打开 → 参考 targeted+bridge 覆盖（不计 active）；
  3. Step2：实时无 bridge UIA MenuItem-only 主观测 → M220 评分 `Click the '<item>' menuitem` → 安全闸/参考覆盖 → 点击 → 事件轮询 visible_windows 每 100ms 直到 useful new window（cap 4s），记录 settle_wait_s、`dialog_h=max面积`、helper 单列；
  4. Step3：Button-only 窗口作用域主观测 → 池中筛选 enabled ∈ {取消,关闭}（优先取消）得实际文本 → 指令 `Click the '<text>' button` → M220 同池评分 → 安全闸 top1==chosen 且 ∈ {取消,关闭} enabled/屏内 → 参考 all-desc 覆盖 → 点击 → 事件轮询每 100ms 直到真实 dialog_h 不在可见窗（cap 2s），记录 close_wait_s；`dialog_closed = (dialog_h not in wins_after3)`；helper 单列/cleanup；仅真实 dialog_h 仍在时 fallback；
  5. 清理/恢复：esc_fast + focus + new_wins 残留 close/log + `still_before/after_cleanup` + `restored = still_after empty and dd_end<=base_dd and ping_ok`；
  6. 记录每任务 `task_seconds`、settle/close waits、active（诊断）、完整成功/恢复/发现按钮/helper/fallback；覆盖期望 27/27。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 **9/9** + 恢复 9/9 + `task_seconds` 中位 **<9.0s** | **strong（统一协议 9 任务闭环 + 墙钟降本）** |
| 完整 3 步 **9/9** + **9.0s ≤ task_seconds 中位 < 10.1s** | **partial** |
| **<9/9 或 task 中位 ≥10.1s 或恢复 <9/9** | **fail** |

- 0 采集、未重训 Florence；不外推其他任务/软件；端到端 task_seconds 与活跃步 active_ms 分开报告（active 仅诊断，不作端到端实时性证明）；单软件/精确可访问名/输入不对称 caveat 仍在；不宣称 Skydive 式实时性。

## 3. 边界

- 9 个 QGIS 安全任务单次运行；只统一组合既有 M271 本地化关闭发现 + M273 事件等待 + M264 观测，不改变策略/训练/live 标签；参考观测不计 active 但计入 task_seconds；菜单展开 0.75s 与 cleanup 固定等待未优化；排除 Plugins 瞬态；0 采集；不重训 Florence；不重复 Notepad close-tab。
