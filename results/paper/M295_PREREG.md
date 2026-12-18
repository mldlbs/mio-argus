# M295 预注册：fresh QGIS 两步动作序列 **事件轮询 checked 状态**（固定 1.0s sleep → 100ms 轮询；6 trials/24 步）

> 日期：2026-12-18（今日训练预算 10.2/600 分钟；采集 0/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5-1.0 训练分钟；live ≤30 分钟；fresh QGIS pid 10408 running，base_pool 238/dd0）
> 背景：`M289` 两步动作顺序可逆序列 `[A,A,B,B]` 3 pairs×2=6 trials 6/6 strong（24/24 步 checked 轨迹、restored 6/6、final symdiff 0、trial_seconds 8.22–8.34s），`M291` 3× 重复 18/18 strong（trial_seconds 7.72–7.86s）；但每步使用固定 `time.sleep(1.0)`。本步把每步点击后的固定 1.0s sleep 替换为 **事件轮询**：每 100ms 调用 `checked_of(action)`（bridge structure checked）直到 `got == expected`（cap 2.0s），记录 `wait_ms`；其余 M289 协议（3 pairs `[A,A,B,B]` ×2、UIA-only 池、M220 策略、recovery 兜底、baseline 恢复验证、final pd/symdiff）不变；检验 trial_seconds 是否显著下降且 6/6 状态控制/恢复保持。
> `moves:` M5 状态控制延迟/事件反馈：用 100ms checked 状态轮询替代固定 1.0s 等待，降低两步可逆序列 trial 墙钟（M289 ~8.3s）并验证 6/6 轨迹/恢复。
> `expected_delta:` 3 pairs ×2=6 trials/24 步：完整成功 = 每步正确选中/安全/点击 + 轮询 cap2s 内 checked == expected + 最终 baseline checked 恢复 + ping + 未用 recovery；**6/6 且 trial_seconds 中位 <6.5s = strong；6/6 且 6.5≤中位<8.0s 或 5/6（restored 6/6）= partial；<5/6 或 restored<6/6 或 6/6 中位≥8.0s = fail**；记录每步 wait_ms（中位/mean/min/max）、trial_seconds、checked 轨迹、final pd/symdiff；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；不输入/不保存/不写文件；仅白名单 3 个 checkable actions；每步轮询 cap2s，未达预期按步失败记录；每 trial 最终 checked 必须回基线，恢复失败立即中止；若 <5/6 或 restored<6 或 6/6 但 trial 中位≥8.0s 记 fail/blocker（不重复同配置 3 次）；不重训 Florence；不重复已停止的中断路线。

## 1. 协议（3 pairs ×2 =6 trials/24 步；fresh QGIS pid 10408）
- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；单次 CPU 重训 ~30-55s；无 live 标签）；
- 序列同 M289：`[MapTips,MapTips,Unplaced,Unplaced]`、`[Unplaced,Unplaced,Filter,Filter]`、`[MapTips,MapTips,Filter,Filter]`，每个 ×2；
- 每 trial 同 M289，但每步点击后：
  1. `expected = not checked_before`；记录 `t_poll`；循环 `got = checked_of(action)`；若 `got == expected` 或 elapsed≥2.0s 则 break，否则 sleep 0.1s；记录 `wait_ms`（round(ms,2)）与 `wait_mode="poll_checked_100ms_cap2s"`；
  2. 其余（step_ok/trajectory、recovery 兜底 max1/action 不计成功、最终 baseline checked 恢复 + ping + final pd/symdiff、restored<6 中止）同 M289；
  3. 记录 trial_seconds（含全部轮询/截图/UIA/参考等）与汇总 wait_ms stats。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| **6/6** 完整序列 + restored 6/6 + **trial_seconds 中位 <6.5s**（未用 recovery） | **strong** |
| **6/6** + restored 6/6 + **6.5s ≤ 中位 < 8.0s**；或 **5/6** + restored 6/6 | **partial** |
| **<5/6 或 restored <6/6 或（6/6 且 trial 中位 ≥8.0s）** | **fail（或 blocker）** |

- 0 采集、未重训 Florence；不外推其他 actions/软件；fresh QGIS pid10408/base_pool238/dd0；以 bridge checked 主验证；像素/symdiff 记录不主张严格归零；固定 recovery fallback 1.0s 未正常使用；0 采集、不重训 Florence。

## 3. 边界

- 同 M289 3 actions/3 pairs `[A,A,B,B]` ×2 在 fresh QGIS；只将每步固定 1.0s sleep 改为 100ms checked 轮询 cap2s；只翻转/恢复安全 UI 状态，不改项目数据/不保存；0 采集；不重训 Florence；不重复已停止的中断路线。
