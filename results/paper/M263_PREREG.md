# M263 预注册：QGIS 3 步闭环 **step3 对话框 Button-only 观测** 降本（5 tasks × 3 步 = 15 活跃步）

> 日期：2026-12-17（今日训练预算 22.4/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：`M261` 无 bridge UIA MenuItem-only（step1/2）+ M36 对话框窗口作用域（step3）5/5 strong，15 步活跃中位 **30.26ms**（obs 29.13+score 1.45；step1/2 UIA 25.52；step3 中位 52.94ms）；相对 8B screenshot-only 2,557.5ms **84.52×**（未达 1/100；需 ≤**25.575ms**，差 1.18×）；相对 8B+candidate 教师 2,774.4×。当前剩余主要成本为 step3 `M36.all_qgis_candidates`（枚举窗口+全部控件类型）；本步把 step3 改为 **仅 wrap `dialog_h` + `descendants(control_type="Button")`**（取消按钮为 Button；仅记录按钮文本/矩形/enabled，不枚举其它控件），测是否能在 5/5 闭环成功不变下把整体活跃中位压到 ≤25.575ms（首次达到 1/100 vs screenshot-only）。
> `moves:` M5 成本单元：压缩 step3 对话框 `取消` 观测瓶颈（M261 中位 52.94ms），以 Button-only 窗口作用域查询尝试跨越 1/100 vs 8B screenshot-only 阈值，同时保持 5/5 安全 3 步闭环。
> `expected_delta:` 同 M234/M242/M259/M261 5 个安全任务 ×3 步：完整 3 步闭环成功 **5/5** 且 15 步主活跃中位（obs+score，不含等待/点击/参考/清理）**≤25.575ms** = **strong（meets 1/100 vs 8B screenshot-only 2557.5ms）**；**5/5 且 25.575<中位<30.26ms** = **partial**；**<5/5 或 中位≥30.26ms** = **fail**；参考观测（step1/2 targeted+bridge、step3 M36 all-desc；不计 active）检查 15/15 top1 一致/target 存在；记录每步 obs/score/active、wrap_ms/desc_ms、候选数、覆盖、恢复 5/5、0 错误点击；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；同 M234 5 个安全任务/白名单（只点菜单/菜单项后取消对话框）；若安全闸不通过则失败记录并清理；每 task 结束 esc_fast+close_dialogs 并验证恢复 5/5；任何恢复失败立即中止并记 blocker；若 <5/5 或中位≥30.26ms 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（5 tasks × 3 步；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~30-80s；无 live 标签）；
- 任务（同 M234/M242/M259/M261 安全集）：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Interface Customization…`、`Settings→Options…`、`Raster→Raster Calculator…`；白名单与 M242/M261 相同；
- **Step1/2 主观测**（同 M261）：仅 `qg.descendants(control_type="MenuItem")`（无 bridge、无其他 UIA 类型）；`obs_ms=uia_ms`；
- **Step3 主观测**（本步改动）：对话框打开后，用 `win32gui.GetWindowText(dialog_h)` 取标题 + `M36.wrap_hwnd(dialog_h)` + `w.descendants(control_type="Button")` 仅枚举 Button；候选字段同 M36（text/rect/cls/control_type/enabled/win_title/win_handle）；记录 `wrap_ms`、`desc_ms`、`obs_ms`、候选数；`取消` 按钮应为唯一/主要 Button；
- 每 task：
  1. `esc_fast` 清理（3×Esc + close_dialogs + targeted 观测确认 baseline dd）+ focus main；
  2. **Step1**：主观测 → `filter_mb` → M220 评分 `Click the '<menu>' menuitem` → 安全闸 → 点击 → 等 0.75s → 主观测（菜单打开）；参考 targeted+bridge 观测不计 active 检查覆盖；
  3. **Step2**：主观测池 M220 评分 `Click the '<item>' menuitem` → 安全闸 → 点击前参考观测检查覆盖 → 点击 → 等 2.5s → 检测新窗，取最大面积 dialog_h；
  4. **Step3**：主观测 Button-only → M220 评分 `Click the '取消' button` → 点击前参考 M36 all-desc 观测（不计 active）检查 step3 top1/取消覆盖 → 点击 → 等 1.0s → 验证新窗消失；失败 fallback close_hwnd+close_dialogs；
  5. 清理/恢复：esc_fast + focus + visible_windows 检查 + ping_ok + targeted 观测 `dd_end<=base_dd`；`restored` 必须为真，否则中止；
  6. 记录每步 `obs_ms/score_ms/active_ms`（active=obs+score，不含等待/点击/参考/清理）、候选数、参考覆盖；完整成功 = 全 3 步成功且 restored。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 5/5 + 15 步活跃中位 **≤25.575ms**（恢复 5/5） | **strong（meets 1/100 vs 8B screenshot-only 2557.5ms）** |
| 完整 3 步 5/5 + **25.575ms < 中位 < 30.26ms**（恢复 5/5） | **partial** |
| 完整 3 步 <5/5 或 中位 ≥30.26ms 或恢复 <5/5 | **fail** |

- 0 采集、未重训 Florence；不外推其他任务/软件；报告 ratio vs 2,557.5ms/83,953ms 与 vs M242 245.25ms/M259 90.99ms/M261 30.26ms；如仍 >25.575ms 如实记录剩余差距。

## 3. 边界

- 同 M234/M259/M261 5 个 QGIS 安全任务；只把 step3 从 M36 全控件窗口作用域改为 Button-only 窗口作用域；step1/2 保持 M261 无 bridge UIA MenuItem-only；参考观测仅覆盖校验、不计 active；不改变策略/训练/live 标签；0 采集；不重训 Florence；不重复 Notepad close-tab。
