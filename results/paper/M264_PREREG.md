# M264 预注册：QGIS 3 步闭环 step3 **对话框 Button-only 观测 + 修正关闭判据** 复测（5 tasks × 3 步 = 15 活跃步）

> 日期：2026-12-17（今日训练预算 23.0/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：`M263` step3 Button-only 观测活跃中位 **22.56ms（113.4× vs 8B screenshot-only，达 1/100 阈值 ≤25.575ms；3,721× vs candidate teacher；覆盖 15/15）**，但按预注册 **4/5 fail**：task5 Raster 的 Step3 top1 `取消` 选中/点击正确，`new_wins` 同时含真实 `Raster Calculator` 对话框与空标题 `FlutterMultiWindow` 瞬态 helper，`dialog_closed = all(new_wins 消失)` 被 helper 误判 False 触发 fallback（随后 restored=True）。本步修正关闭判据：`dialog_closed = 所选真实 dialog_h 不在 wins_after3`；瞬态 helper 窗口单独记录、不计入对话框关闭判据、在 cleanup 关闭；其余 step1/2/step3 观测与安全协议同 M261/M263。
> `moves:` M5 成本/可靠性闭环：修正 M263 的 helper-window 关闭判据（不改变观测/策略），复测 5/5 完整闭环与活跃中位是否保持 ≤25.575ms（即 1/100 vs 8B screenshot-only）。
> `expected_delta:` 同 M234/M263 5 个安全任务 ×3 步：完整 3 步闭环成功 **5/5** 且 15 步主活跃中位（obs+score，不含等待/点击/参考/清理）**≤25.575ms** = **strong（meets 1/100 vs 8B screenshot-only 2557.5ms）**；**5/5 且 25.575<中位<30.26ms** = **partial**；**<5/5 或 中位≥30.26ms** = **fail**；参考观测（step1/2 targeted+bridge、step3 M36 all-desc；不计 active）检查 15/15 top1 一致/target 存在；记录 helper 窗口、关闭判据/dialog_h、still_before/after_cleanup、恢复 5/5、0 错误点击；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；同 M234 5 个安全任务/白名单（只点菜单/菜单项后取消对话框）；若安全闸不通过则失败记录并清理；每 task 结束 esc_fast+close_dialogs 并验证恢复 5/5；任何恢复失败立即中止并记 blocker；若 <5/5 或中位≥30.26ms 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（5 tasks × 3 步；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；无 live 标签）；
- 任务（同 M234/M261/M263 安全集）：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Interface Customization…`、`Settings→Options…`、`Raster→Raster Calculator…`；白名单同前；
- **Step1/2 主观测**：无 bridge、仅 UIA MenuItem（同 M261）；
- **Step3 主观测**：Button-only 窗口作用域（`win32gui.GetWindowText(dialog_h)` + `M36.wrap_hwnd(dialog_h)` + `descendants(control_type="Button")`；同 M263）；
- 每 task：
  1. `esc_fast` 清理 + focus；
  2. **Step1**：主观测 → `filter_mb` → M220 评分/安全闸/点击 → 等 0.75s → 主观测菜单打开 → 参考观测覆盖检查（不计 active）；
  3. **Step2**：主观测池 M220 评分/安全闸/点击前参考覆盖 → 点击 → 等 2.5s → 检测新窗，`dialog_h = max 面积新窗`；记录同批其它 `helper_new_windows`；
  4. **Step3**：Button-only 主观测 → M220 评分 `取消` → 参考 M36 all-desc 观测覆盖（不计 active）→ 点击 → 等 1.0s → 取 visible windows；**修正判据：`dialog_closed = (dialog_h not in wins_after3)`**；同时记录 `other_new_windows_still_visible_after_click`（如 helper 仍可见）；仅当真实 dialog_h 仍在时 fallback（close_hwnd + close_dialogs）；
  5. 清理/恢复：esc_fast + focus + 检查 new_wins 残留；仍存则 close_hwnd+close_dialogs 并复检；记录 `still_before_cleanup`/`still_after_cleanup`；`restored = still_after empty and dd_end<=base_dd and ping_ok`；若 not restored 中止；
  6. 记录每步 `obs_ms/score_ms/active_ms`、候选数、参考覆盖、helper 窗口、清理情况；完整成功 = 全 3 步成功且 restored。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 5/5 + 15 步活跃中位 **≤25.575ms**（恢复 5/5） | **strong（meets 1/100 vs 8B screenshot-only 2557.5ms）** |
| 完整 3 步 5/5 + **25.575ms < 中位 < 30.26ms**（恢复 5/5） | **partial** |
| 完整 3 步 <5/5 或 中位 ≥30.26ms 或恢复 <5/5 | **fail** |

- 0 采集、未重训 Florence；不外推其他任务/软件；报告 ratio vs 2,557.5ms/83,953ms 与 vs M242 245.25ms/M259 90.99ms/M261 30.26ms/M263 22.56ms；如仍 >25.575ms 如实记录。

## 3. 边界

- 同 M234/M261/M263 5 个 QGIS 安全任务；只修正 helper 窗口关闭判据（不改变观测/策略/训练/live 标签）；helper 窗口为瞬态空标题/非主对话框（如 `FlutterMultiWindow`），记录并在 cleanup 关闭；参考观测不计 active；0 采集；不重训 Florence；不重复 Notepad close-tab。
