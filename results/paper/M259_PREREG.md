# M259 预注册：QGIS 3 步闭环 **MenuItem-only UIA + bridge** 观测降本（5 tasks × 3 步 = 15 活跃步）

> 日期：2026-12-17（今日训练预算 21.1/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-0.8 训练分钟；live ≤30 分钟）
> 背景：`M242` 优化观测接入 live 3 步闭环 5/5 strong，但 15 步活跃中位 **245.25ms**（观测 244.20、评分 1.68；step1 245.25、step2 297.34、step3 52.57）仅较 8B screenshot-only 2,557.5ms 快 **10.43×**（未达 1/100）；瓶颈是 step1/2 主窗观测（`fast_obs(qg,'targeted')` 查询 6 类 UIA 控件 + bridge structure）。本步把 step1/2 观测改为 **bridge structure + 仅 `MenuItem` UIA**（菜单/菜单项任务只需 MenuItem；step3 对话框 `取消` 继续用 M242 的窗口作用域观测），检验候选覆盖与闭环成功不变时活跃延迟是否下降。
> `moves:` M5 成本单元：降低真实 GUI 单步活跃延迟（观测主导 ~244ms）；用更窄 UIA control_type 查询（仅 MenuItem）取代 6 类查询，保持 M234 5 个安全任务 3 步闭环 strong。
> `expected_delta:` 同 `M242` 5 个安全任务各 3 步 = 15 活跃步：完整 3 步闭环成功 **5/5** 且主观测 15 步活跃中位（obs+score，不含固定等待/点击）**≤150ms** = **strong**；**5/5 且 150<中位<245.25ms** = **partial**；**<5/5 或 中位≥245.25ms** = **fail**；记录每步 obs/score/active、bridge_ms/uia_ms 分解、候选池目标覆盖 vs M241 targeted 参考（不参与评分）、step3 对话框窗口作用域耗时、恢复 5/5、0 错误点击；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；同 M234 5 个安全任务/白名单（只点菜单项后取消对话框）；若选择/安全闸不通过则失败记录并走清理；每 task 结束 esc_fast+close_dialogs 并验证恢复；任何恢复失败立即中止并记 blocker；若 <5/5 或中位≥245.25ms 记 fail/边界（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（5 tasks × 3 步；live QGIS 3.44.15）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~30-80s；无 live 标签）；
- 任务（同 M242/M234 安全集）：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Interface Customization…`、`Settings→Options…`、`Raster→Raster Calculator…`；白名单 MENU_WHITELIST / ITEM_WHITELIST 与 M242 相同；
- 主观测 `fast_obs_menu(qg)`：`bridge_struct()`（M241）+ UIA `qg.descendants(control_type="MenuItem")`；分别计时 `bridge_ms`、`uia_ms`、总 `obs_ms`；dedupe [2560,1440]；记录候选数；
- 每 task：
  1. `esc_fast`（3×Esc + close_dialogs + targeted 观测确认 dropdown 基线）+ focus main；记录 baseline dd；
  2. **Step1**：主观测 `fast_obs_menu` → `filter_mb`（屏幕中心 y<60）→ M220 评分 `Click the '<menu>' menuitem` → top1/安全闸（白名单菜单、enabled、屏内）→ 点击；等待 0.75s；主观测 `fast_obs_menu`（菜单打开后池）→ `dd_open>dd0` 验证菜单打开；在点击菜单前额外做一次 **参考观测** `M41.fast_obs(qg,'targeted')`（不参与评分/active_ms）记录参考 menubar top1 与主观测目标覆盖（用于覆盖校验）；
  3. **Step2**：主观测 after-menu-open 池 → M220 评分 `Click the '<item>' menuitem` → top1/安全闸（item 白名单且 y>45、屏内）→ 点击；点击前额外参考观测 targeted 记录 item 目标是否在主池/参考 top1（菜单保持打开；纯观测不点击）；点击后等待 **2.5s**；枚举新窗口，若新窗口出现取最大面积为 dialog_h；记录 dialog_opened；
  4. **Step3**（不变，M242）：`M36.all_qgis_candidates(pid, only_hwnds={dialog_h})` → M220 评分 `Click the '取消' button` → 点击；等待 1.0s；验证新窗口全部消失（`dialog_closed_by_cancel`）；失败则 `close_hwnd` + `close_dialogs` 并标 fallback；
  5. 清理/恢复：`esc_fast` + focus + visible_windows 检查新窗仍存则关闭 + ping_ok + targeted 观测 `dd_end<=base_dd`；`restored` 必须为真，否则中止；
  6. 记录每步 `obs_ms/score_ms/active_ms`（active=obs+score，不含等待/点击/参考观测/cleanup），以及 `bridge_ms/uia_ms`；任务完整成功 = 同 M242 全 3 步成功且 restored。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 5/5 + 15 步主活跃中位 **≤150ms**（且恢复 5/5） | **strong** |
| 完整 3 步 5/5 + **150ms < 中位 < 245.25ms**（且恢复 5/5） | **partial** |
| 完整 3 步 <5/5 或 中位 ≥245.25ms 或恢复 <5/5 | **fail** |

- 0 采集、未重训 Florence；不外推其他任务/软件；若强结果，报告 ratio vs 8B screenshot-only 2557.5ms 与 vs 8B+candidate teacher 83953ms（并保持 M242 245.25ms 历史口径）。

## 3. 边界

- 同 M234/M242 5 个 QGIS 安全任务（打开菜单→打开对话框→取消）；只优化观测类型集合（MenuItem-only step1/2），不改变策略/训练/候选语义；参考 targeted 观测只用于覆盖校验、不计入 active；若主池缺失目标导致失败将如实报告；0 采集；不重训 Florence。
