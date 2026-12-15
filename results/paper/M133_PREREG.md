# M133 预注册：**重开 cost 格——`--fast-preprocess` + `cudnn.benchmark` 组合 + 预热，冲 ≤169 ms（1/100）**

> 日期：2026-12-16（用户 2026-12-16 明确说“继续”，授权重开 `M111` 关闭的 cost 格）
> 闸门：推进唯一 open cell — **cost 1/100**（现 ~1/90；`M111` 快预处理在线中位 172.5 ms，距 ≤169 ms 仅 3.5 ms）
> `expected_delta:` 组合两个**已各自验证且输出一致**的运行时杠杆：`M110` 预处理快路径（在线省 31.3 ms；12/12 框差 0.00 px）+ `M109` `cudnn.benchmark`（离线 +5.4%、省 8.2 ms；12/12 框差 0.00 px），并加 3 次 dummy 预热消除首 trial 异常；预期在线中位从 205/172.5 → **~160–165 ms**
> `stop_rule:` 一次配对在线复核；若组合臂中位 **≤169 ms** 且逐 trial 命中与基线一致 ⇒ cost 改判 **~1/103+**、**M4 5/5**；否则再次记录 blocker 并**永久关闭 cost 格**
> 成本：**0 训练 / 0 采集**（两次在线 6-trial H=20 评测，约 4–6 分钟）

## 1. 为什么重开（不是重复抽奖）

`M111` 只测了 `--fast-preprocess 1` 单独使用，未开 `cudnn.benchmark`；`M109` 的 `cudnn.benchmark +5.4%` 是**另一臂单独**测得（eager + cudnn.benchmark 151.13 vs eager 159.35），两者从未组合。
两个杠杆都已在各自 12 帧离线基准中验证**输出框 0.00 px 一致**，且各自是已采纳/可采纳级别的运行时改动（不改模型、不改精度、不改任务）。
`M111` 基线首个 trial 出现异常（前 3 步 1631/567/687 ms，第 3 步偏 278 px；`M97` 同 seed 曾 6/6），故本预注册在**两臂**开跑前统一加 **3 次 dummy generate 预热**（不进入计时），消除首 trial 冷启动异常。

## 2. 设计（同会话配对）

- 同一命令、同一程序/种子/协议（与 `M111` 相同）：
  `m2_app`，`--app-grid 6x5 --app-widgets radio --app-jitter 30 --app-extra "--font 9"`，`--labelset distinct30`，
  `--crop "161,227,1072,508" --crop-follow`，`--capture full`，`H=20`，`--trials 6`，`--seed 2206`，
  `florence_tk_distinct2/student.pth`，`--policy fast --dtype fp16 --max-new-tokens 8`，**`--warmup 3`**（两臂都开）。
- **臂 A（基线）**：`--fast-preprocess 0 --cudnn-benchmark 0 --warmup 3`
- **臂 B（组合）**：`--fast-preprocess 1 --cudnn-benchmark 1 --warmup 3`
- 各写独立 JSON：`results/computer_use/m133_online_base.json` / `m133_online_combo.json`。

## 3. 判据（锁定）

| 判据 | 门槛 |
|---|---|
| 组合臂 `step_ms` 中位 | **≤169 ms** |
| 相对基线中位节省 | **≥30 ms**（预期 fast 的 32.5 + cudnn 的 ~5–8 ms） |
| 准确性一致性 | 两臂整任务成功数相同且逐 trial `hit` 一致 |
| 过判后 | `goal_metrics.cost_ratio` 按 `16921 / combo-median` 更新为 **~1/100+**；M4 **5/5** |
| 不过 | 写结果/blocker，**永久关闭 cost 格**，不再加实验 |

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 用户授权重开；预注册组合 `fast-preprocess + cudnn.benchmark` + 3 次预热，同会话配对 6-trial H=20（seed 2206）；≤169 ms 且命中一致 ⇒ M4 5/5，否则永久闭格 |
