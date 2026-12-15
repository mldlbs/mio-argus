# M111 预注册：**在线配对复核——`--fast-preprocess` 能否把步时从 ~189 ms 降到 ≤169 ms 并保持命中？**

> 日期：2026-12-15
> 闸门：推进唯一 open cell — **cost 1/100**（现 ~1/90）；`M110` 离线已通过（省 31.3 ms，框差 0.00 px）
> `expected_delta:` 在线 `step_ms` 中位从 ~189 ms 降到 **≤169 ms**（投影 ~158 ms），命中与基线一致 ⇒ **cost ~1/100+，M4 4/5 → 5/5**
> `stop_rule:` 只做一次配对在线复核；若 fast 臂中位 >169 ms 或命中与基线不一致，记录并**永久关闭 cost 格**
> 成本：**0 训练 / 0 采集**（两次在线评测，复用既有 ckpt 与 6-trial 协议，约 4–6 分钟）

## 1. 设计（同会话配对）

- 程序：既有 `m2_app.py`，`--app-grid 6x5 --app-widgets radio --app-jitter 30 --app-extra "--font 9"`，`distinct30` 词表；
- 任务：`H=20`（20 个不同目标），`trials=6`，`seed 2206`（`M97` 第二次 6-trial 调用的同一种子、同协议），`--capture full`（保持 `crop-follow` 口径），`--crop "161,227,1072,508" --crop-follow`；
- 模型：`florence_tk_distinct2/student.pth`，`--policy fast --dtype fp16 --max-new-tokens 8`（beams=3，与 `M97` 完全一致）；
- **臂 A（基线）**：`--fast-preprocess 0`（默认 `AutoProcessor`，当前线上路径）；
- **臂 B（快速）**：`--fast-preprocess 1`（与 `bench_preprocess.py` 相同的 GPU torch BICUBIC resize+normalize，`antialias=True`，fp16）；
- 同一机器、同一天、连续跑两臂；每臂输出独立 JSON（`m111_online_base.json` / `m111_online_fast.json`），均记录 `fast_preprocess` 元数据。

## 2. 指标与判据（锁定）

| 指标 | 判据 |
|---|---|
| 每步耗时 | 各臂记录每次点击前的 `step_ms`（含抓图+裁剪+预处理+generate；不含点击后轮询），取中位 |
| **步时门槛** | fast 臂中位 **≤169 ms**（1/100 门槛：8B 16,921 ms / 169 ms；= 1/100） |
| 相对基线 | fast 中位比 baseline 少 **≥20 ms**（预期 31 ms 左右） |
| 准确性一致性 | 两臂整任务成功数**相同**，且逐 trial 的 `hit` 一致（离线框差 0 预测应如此） |
| 判过之后 | `goal_metrics.cost_ratio` 从 `~1/90` 改为按 fast 实测比值 **~1/100+**，记分板 M4 **5/5** |
| 判不过 | 写结果与 blocker，**永久关闭 cost 格**，不再尝试运行时/预处理路线 |

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-15 | v1.0 | 预注册：同会话 paired online 6-trial H=20（seed 2206），判据 fast median ≤169 ms、≥20 ms 相对节省、命中逐 trial 一致；过则 M4 5/5，否则永久闭格 |
