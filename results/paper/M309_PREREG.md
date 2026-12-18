# M309 预注册：`Temporal Controller` 三动作事件轮询序列 **3× 重复（12 trials / 72 步）** 稳定性验证

> 日期：2026-12-18（今日训练预算 13.9/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M307` 将 `Temporal Controller` 纳入三动作事件轮询正/反向序列（2 seq×2=4 trials/24 步）：4/4 strong、24/24 步 checked、restored 4/4、recovery 0、trial_seconds 中位 5.17s（5.13–5.20）、step_wait 中位 59.49ms、final symdiff 0、final pd 0.0005–0.1764。本步对每序列重复 6 次（2 seq×6 = **12 trials/72 步**，单次 M220 重训）检验含 Temporal 面板开关的三动作顺序可逆序列稳定性。
> `moves:` M5 状态控制序列稳健性：3× 重复 M307 Temporal 三动作事件轮询序列（12 trials/72 步），验证 72/72 步 checked、restored 12/12、recovery 0。
> `expected_delta:` 2 sequences（正向 `[T,T,M,M,U,U]`、反向 `[U,U,M,M,T,T]`）×6=12 trials/72 步：完整成功 = 每步正确选中/安全/点击 + 轮询 cap2s 内 checked == expected（含 Temporal 面板）+ 最终 baseline checked 全恢复 + ping + 未用 recovery；**12/12 = strong、11/12 = partial、≤10/12 = fail**；restored 必须 12/12；记录每步 wait_ms/checked、trial_seconds、final pd/symdiff；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 Temporal Controller / Show Map Tips / Show Unplaced Labels；每步 100ms 轮询 cap2s；每 trial 最终 checked 必须回基线，恢复失败立即中止；若 <11/12 或 restored<12 记 fail/blocker（不重复同配置 3 次）；不重训 Florence；不重复中断路线。

## 1. 协议（2 seq×6 =12 trials/72 步；fresh QGIS pid 10408）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~30-55s；无 live 标签）；
- 序列同 M307：正向 `[T,T,M,M,U,U]`、反向 `[U,U,M,M,T,T]`，每 ×6；
- 每 trial 同 M307：Esc/focus、baseline checked、M244 UIA-only 池/截图；每步 `M245.score_click_action` → 100ms 轮询 `checked_of` cap2s 直到 expected（记录 wait_ms）→ 轨迹；recovery max1 兜底不计成功；最终 baseline checked 全恢复 + ping + final pd/symdiff；restored=False 中止；汇总 wait/trial_seconds/pd/symdiff。

## 2. 判据（锁定）

| 12 trials 完整三动作顺序可逆序列 | 判定 |
|---|---|
| **12/12**（72/72 步 + restored 12/12，未用 recovery） | **strong** |
| **11/12**（restored 12/12） | **partial** |
| **≤10/12 或 restored <12/12** | **fail（或 restore 失败 blocker）** |

- 0 采集、未重训 Florence；不外推其他 actions/软件；fresh QGIS pid10408/base_pool238/dd0；以 bridge checked 主验证；像素/symdiff 仅记录不主张严格归零；固定 1s recovery fallback 未正常使用；trial_seconds 含截图/UIA/esc/focus 成本，非端到端实时性；0 采集、不重训 Florence。

## 3. 边界

- `Temporal Controller`/`Show Map Tips`/`Show Unplaced Labels` 正向/反向 `[A,A,B,B,C,C]` ×6 在 fresh QGIS；只翻转/恢复安全 UI 状态（含 Temporal 面板），不改项目数据/不保存；0 采集；不重训 Florence；不重复已停止的中断路线。
