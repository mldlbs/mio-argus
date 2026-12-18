# M299 预注册：`Temporal Controller` 纳入 fresh QGIS 事件轮询两步可逆序列（2 pairs ×3 =6 trials / 24 步）

> 日期：2026-12-18（今日训练预算 11.2/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M295/M297` 事件轮询两步可逆序列（MapTips/Unplaced/Filter）6/6、18/18 strong（trial_seconds 中位 4.29/3.85s）；`M244` 曾单动作验证 `Temporal Controller` 5/5，但 fresh QGIS 事件轮询序列尚未纳入该动作。本步在 fresh QGIS pid 10408 上测 2 个 pair：`Temporal Controller → Show Map Tips` 与 `Temporal Controller → Show Unplaced Labels`（每 trial `[A,A,B,B]`，4 步；事件轮询 checked 100ms cap2s；UIA-only M244 池 + M220 策略 + baseline 恢复），每 pair ×3 = **6 trials/24 步**；检验 Temporal Controller 与其它 checkable action 的顺序组合及面板状态恢复。
> `moves:` M5 状态控制泛化：把 `Temporal Controller` 纳入 fresh QGIS 事件轮询两步序列，验证与 MapTips/Unplaced 的顺序组合翻转/恢复及面板/状态基线恢复。
> `expected_delta:` 2 pairs×3=6 trials：每 trial 4 步正确选中/安全/点击 + checked 每步命中预期（含 Temporal checked 翻转/恢复）+ 最终 baseline checked 全恢复 + ping + 未用 recovery；**6/6 = strong、5/6 = partial、≤4/6 = fail**；restored 必须 6/6；记录每步 checked 轨迹、top1/rect、wait_ms、trial_seconds、final pd/symdiff；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 actions（Temporal Controller / Show Map Tips / Show Unplaced Labels）；每步轮询 checked 100ms cap2s；每 trial 最终 checked 必须回基线，恢复失败立即中止；若 <5/6 或 restored<6 记 fail/blocker（不重复同配置 3 次）；不重训 Florence；不重复已停止的中断路线。

## 1. 协议（2 pairs ×3 =6 trials/24 步；fresh QGIS pid 10408）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~30-55s；无 live 标签）；
- 序列（每 trial `[A,A,B,B]`，4 步）：
  1. `["Temporal Controller","Temporal Controller","Show Map Tips","Show Map Tips"]`；
  2. `["Temporal Controller","Temporal Controller","Show Unplaced Labels","Show Unplaced Labels"]`；
  每 pair ×3 trials；
- 每 trial 同 M295：Esc/focus；uniq actions bridge checked 基线（含 Temporal Controller）；M244 UIA-only 池/截图；每步 `M245.score_click_action`（M220 精确/安全/点击）→ 100ms 轮询 `checked_of` cap2s 直到 expected（记录 wait_ms）→ 记录轨迹；recovery 仅兜底 max1/action 不计成功；最终 baseline checked 全恢复 + ping + final pd/symdiff；restored=False 立即中止。

## 2. 判据（锁定）

| 6 trials 完整两步可逆序列 | 判定 |
|---|---|
| **6/6**（24/24 步 + restored 6/6，未用 recovery） | **strong** |
| **5/6**（restored 6/6） | **partial** |
| **≤4/6 或 restored <6/6** | **fail（或 restore 失败 blocker）** |

- 0 采集、未重训 Florence；不外推其他 actions/软件；fresh QGIS pid10408/base_pool238/dd0；UIA-only 候选池 + bridge checked 主验证；wait/trial_seconds 仅诊断/延迟记录；像素/symdiff 仅记录不主张严格归零；0 采集、不重训 Florence。

## 3. 边界

- `Temporal Controller`/`Show Map Tips`/`Show Unplaced Labels` 2 pairs `[A,A,B,B]` ×3 在 fresh QGIS；只翻转/恢复安全 UI 状态（含打开/关闭 Temporal Controller 面板），不改项目数据/不保存；0 采集；不重训 Florence；不重复已停止的中断路线。
