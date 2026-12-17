# M266 预注册：M264 协议 **3× 重复（15 episodes / 45 活跃步）** 稳定性验证

> 日期：2026-12-18（新一天训练预算重置后：0/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：`M264` step1/2 无 bridge UIA MenuItem-only + step3 对话框 Button-only + 修正 dialog_h 关闭判据：5/5 strong，15 步活跃中位 **25.25ms = 101.29× vs 8B screenshot-only**（首次达到 1/100 活跃步阈值 ≤25.575ms，余量仅 0.325ms；3,324.9× vs candidate teacher；覆盖 15/15）；但 n=5 tasks / 15 steps 小样本，且 task_seconds ~10.1s 含固定等待（非端到端实时性）。本步用同一协议 3× 重复（5 tasks ×3 = **15 episodes / 45 活跃步**，单次 M220 重训），检验 1/100 活跃步结果是否稳定、逐重复中位是否跨阈值。
> `moves:` M5 成本/稳健性：用 3 次重复（15 episodes/45 active steps）验证 M264 的 1/100 活跃步成本结果与 5/5 闭环（不改变任务/观测/策略/判据），降低小样本偶然性。
> `expected_delta:` 同 M234/M264 5 任务 ×3 重复：完整 3 步闭环成功 **15/15** 且恢复 15/15、45 步主活跃中位（obs+score，不含等待/点击/参考/清理）**≤25.575ms** = **strong（复现 1/100 active-step vs 8B screenshot-only）**；**15/15 且 25.575<中位<30.26ms** = **partial**；**<15/15 或 中位≥30.26ms** = **fail**；记录每 episode 成功/恢复/helper/cleaning、每 repeat（5 episodes/15 steps）活跃中位、总体 45 步中位、覆盖参考 45/45、比值；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；同 M264 5 个安全任务/白名单；3 次顺序重复；任何 episode 安全闸失败记录；每 episode 结束 esc_fast+close_dialogs 并验证恢复 15/15；若 not restored 立即中止；若 <15/15 或中位≥30.26ms 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（5 tasks × 3 repeats = 15 episodes；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~33-45s；无 live 标签）；
- 任务 repeat×3：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Interface Customization…`、`Settings→Options…`、`Raster→Raster Calculator…`；白名单同 M264；
- 每 episode 同 M264：
  1. `esc_fast` 清理 + focus；
  2. Step1：无 bridge UIA MenuItem-only 主观测 → `filter_mb` → M220 评分/安全闸/点击 → 等 0.75s → 主观测菜单打开 → 参考 targeted+bridge 覆盖（不计 active）；
  3. Step2：主观测池 M220 评分/安全闸/点击前参考覆盖 → 点击 → 等 2.5s → 新窗检测，`dialog_h = max 面积新窗`；helper 窗口单独记录；
  4. Step3：Button-only 窗口作用域主观测 → M220 评分 `取消` → 参考 M36 all-desc 覆盖（不计 active）→ 点击 → 等 1.0s → `dialog_closed = (真实 dialog_h not in wins_after3)`（helper 单列，不计入关闭判据，cleanup 关闭）；仅真实 dialog_h 仍在时 fallback；
  5. 清理/恢复：esc_fast + focus + new_wins 残留 close/log + `still_before/after_cleanup` 记录 + `restored = still_after empty and dd_end<=base_dd and ping_ok`；
  6. 记录 episode 完整 3 步成功/恢复/helper/清理；汇总每 repeat 5 episodes/15 steps median 与总体 45 steps 统计。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 **15/15** + 恢复 15/15 + 45 步活跃中位 **≤25.575ms** | **strong（复现 1/100 active-step vs 8B screenshot-only 2557.5ms）** |
| 完整 3 步 **15/15** + **25.575 < 中位 < 30.26ms** | **partial** |
| **<15/15 或 中位 ≥30.26ms 或恢复 <15/15** | **fail** |

- 0 采集、未重训 Florence；不外推其他任务/软件；活跃步口径不含固定等待/点击/参考/清理（task_seconds 含 2.5s settle 等，不作端到端实时性主张）；输入不对称 caveat 仍在；报告 ratio vs 2,557.5ms/83,953ms 与每 repeat 中位稳定性。

## 3. 边界

- 同 M264 5 个 QGIS 安全任务 ×3 重复；只重复已有 M264 协议（步观测/关闭判据不变），不改变策略/训练/live 标签；参考观测不计 active；n=15 episodes/45 steps 仍为单软件单机/精确可访问名，不外推通用 GUI；0 采集；不重训 Florence；不重复 Notepad close-tab。
