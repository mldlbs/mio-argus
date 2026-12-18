# M293 预注册：fresh QGIS 三动作有序可逆序列（正向/反向各 3 trials = 6 trials / 36 步）

> 日期：2026-12-18（今日训练预算 9.6/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M287` single checkable 6/6 strong；`M289` 两步顺序序列 `[A,A,B,B]` 3 pairs×2=6/6 strong；`M291` 3× 重复 18/18 strong（72/72 步 checked、restored 18/18、recovery 0、final symdiff 0、final pd 0.0003–0.0556）。本步扩展为 **三动作有序可逆序列**：正向 `[MapTips,MapTips,Unplaced,Unplaced,Filter,Filter]` 与反向 `[Filter,Filter,Unplaced,Unplaced,MapTips,MapTips]`（每 trial 6 步 `A,A,B,B,C,C`，每步 UIA-only M244 池 + M220 策略 + bridge checked 验证），每序列 ×3 = **6 trials / 36 步**；检验更长有序状态记忆与恢复。
> `moves:` M5 状态控制序列稳健性：由二动作顺序序列扩展到三动作有序正/反向序列（6 步/trial，6 trials/36 步），验证顺序依赖与最终基线恢复。
> `expected_delta:` 6 trials：每 trial 6 步均正确选中/安全/点击 + checked 每步命中预期 + 最终 baseline checked 全恢复 + ping + 未用 recovery；**6/6 = strong、5/6 = partial、≤4/6 = fail**；restored 必须 6/6；记录每 trial/step checked 轨迹、top1/rect、pixel/symdiff、trial_seconds；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 3 个 checkable actions；每 trial 最终 checked 必须回基线，恢复失败立即中止；若 <5/6 或 restored<6 记 fail/blocker（不重复同配置 3 次）；不重训 Florence；不重复中断/Notepad close-tab。

## 1. 协议（2 sequences ×3 =6 trials / 36 步；fresh QGIS pid 10408）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~30-55s；无 live 标签）；
- 序列（6 步/trial）：
  1. 正向：`["Show Map Tips","Show Map Tips","Show Unplaced Labels","Show Unplaced Labels","Filter Browser","Filter Browser"]`；
  2. 反向：`["Filter Browser","Filter Browser","Show Unplaced Labels","Show Unplaced Labels","Show Map Tips","Show Map Tips"]`；
  每序列 ×3 trials；
- 每 trial 同 M289/M291：Esc/focus；uniq actions bridge checked 基线；M244 UIA-only 池/截图；逐步 `capture_uia` → `M245.score_click_action`（M220 精确/安全/点击）→ 等 1.0s → `checked_of(action)` 验证 == expected(not before) → 记录 top1/rect/checked/pixel diff，失败 break；最终验证 baseline checked 全部恢复 + ping + pixel/symdiff；recovery 仅兜底不计成功；restored=False 立即中止后续。

## 2. 判据（锁定）

| 6 trials 完整三动作顺序可逆序列 | 判定 |
|---|---|
| **6/6**（36/36 步 + restored 6/6，未用 recovery） | **strong** |
| **5/6**（restored 6/6） | **partial** |
| **≤4/6 或 restored <6/6** | **fail（或 restore 失败 blocker）** |

- 0 采集、未重训 Florence；不外推其他 actions/软件；fresh QGIS pid10408/base_pool238/dd0；UIA-only 候选池 + bridge checked 验证；像素/symdiff 仅记录不主张严格归零；固定 1.0s waits；0 采集、不重训 Florence。

## 3. 边界

- 3 个 checkable actions 正向/反向 `[A,A,B,B,C,C]` ×3 在 fresh QGIS；仅翻转/恢复安全 UI 状态，不改项目数据/不保存；0 采集；不重训 Florence；不重复已停止的中断路线。
