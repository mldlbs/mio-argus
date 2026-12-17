# M273 预注册：QGIS 5 安全任务 **事件驱动等待（轮询替代固定 sleep）** 端到端墙钟降本

> 日期：2026-12-18（今日训练预算 2.3/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：M264–M271 活跃步成本 ~25–28ms（约 90–101× vs screenshot-only），但端到端 `task_seconds` M264 ~10.1s / M266 10.38s / M271 10.12–10.23s，主要来自固定等待（点击菜单项后 2.5s settle、点击关闭后 1.0s 等）；这属于离散固定 sleep，而非事件/反馈驱动。本步按 Skydive 式“连续/事件反馈降低端到端延迟”方向，在相同 5 个 M234 安全任务上把固定等待替换为 **事件轮询**：点击菜单项后每 100ms 轮询 `M20.visible_windows()` 直到出现 useful 新窗（cap 4.0s，记录 `settle_wait_s`）；点击 `取消` 后每 100ms 轮询直到真实 `dialog_h` 消失（cap 2.0s，记录 `close_wait_s`）；其余观测/策略/关闭判据/cleanup 同 M264。
> `moves:` M5 端到端执行延迟/连续反馈：去掉固定 2.5s/1.0s 等待，用事件轮询触发下一步，测 task_seconds 墙钟是否下降且保持 5/5 闭环成功/恢复与活跃步延迟。
> `expected_delta:` 5 安全任务：完整 3 步成功 **5/5**、恢复 5/5、覆盖 15/15；`task_seconds` 中位 **<9.0s** = **strong**（旧 ~10.1–10.4s）；**5/5 且 9.0≤中位<10.1s** = **partial**；**<5/5 或 中位≥10.1s** = **fail**；记录 settle_wait_s/close_wait_s 分布、active_ms（诊断）、fallback/helper/cleanup、0 错误点击；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；同 M264 5 个安全任务/白名单；轮询间隔 100ms，对话框出现 cap 4s、关闭 cap 2s；若对话框在 cap 内未出现或未关闭记录失败并 fallback/清理；每任务结束 esc_fast+close_dialogs 并验证恢复 5/5；若 <5/5 或 task 中位≥10.1s 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（5 安全任务；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~33-45s；无 live 标签）；
- 任务同 M264：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Interface Customization…`、`Settings→Options…`、`Raster→Raster Calculator…`；白名单同 M264；
- 每任务：
  1. 清理 esc_fast + focus（同 M264，含固定 Esc×3 清理；不改）；
  2. Step1：无 bridge UIA MenuItem-only 主观测 → filter_mb → M220 评分 `Click the '<menu>' menuitem` → 安全闸 → 点击 → **等 0.75s（菜单展开保持原样）** → 主观测菜单打开 → 参考覆盖（不计 active）；
  3. Step2：实时无 bridge UIA MenuItem-only 主观测 → M220 评分 `Click the '<item>' menuitem` → 安全闸/参考覆盖 → 点击 → **事件轮询** `visible_windows` 每 100ms 直到 useful new dialog window（cap 4.0s），记录 `settle_wait_s`、`new_windows`、`dialog_h=max面积`、helper 单列；若 cap 内无新窗 `dialog_opened=False` 失败；
  4. Step3：Button-only 窗口作用域主观测 → M220 评分 `Click the '取消' button` → 参考覆盖 → 点击 → **事件轮询** 每 100ms 直到真实 `dialog_h` 不在可见窗（cap 2.0s），记录 `close_wait_s`；`dialog_closed = (dialog_h not in wins_after3)`；helper 单列/cleanup；仅真实 dialog_h 仍在时 fallback；
  5. 清理/恢复：esc_fast + focus + new_wins 残留 close/log + `still_before/after_cleanup` + `restored = still_after empty and dd_end<=base_dd and ping_ok`；
  6. 记录每任务 `task_seconds`（含全部等待/参考/清理）、`settle_wait_s/close_wait_s`、active_ms（诊断）、完整成功/恢复/helper/fallback。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 **5/5** + 恢复 5/5 + `task_seconds` 中位 **<9.0s** | **strong（端到端任务墙钟降本）** |
| 完整 3 步 **5/5** + **9.0s ≤ task_seconds 中位 < 10.1s** | **partial** |
| **<5/5 或 task 中位 ≥10.1s 或恢复 <5/5** | **fail** |

- 0 采集、未重训 Florence；不外推其他任务/软件；活跃步口径/端到端墙钟口径分开报告（active_ms 仅诊断，不作端到端实时性证明）；输入不对称 caveat 仍在；best case 下的端到端墙钟仍远大于活跃步，不宣称 Skydive 式实时性。

## 3. 边界

- 同 M264 5 个 QGIS 安全任务；仅等待方式从固定 sleep 改为事件轮询（100ms/cap 4s/2s），观测/关闭判据/安全闸/训练不变；不把菜单展开 0.75s 与 cleanup Esc 等待算作事件优化（保持原样）；0 采集；不重训 Florence；不重复 Notepad close-tab。
