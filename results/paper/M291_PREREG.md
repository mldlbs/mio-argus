# M291 预注册：fresh QGIS 两步动作顺序可逆序列 **3× 重复（18 trials / 72 步）** 稳定性验证

> 日期：2026-12-18（今日训练预算 9.1/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6-1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M289` 在 fresh QGIS 上对 3 个 checkable actions 的 3 个 pair 做两步顺序序列 `[A,A,B,B]` ×2=6 trials（24 步）：6/6 strong、24/24 步 checked 轨迹命中、restored 6/6、recovery 0、final symdiff 0、final pd 0–0.0547、trial_seconds 8.22–8.34。本步将每 pair 重复 6 次（3 pairs ×6 = **18 trials/72 步**，单次 M220 重训）检验顺序状态控制的稳定性；协议/动作/判据验证方式同 M289。
> `moves:` M5 状态控制序列稳健性：3× 重复 M289 顺序可逆序列协议（18 trials/72 steps），验证跨重复的 checked 逐 step 翻转/恢复与最终基线恢复稳定性。
> `expected_delta:` 18 trials：每 trial 4 步 `[A,A,B,B]`；完整成功 = 4 步均正确选中/安全/点击 + checked 每步命中预期 + 最终 baseline checked 恢复 + ping + 未用 recovery；**18/18 = strong、17/18 = partial、≤16/18 = fail**；restored 必须 18/18；记录每 trial/step checked 轨迹、top1/rect、pixel/symdiff、recovery、按 pair 成功数与 trial_seconds；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 3 个 checkable actions；每 trial 最终 checked 必须回基线，恢复失败立即中止；若 <17/18 或 restored<18 记 fail/blocker（不重复同配置 3 次）；不重训 Florence；不重复中断/Notepad close-tab。

## 1. 协议（3 pairs ×6 =18 trials / 72 步；fresh QGIS pid 10408）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~35-55s；无 live 标签）；
- 序列（每 trial `[A,A,B,B]`，共4步）：
  1. `["Show Map Tips","Show Map Tips","Show Unplaced Labels","Show Unplaced Labels"]`；
  2. `["Show Unplaced Labels","Show Unplaced Labels","Filter Browser","Filter Browser"]`；
  3. `["Show Map Tips","Show Map Tips","Filter Browser","Filter Browser"]`；
  每个 ×6 trials；
- 每 trial 同 M289：
  1. Esc/focus；记录 uniq actions bridge checked 基线；M244 UIA-only 候选池/截图；
  2. 每步 `M244.capture_uia(qg)` → `M245.score_click_action`（M220 精确/安全/点击）→ 等 1.0s → bridge `checked_of(action)` 验证 `got == expected(not before)` → 记录 top1/rect/类型/checked/pixel diff；若失败 break；
  3. 最终核对 baseline checked 全部恢复 + ping_ok + pixel/symdiff；recovery 最多 1 click/action 仅兜底不计成功；
  4. 完整成功 = 4 步全过且 restored 且未用 recovery；restored=False 立即中止后续；
  5. 记录 18 trials 汇总/按 seq 6 each 成功数/checked 轨迹。

## 2. 判据（锁定）

| 18 trials 完整顺序可逆序列 | 判定 |
|---|---|
| **18/18**（72/72 步 + restored 18/18，未用 recovery） | **strong** |
| **17/18**（restored 18/18） | **partial** |
| **≤16/18 或 restored <18/18** | **fail（或 restore 失败 blocker）** |

- 0 采集、未重训 Florence；不外推其他 actions/软件；fresh QGIS pid10408；UIA-only 候选池 + bridge checked 验证；像素/symdiff 仅记录不主张严格归零；固定 1.0s waits；0 采集、不重训 Florence。

## 3. 边界

- 同 M289 3 个 checkable actions 的 3 pairs `[A,A,B,B]` ×6 在 fresh QGIS；只翻转/恢复安全 UI 状态，不改项目数据/不保存；0 采集；不重训 Florence；不重复已停止的中断路线。
