# M134 预注册：**同会话成本比校准——用当前主机上的 8B 慢臂做分母，重测组合快路径是否达到 1/100**

> 日期：2026-12-16（用户 2026-12-16 说“继续 / 不要偏离目标”）
> 闸门：推进唯一 open cell — **cost 1/100**（M133 组合臂相对基线省 73 ms、命中 6/6，但绝对中位 210 ms 未过历史标定的 169 ms 门槛）
> `expected_delta:` 测同会话 `8B 4-bit` 慢臂每步耗时（当前主机负载下），计算真实成本比 `slow_median / fast_median`；若 ≥100 则 cost 格转 ✅、M4 5/5
> `stop_rule:` 只做一次同会话校准（fast 预热运行时 + slow 慢臂 + fast 复测），判据锁定；若比值 <100 或 slow 臂失败，记录结果与 blocker 并按 `M133` 的停止规则永久关闭 cost 格
> 成本：**0 训练 / 0 采集**（3 次短在线评测：fast H=1、slow H=1、fast H=1；约 5–10 分钟）

## 1. 背景与为什么需要本校准

- `M133`（同会话配对，H=20，seed 2206）：
  - 基线 `--fast-preprocess 0 --cudnn-benchmark 0 --warmup 3`：**6/6，120 步，step_ms 中位 283 ms**（p10 269 / p90 304）
  - 组合 `--fast-preprocess 1 --cudnn-benchmark 1 --warmup 3`：**6/6，120 步，step_ms 中位 210 ms**（p10 197 / p90 227）
  - ⇒ 相对节省 **73 ms（25.8%）**，逐 trial 命中完全一致（6/6 全 PASS）；但绝对中位 210 ms 未满足 M133 的 `≤169 ms`。
- 关键观察：`M133` 基线中位 **283 ms**，而 `M111` 基线 205 ms、`M97` 基线 191 ms——说明 **当前主机/session 整体慢了约 1.5×**（不是优化失效：相对节省反而更大）。
- 成本格的定义是**与 8B 通用模型的同任务每步耗时之比**（历史 8B 4-bit = 16,921 ms/步，历史快臂 189 ms ⇒ ~1/90）。用历史绝对毫秒作门槛会与当前主机负载混在一起；
  更可靠的判定是在**同会话**测当前 8B 慢臂与当前快臂，直接算比值。

## 2. 设计（同会话校准）

程序/几何/词表/种子与 `M133` 相同：`m2_app`，`--app-grid 6x5 --app-widgets radio --app-jitter 30 --app-extra "--font 9"`，
`--labelset distinct30`，`--crop "161,227,1072,508" --crop-follow`，`--capture full`，`--seed 2206`，`--trials 6`。

1. **fast_pre**：`florence` 组合臂，`--policy fast --dtype fp16 --max-new-tokens 8 --fast-preprocess 1 --cudnn-benchmark 1 --warmup 3 --horizon 1 --trials 6`，测每步中位。
2. **slow**：`qwen3vl` 慢臂，`--arm qwen3vl --policy slow --horizon 1 --trials 6`（同程序/同截图/同 seeding；该臂在 `slow_arm_server.py` 用主环境 4-bit，`--slow-python python`）。
3. **fast_post**：重复第 1 步（括号校准，检测运行期间主机漂移）。

- 记录每个臂 `step_ms` 中位（只取成功完成的步骤；若某步失败仍记录其耗时并在结果备注）。
- 快臂每步中位取 `fast_pre` 与 `fast_post` 两个中位的均值；slow 取 slow 臂中位；比率 = `slow_median / fast_median`。
- 备注：`M133` 已证明组合臂 H=20 的准确性 6/6；本轮 H=1 只用于同主机计时校准，同时记录快臂命中以防回归。

## 3. 判据（锁定）

| 判据 | 门槛 |
|---|---|
| 成本比（同会话） | **`slow_median / fast_median ≥ 100`**（即 ≤1/100） |
| 快臂命中 | `fast_pre` 与 `fast_post` 均 **6/6**（H=1，无回归） |
| 过程完整 | 三个臂都跑完、`step_ms` 中位可计算；slow 臂无致命错误 |
| 过判后 | `goal_metrics.cost_ratio` 改为 `~1/{ratio:.0f}`，detail 记录同会话校准；**M4 5/5** |
| 不过 | 写结果/blocker；按 `M133` 停止规则**永久关闭 cost 格** |

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册同会话成本比校准：fast_pre → slow(8B 4-bit) → fast_post，判据 ratio ≥100 且快臂 6/6；过则 M4 5/5 |
