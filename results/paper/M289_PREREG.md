# M289 预注册：fresh QGIS 上 **两步动作顺序可逆序列（A,A,B,B）**（3 pairs ×2 =6 trials）

> 日期：2026-12-18（今日训练预算 8.5/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6-1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M287` 在 fresh QGIS 上复测 M245 三个 checkable actions ×2 = 6/6 strong（单动作翻转+恢复）；`M246` 旧 4 步双 toggle 序列 5/6 strong（restore 6/6）。本步在 fresh QGIS pid 10408 上测 **两步动作顺序可逆序列**：每个 trial 序列 `[A, A, B, B]`（先 A 翻转→A 恢复→B 翻转→B 恢复；共 4 步，UIA-only 候选池 + M220 策略 + bridge checked 每步验证）；3 个 pair：`Map Tips→Show Unplaced Labels`、`Show Unplaced Labels→Filter Browser`、`Map Tips→Filter Browser`，每个 ×2 = **6 trials**；任何恢复失败/基线未还原立即中止。
> `moves:` M5 状态控制序列稳健性：将 M287 单动作可逆扩展到同一 episode 两动作顺序（A 翻转恢复 → B 翻转恢复），检验 fresh QGIS 上跨动作顺序状态隔离/记忆与恢复。
> `expected_delta:` 6 trials：每 trial 完整成功 = 4 步均正确选中/安全/点击 + bridge checked 按预期翻转/恢复（A 两次、B 两次）+ 最终 baseline checked 恢复 + ping + 未使用 recovery click（max 1 recovery/action 不允许进成功）；**6/6 = strong、5/6 = partial、≤4/6 = fail**；若 restored=False 中止并按 fail/blocker；记录每 trial/每步 checked before→expected→got、top1/rect、pixel diff/symdiff、recovery、清理；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 3 个 checkable actions；每 trial 最终 checked 必须回基线，恢复失败立即中止（不残留状态改变）；若 <5/6 或 restore 失败记 fail/blocker（不重复同配置 3 次）；不重训 Florence；不重复中断/Notepad close-tab。

## 1. 协议（3 pairs ×2 =6；fresh QGIS pid 10408）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~40-65s；无 live 标签）；
- 序列（每 trial `[A,A,B,B]`，共4步）：
  1. `Map Tips → Unplaced`: `["Show Map Tips","Show Map Tips","Show Unplaced Labels","Show Unplaced Labels"]`；
  2. `Unplaced → Filter`: `["Show Unplaced Labels","Show Unplaced Labels","Filter Browser","Filter Browser"]`；
  3. `Map Tips → Filter`: `["Show Map Tips","Show Map Tips","Filter Browser","Filter Browser"]`；
- 每个 ×2 trials；每 trial 同 M246 协议：
  1. Esc/focus；记录 uniq actions 的 bridge checked 基线；M244 UIA-only 候选池存快照/截图；
  2. 每步：`M244.capture_uia(qg)` → `M245.score_click_action`（M220 精确/安全/点击）→ 等待 1.0s → bridge `checked_of(action)` 验证 `got == expected(not before)` → 记录 top1/rect/类型、checked before/expected/got、pixel diff；若 step 失败 break；
  3. 恢复兜底：若最终 state 与 baseline 不一致，按最多 1 次 recovery click/action 尝试恢复并记录 `recovery_used=True`（不计成功）；最终验证 baseline checked 全恢复 + ping_ok + pixel/symdiff；
  4. 完整成功 = 4 步全成功且 restored 且未用 recovery；任何 trial restored=False 立即中止后续；
  5. 记录 6 trials 汇总/按 seq 成功数。

## 2. 判据（锁定）

| 6 trials 完整顺序可逆序列 | 判定 |
|---|---|
| **6/6**（4 步全过 + 最终 checked 回基线 + ping；未用 recovery；restored 6/6） | **strong** |
| **5/6**（restored 6/6） | **partial** |
| **≤4/6 或 restored <6/6** | **fail（或 restore 失败 blocker）** |

- 0 采集、未重训 Florence；不外推其他 actions/软件；fresh QGIS pid 10408/base_pool238/dd0；UIA-only 候选池 + bridge checked 验证；像素/symdiff 仅记录不主张严格归零；0 采集、不重训 Florence。

## 3. 边界

- 3 个 checkable actions 的 3 pairs `[A,A,B,B]` ×2 在 fresh QGIS 上；每 trial 4 步两动作顺序；只翻转/恢复安全 UI 状态，不改项目数据/不保存；0 采集；不重训 Florence；不重复已停止的中断路线。
