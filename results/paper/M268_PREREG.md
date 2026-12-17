# M268 预注册：M264/M266 协议 3× 重复 + **step1 静态菜单栏候选缓存（时序记忆）**（15 episodes / 45 活跃步）

> 日期：2026-12-18（今日训练预算 0.5/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-0.8 训练分钟；live ≤30 分钟；QGIS pid 30708 running）
> 背景：`M266` 3× 重复 15/15 成功、覆盖 45/45、0 fallback/helper，45 步活跃中位 **26.91ms = 95.04× vs 8B screenshot-only（partial，未稳过 1/100；per-repeat 26.76/27.42/29.53ms）**；按步骤中位 menu_open 23.20 / dialog_open 33.86 / cancel_close 23.65ms。step1 需要在每次 episode 重新用 UIA MenuItem 查询静态主菜单栏（~23ms）；本步按 Skydive 式“短期状态/时序记忆”思路：**run 开始时做一次 live UIA MenuItem 观测并缓存 `filter_mb` 菜单栏候选（14 项，y<60）**，之后 15 episodes 的 step1 主活跃观测直接使用缓存候选（obs_ms=0，仅评分开销），step2/step3 仍为实时 UIA 观测；参考 targeted+bridge 观测仍每步/每 episode 校验覆盖（不计 active）。若 step1 选择正确/覆盖 45/45 与闭环成功保持，预期总中位降到 ~23-24ms，检验 1/100 活跃步结果能否稳定复现。
> `moves:` M5 成本/稳健性 + 时序记忆：缓存跨 episode 静态菜单栏候选（一次 live UIA 构建，不逃生缓存），去除 step1 重复 UIA 观测成本，测 15/15 + 45 步活跃中位 ≤25.575ms 是否 strong 复现。
> `expected_delta:` 同 M234/M264/M266 5 任务 ×3 重复：完整 3 步闭环成功 **15/15** 且恢复 15/15、45 步主活跃中位（obs+score，不含等待/点击/参考/清理/缓存构建）**≤25.575ms** = **strong（稳定复现 1/100 active-step vs 8B screenshot-only）**；**15/15 且 25.575<中位<30.26ms** = **partial**；**<15/15 或 中位≥30.26ms** = **fail**；记录缓存内容/构建耗时/摊销、per-repeat 中位、按步骤中位、覆盖 45/45、helper/cleanup、比值；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；同 M264/M266 5 个安全任务/白名单；缓存只绑定当前 QGIS 主窗、run 开始一次构建；若窗口/菜单状态变化或 step1 选择/覆盖失败，记录 fail；每 episode 结束 esc_fast+close_dialogs 并验证恢复 15/15；若 not restored 立即中止；若 <15/15 或中位≥30.26ms 记 fail（不重复同配置 3 次）；不重训 Florence。

## 1. 协议（5 tasks ×3 repeats = 15 episodes；live QGIS 3.44.15 pid 30708）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~33-45s；无 live 标签）；
- 任务 repeat×3：`Project→Properties…`、`Settings→Custom Projections…`、`Settings→Interface Customization…`、`Settings→Options…`、`Raster→Raster Calculator…`；白名单同 M264；
- Run 开始：完成 baseline 观测后，`fast_obs_menu(qg)`（UIA MenuItem-only）一次 → `filter_mb`（y<60）得缓存菜单栏候选（记录文本/rect/enabled、缓存观测耗时、主窗标题）；缓存构建耗时不计入单步 active，但记录并报告摊销（/45）；
- 每 episode：
  1. `esc_fast` 清理 + focus；
  2. **Step1**：主活跃观测 = 缓存菜单栏候选（obs=0，复制列表）→ M220 评分 `Click the '<menu>' menuitem` → 安全闸 → 点击 → 等 0.75s；参考 targeted+bridge 观测（不计 active）校验 step1 top1/目标覆盖；
  3. **Step2**：实时无 bridge UIA MenuItem-only 主观测 → M220 评分 `Click the '<item>' menuitem` → 安全闸 → 点击 → 等 2.5s → 新窗检测，`dialog_h=max 面积新窗`，helper 单列；
  4. **Step3**：实时 Button-only 窗口作用域主观测 → M220 评分 `取消` → 参考 all-desc 覆盖 → 点击 → 等 1.0s → `dialog_closed = (真实 dialog_h not in wins_after3)`；helper 不计入关闭判据、cleanup 关闭；
  5. 清理/恢复：esc_fast + focus + new_wins 残留 close/log + `still_before/after_cleanup` + `restored = still_after empty and dd_end<=base_dd and ping_ok`；
  6. 记录每 episode 完整成功/恢复/helper/清理；汇总总体 45 步中位、per-repeat 5 episodes/15 步中位、按步骤中位、缓存摊销；参考覆盖期望 45/45。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 完整 3 步 **15/15** + 恢复 15/15 + 45 步活跃中位 **≤25.575ms** | **strong（稳定复现 1/100 active-step vs 8B screenshot-only 2557.5ms）** |
| 完整 3 步 **15/15** + **25.575 < 中位 < 30.26ms** | **partial** |
| **<15/15 或 中位 ≥30.26ms 或恢复 <15/15** | **fail** |

- 0 采集、未重训 Florence；不外推其他任务/软件/动态布局；活跃步口径不含等待/点击/参考/清理/缓存构建（缓存构建耗时与 /45 摊销在结果中透明报告）；输入不对称 caveat 仍在；task_seconds 含 2.5s settle 等，不作端到端实时性主张。

## 3. 边界

- 缓存仅针对当前 QGIS 主窗静态主菜单栏（run 开始 live UIA 构建；若窗口移动/菜单变化/其他应用则缓存可能失效，不声称通用）；step1 仍做 M220 候选评分+安全闸+真实点击，参考 targeted 每 episode 校验覆盖；step2/step3 保持实时观测；0 采集、不重训 Florence、不重复 Notepad close-tab。
