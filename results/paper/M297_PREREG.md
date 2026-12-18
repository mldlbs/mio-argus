# M297 预注册：fresh QGIS 事件轮询两步可逆序列 **3× 重复（18 trials / 72 步）** 稳定性/延迟验证

> 日期：2026-12-18（今日训练预算 10.7/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M295` 在 fresh QGIS 上把 M289 两步序列的每步固定 1.0s sleep 换成 100ms `checked_of` 轮询（cap2s）：6/6 strong、24/24 步 checked 命中、restored 6/6、recovery 0、final symdiff 0、final pd 0.0001–0.0063、`trial_seconds` 中位 4.29s（4.17–4.33）vs M289 8.22–8.34s、step_wait 中位 54.47ms。本步按 3× 重复（3 pairs ×6 = **18 trials/72 步**，单次 M220 重训）检验事件轮询序列稳定性与延迟（`trial_seconds` 中位目标 <6.5s）。
> `moves:` M5 状态控制延迟/稳健性：3× 重复 M295 事件轮询两步序列（18 trials/72 steps），验证 72/72 步 checked、restored 18/18、recovery 0 及 ~4.3s trial 墙钟稳定复现。
> `expected_delta:` 3 pairs `[A,A,B,B]` ×6=18 trials：完整成功 = 每步正确选中/安全/点击 + 轮询 cap2s 内 checked == expected + 最终 baseline checked 全部恢复 + ping + 未用 recovery；**18/18 且 trial_seconds 中位 <6.5s = strong；18/18 且 6.5≤中位<8.0s 或 17/18（restored 18/18）= partial；≤16/18 或 restored<18/18 或（18/18 且中位≥8.0s）= fail**；记录每步 wait_ms、trial_seconds、checked 轨迹、final pd/symdiff；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 3 个 checkable actions；每步轮询 100ms cap2s；每 trial 最终 checked 必须回基线，恢复失败立即中止；若 <17/18 或 restored<18 或 18/18 中位≥8.0s 记 fail/blocker（不重复同配置 3 次）；不重训 Florence；不重复已停止的中断路线。

## 1. 协议（3 pairs ×6 =18 trials/72 步；fresh QGIS pid 10408）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~30-55s；无 live 标签）；
- 序列同 M289/M295：`[MapTips,MapTips,Unplaced,Unplaced]`、`[Unplaced,Unplaced,Filter,Filter]`、`[MapTips,MapTips,Filter,Filter]`，每 ×6；
- 每 trial 同 M295：Esc/focus、baseline bridge checked、M244 UIA-only 池/截图；每步 M245.score_click_action（M220 精确/安全/点击）→ 100ms 轮询 `checked_of` cap2s 直到 got==expected（记录 wait_ms）→ 验证 step_ok/轨迹；recovery max1/action 兜底不计成功；最终验证 baseline checked 全恢复 + ping + final pd/symdiff；restored=False 中止；汇总 wait_ms/trial_seconds 统计。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| **18/18** + restored 18/18 + **trial_seconds 中位 <6.5s**（未用 recovery） | **strong** |
| **18/18** + restored 18/18 + **6.5≤中位<8.0s**；或 **17/18** + restored 18/18 | **partial** |
| **≤16/18 或 restored <18/18 或（18/18 且 trial 中位≥8.0s）** | **fail（或 blocker）** |

- 0 采集、未重训 Florence；不外推其他 actions/软件；fresh QGIS pid10408/base_pool238/dd0；以 bridge checked 主验证；像素/symdiff 记录不主张严格归零；trial 仍含截图/UIA/esc/focus 等成本，非端到端实时性；0 采集、不重训 Florence。

## 3. 边界

- 同 M289/M295 3 actions/3 pairs `[A,A,B,B]` ×6 在 fresh QGIS；仅事件轮询 checked（100ms cap2s）替代固定 1.0s；只翻转/恢复安全 UI 状态，不改项目数据/不保存；0 采集；不重训 Florence；不重复已停止的中断路线。
