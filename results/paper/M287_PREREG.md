# M287 预注册：fresh QGIS 上 **3 个 checkable actions 可逆 toggle 复测**（6 trials；状态翻转/恢复）

> 日期：2026-12-18（今日训练预算 7.8/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.6-1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/base_dd 0）
> 背景：`M245` 在 QGIS 上 3 个 checkable action（Show Map Tips / Show Unplaced Labels / Filter Browser）×2 =6/6 strong（UIA-only 候选池 M244 + bridge checked 状态验证翻转/恢复）；中断路线 M281/M283/M285 连续 3 次失败已停。本步在 **fresh QGIS pid 10408**（重启后 base_pool 238/dd0）复测同一 M245 协议：每 trial UIA-only 观测 → M220 策略评分 `Click the '<action>' button` → 安全闸/点击 → bridge `checked` 状态翻转验证（False↔True）→ 再评分/点击同 action 恢复 → bridge checked 回基线/像素/symdiff 检查；6 trials；验证状态控制在新会话/重启后的可复现性。
> `moves:` M5 可逆状态控制稳健性：在 fresh QGIS 会话上复测 M245 三 checkable actions ×2，验证 UIA-only 策略点击翻转 checked 状态并二次点击恢复（6/6 strong 或 5/6 partial）。
> `expected_delta:` 3 actions ×2 trials = **6 trials**：每次完整成功 = 首击正确/安全/点击 + checked 状态翻转（base≠after）+ 次击正确/安全/点击 + checked 恢复 base（restored=True）+ ping ok；**6/6 = strong、5/6 = partial、≤4/6 = fail**；若某 trial restored=False 中止并按 fail/blocker 记录；记录每 trial action、base/after/restored checked、top1/rect/类型、pixel diff/symdiff、清理；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 3 个 checkable actions；每 trial 必须第二次点击恢复 checked 基线，失败立即中止（不残留状态改变）；若 <5/6 或 restore 失败记 fail/blocker（不重复同配置 3 次）；不重训 Florence；不重复中断/Notepad close-tab。

## 1. 协议（3 actions ×2 trials =6；fresh QGIS pid 10408）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~40-65s；无 live 标签）；
- actions：`Show Map Tips`、`Show Unplaced Labels`、`Filter Browser`（M245 同集，含复合/状态控件；bridge structure 有 checked 状态）；
- 每 trial 同 M245：
  1. Esc/focus 重置 baseline；`M244.capture_uia(qg)` UIA-only 候选（类型 M244.TYPES）；bridge `read_action(action)` 记录 `checked` 基线；截图基线；
  2. 首击：M220 评分 `Click the '<action>' button` → 安全闸（精确文本/enabled/屏内）→ 点击 → 等 1.0s → bridge 读 after checked → 再 capture_uia 截图 → 验证状态翻转（base≠after）与像素 diff/symdiff；
  3. 恢复：在 after UIA 池再次 M220 评分/点击同 action → 等 1.0s → bridge 读 restored checked → 验证 restored==base（+像素/symdiff 记录）→ ping_ok；
  4. 完整成功 = 首击+翻转+次击+恢复+ping；任何 trial restored=False 立即中止并记录；
  5. 记录 6 trials 汇总/按 action 成功数与基线 checked。

## 2. 判据（锁定）

| 6 trials 完整可逆 toggle | 判定 |
|---|---|
| **6/6**（全部翻转 + 恢复 + ping；restored 6/6） | **strong** |
| **5/6**（restored 6/6） | **partial** |
| **≤4/6 或 restored <6/6** | **fail（或 restore 失败 blocker）** |

- 0 采集、未重训 Florence；不外推其他 actions/软件；fresh QGIS 状态（base_pool 238/dd0）；只测 UIA-only 候选池 + bridge checked 验证（与旧 M245 同口径）；0 采集、不重训 Florence。

## 3. 边界

- 同 M245 3 个 checkable actions 在 fresh QGIS pid 10408 上 ×2 重复；不改变策略/观测/训练/live 标签；只翻转/恢复这 3 个安全 UI 状态，不改项目数据/不保存；0 采集；不重训 Florence；不重复已停止的中断路线。
