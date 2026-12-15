# M134 结果：同会话 8B 慢臂校准——比值 **1/88.5**（未达 1/100）

> 日期：2026-12-16　预注册：`M134_PREREG.md`（fast_pre → slow 8B 4-bit → fast_post，判据 ratio ≥100 且快臂 6/6）
> 成本：**0 训练 / 0 采集**；3 次短在线评测（fast_pre H=1、slow H=1、fast_post H=1）

## 1. 结果（同程序/裁剪/种子 2206/6 trials/H=1，`m3e_online.py`）

| 臂 | 整任务 | 步数 | `step_ms` 中位 | 均值 | 原始（ms） |
|---|---|---|---|---|---|
| fast_pre（组合 `fast-preprocess+cudnn+warmup3`） | 6/6 | 6 | **216.5** | 213.2 | 204,218,223,219,215,200 |
| **slow（Qwen3-VL-8B 4-bit）** | **6/6** | 6 | **19,089.0** | 26,285.8 | 63438,18093,18569,19437,19165,19013 |
| fast_post（组合，重复） | 6/6 | 6 | **215.0** | 213.8 | 225,205,199,198,225,231 |

- fast 两臂中位均值 = **215.75 ms**；slow 稳态中位 = **19,089 ms**（首步冷启动 63.4 s 未进中位）。
- **同会话成本比 = 19,089 / 215.75 = 88.5 ⇒ ~1/88.5**，低于 1/100 判据（需 slow/fast ≥100，即 fast ≤190.9 ms）。
- 与历史对照一致：历史 `M41` 是 16,921 / 189 ≈ 1/90；本轮两臂都略慢（slow +13%、fast +14%）⇒ 比值基本相同。
- 按 `M134` 预注册判据 **未过**；不更新 cost 记分板。

## 2. 关键观察（下一步依据）

1. 组合臂在本会话仍是 ~215 ms，而 `M41`/`M97` 的历史 189–191 ms 使用的是 **BitBlt 裁剪抓图（9 ms）**；
   `M111`/`M133`/`M134` 都用了 `--capture full`（全屏 pyautogui 抓图），当前桌面下全屏抓图开销比 BitBlt 高数十 ms。
2. `--capture bitblt` 与 `--crop-follow` 在**无 two-crop** 时是自洽的（`pre_cropped=True` 下 brain 用 `follow[0]` 作为屏幕原点），
   历史成本口径与 `M41` 的 BitBlt 一致。
3. 因此下一步 `M135` 按预注册测 **`--capture bitblt` + fast-preprocess + cudnn.benchmark + warmup3**，仍以同会话 slow 中位 19,089 ms 为分母，
   判据 `slow_median / fast_bitblt_median ≥ 100` 且 H=20 命中 6/6；若过则 cost ~1/100+、M4 5/5。

## 3. 记分板（未变）

apps 5/5 · steps 20/20 · vs_big_model ✅ · cost ~1/90（closed 仍 True） · offline ✅ = **4/5**

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 同会话 8B 慢臂 19,089 ms vs 组合 215.8 ms ⇒ 1/88.5（未达 1/100）；下一步测 BitBlt 抓图（历史口径） |
