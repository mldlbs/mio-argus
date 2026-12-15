# M135 预注册：**恢复历史 BitBlt 抓图口径——`--capture bitblt` + 组合预处理 + cudnn，对同会话 8B 分母冲 1/100**

> 日期：2026-12-16（用户“继续 / 不要偏离目标”）
> 闸门：唯一 open cell — **cost 1/100**（`M134` 同会话 slow/组合 = 19,089 / 215.8 = 1/88.5；历史 `M41` 成本口径用的是 BitBlt）
> `expected_delta:` `M41` 的“每步 189 ms”是 **BitBlt 抓图（~9 ms）**口径；`M111`/`M133`/`M134` 误用 `--capture full`（全屏抓图，当前桌面下贵数十 ms）。
> 改回 `--capture bitblt` 后预期 fast 中位从 ~215 ms 降到 ≤190.9 ms ⇒ `19,089 / fast ≥ 100`，**cost 格转 ✅、M4 5/5**
> `stop_rule:` 只跑一次 H=20/6-trial 的 BitBlt 组合臂；若中位 >190.9 ms（比值 <100）或命中不一致/回归，则记录并**永久关闭 cost 格**
> 成本：**0 训练 / 0 采集**（一次在线 6-trial H=20 评测，约 1.5 分钟）

## 1. 依据与口径修正

- `M41` 结果表头明确为 `BitBlt`（“fp16 174 ms（BitBlt）”），历史快臂 189 ms 由其得；历史 8B = 16,921 ms。
- `M111`/`M133`/`M134` 的命令误带 `--capture full`（全屏 pyautogui 截图 + PIL 再裁剪）。当前桌面下全屏抓图比 BitBlt 贵数十 ms，
  把 fast 拉高到 210–216 ms；**分母 slow 是 19s 级，截图差对它 <0.1%，所以 slow 不需要重测**（`M134` 的 19,089 ms 中位数，`M134` 与本轮同一小时）。
- `--capture bitblt` 在无 `--two-crop` 时与 `--crop-follow` 自洽：`pre_cropped=True` 时 brain 用 `follow[0]` 的屏幕原点加 dx/dy 返回真值坐标（M110 预处理仍对 1072×508 crop 工作）。

## 2. 设计（一次）

```
m3e_online.py --arm florence --policy fast --dtype fp16 \
  --ckpt artifacts/computer_use_inloop/florence_tk_distinct2/student.pth \
  --crop "161,227,1072,508" --crop-follow --app-grid 6x5 --app-widgets radio \
  --app-jitter 30 --app-extra "--font 9" --labelset distinct30 \
  --max-new-tokens 8 --horizon 20 --trials 6 --seed 2206 \
  --capture bitblt --fast-preprocess 1 --cudnn-benchmark 1 --warmup 3 \
  --out results/computer_use/m135_online_bitblt.json
```

- 记录每 trial `hit`、每步 `step_ms` 中位、p10/p90。
- 同会话 8B 分母取 `M134` 的 **slow median = 19,089 ms**（同一程序/seed/项目，刚测，慢臂不受抓图口径影响）。

## 3. 判据（锁定）

| 判据 | 门槛 |
|---|---|
| fast BitBlt 组合臂 `step_ms` 中位 | **≤190.9 ms**（等价 `19089 / median ≥ 100`） |
| 准确性 | **6/6**，且逐 trial `hit` 与 `M133` 基线一致（均全 PASS） |
| 过判后 | `goal_metrics.cost_ratio` 改为 `~1/{19089/median:.0f}`；**M4 5/5** |
| 不过 | 写结果/blocker；**永久关闭 cost 格**，不再加实验 |

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：恢复 BitBlt 口径 + 组合优化，H=20/6-trial seed 2206；慢臂分母用 M134 同会话 19,089 ms；≤190.9 ms 且 6/6 ⇒ M4 5/5 |
