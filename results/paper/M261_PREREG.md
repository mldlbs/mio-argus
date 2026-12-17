# M261 预注册：QGIS 3 步闭环 **无 bridge、仅 UIA MenuItem** 观测降本（5 tasks × 3 步 = 15 活跃步）

> 日期：2026-12-17（今日训练预算 21.8/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.7 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：`M259` MenuItem-only UIA + bridge 观测 5/5 strong，15 步活跃中位 **90.99ms**（obs 88.19 + score 2.05；bridge 62.91 + UIA 27.0）；相对 8B screenshot-only 2,557.5ms **28.11×**（仍未达 1/100；需 ≤25.6ms），相对 8B+candidate 教师 922.7×。当前剩余瓶颈是每次观测的 **bridge structure 调用中位 62.91ms**。本步测 **去掉 bridge structure 调用**、step1/2 仅用 UIA `MenuItem` descendants；若候选覆盖与闭环成功保持，活跃中位预期 ~30ms，向 1/100 逼近并明确剩余差距。
> `moves:` M5 成本单元：移除 step1/2 观测中的 bridge structure 调用（M259 剩余瓶颈 62.91ms），测 UIA MenuItem-only 单独能否维持 5/5 安全 3 步闭环与目标候选覆盖。
> `expected_delta:` 同 M234/M259 5 个安全任务 ×3 步：完整 3 步闭环成功 **5/5** 且 15 步主活跃中位（obs+score，不含等待/点击/参考/清理）**≤50ms** = **strong**；**5/5 且 50<中位<90.99ms** = **partial**；**<5/5 或 中位≥90.99ms** = **fail**；参考 targeted+bridge 观测（不计 active）检查 10/10 top1/target 覆盖；记录每步 obs/score/active、uia_ms、候选数、参考覆盖、恢复 5/5、0 错误点击；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；同 M234 5 个安全任务/白名单（只点菜单/菜单项后取消对话框）；若安全闸不通过则失败记录并清理；每 task 结束 esc_fast+close_dialogs 并验证恢复 5/5；任何恢复失败立即中止并记 blocker；若 <5/5 或中位≥90.99ms 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（5 tasks × 3 步；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~30-80s；无 live 标签）；
- 任务（同 M234/M242/M259 安全集）：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Interface Customization…`、`Settings→Options…`、`Raster→Raster Calculator…`；白名单与 M242/M259 相同；
- 主观测 `fast_obs_menu(qg)`：仅 `qg.descendants(control_type="MenuItem")`（**无 bridge structure 调用、无其他 UIA 类型**）；记录 `uia_ms`、`bridge_ms=0`、总 `obs_ms`、候选数；
- 每 task：
  1. `esc_fast` 清理（3×Esc + close_dialogs + targeted 观测确认 baseline dd）+ focus main；
  2. **Step1**：主观测 `fast_obs_menu` → `filter_mb`（y中心<60）→ M220 评分 `Click the '<menu>' menuitem` → top1/安全闸（白名单、enabled、屏内）→ 点击；等待 0.75s；主观测 `fast_obs_menu`；参考 targeted+bridge 观测（不计 active）检查 step1 top1 与目标覆盖；
  3. **Step2**：M220 在主观测池评分 `Click the '<item>' menuitem` → 安全闸（item 白名单且 y>45、屏内）→ 点击；点击前参考 targeted+bridge 观测检查 item 目标/top1 覆盖；点击后等待 **2.5s**，检测新窗口，取最大面积为 dialog_h；
  4. **Step3**（不变）：`M36.all_qgis_candidates(pid, only_hwnds={dialog_h})` → M220 评分 `Click the '取消' button` → 点击；等待 1.0s；验证对话框关闭；失败 fallback close_hwnd+close_dialogs；
  5. 清理/恢复：esc_fast + focus + visible_windows 检查 + ping_ok + targeted 观测 `dd_end<=base_dd`；`restored` 必须为真，否则中止；
  6. 记录每步 `obs_ms/score_ms/active_ms`（active=obs+score，不含等待/点击/参考/清理）、`uia_ms`、候选数、参考覆盖；完整成功 = 同 M242 全 3 步成功且 restored。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 5/5 + 15 步活跃中位 **≤50ms**（恢复 5/5） | **strong** |
| 完整 3 步 5/5 + **50ms < 中位 < 90.99ms**（恢复 5/5） | **partial** |
| 完整 3 步 <5/5 或 中位 ≥90.99ms 或恢复 <5/5 | **fail** |

- 0 采集、未重训 Florence；不外推其他任务/软件；若强/部分结果，报告 ratio vs 2,557.5ms/83,953ms 与 vs M242 245.25ms/M259 90.99ms；若仍 >25.6ms（未达 1/100）如实记录剩余差距。

## 3. 边界

- 同 M234/M259 5 个 QGIS 安全任务；只移除 bridge structure 调用，不改变策略/训练/live 标签；参考 targeted+bridge 观测仅覆盖校验、不计 active；无候选时该步失败；0 采集；不重训 Florence；不重复 Notepad close-tab。
