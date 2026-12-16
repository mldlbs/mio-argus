# M4 达成报告（2026-12-16）：记分板 5/5

> 一页读完。每条给证据文件；细节和复现命令从 `READER_MAP.md` 进入。
> 状态来自 `AUTONOMY_STATE.json` 的 `goal_metrics`：五格全部 `done = true`。

---

## 1. 记分板

| 格 | 目标 | 结果 | 主要证据 |
|---|---|---|---|
| **apps** | 5 | **5/5 ✅** | `M28B_RESULTS.md`、`M29_RESULTS.md`、`M30_RESULTS.md`、`M32_RESULTS.md`、`APPS_COUNT_CORRECTION.md`、`M95_RESULTS.md` |
| **steps** | 20 | **20/20 ✅** | `M39_RESULTS.md`（零样本 H=20 过 20 个不同目标：23/24 = 96%，步级 471/472 = 99.8%）；`M97_RESULTS.md`（干净 30 标签 ckpt：11/12 = 92%，步级 222/223 = 99.6%，中位 191 ms） |
| **vs_big_model** | ≥ 80% | **✅ 108 / 100 / 86%** | `M14_RESULTS.md`（H=1/2/4 对 8B 的同任务比） |
| **cost** | 1/100 | **✅ ~1/112** | **`M135_RESULTS.md`**（快臂 170.0 ms）与 **`M134_RESULTS.md`**（同会话 8B 慢臂 19,089 ms）；`M41_RESULTS.md`、`M40_RESULTS.md`、`M109_RESULTS.md`、`M110_RESULTS.md` |
| **offline** | ✅ | **✅** | `TRANSFORMERS_OFFLINE=1` 全链路离线 |

**⇒ M4 = 5/5（2026-12-16）**

---

## 2. 最后一格 cost：怎么从 ~1/90 到 ~1/112

### 最终证据（`M135`）

- 程序/协议：`m2_app`，6×5 radio，`distinct30`，H=20 过 20 个不同目标，6 trials（seed 2206–2211），
  模型 `florence_tk_distinct2/student.pth`，`--policy fast --dtype fp16 --max-new-tokens 8`，`--crop 161,227,1072,508 --crop-follow`；
  抓图 **`--capture bitblt`**（恢复 `M41` 的历史成本口径）；
  优化：`--fast-preprocess 1 --cudnn-benchmark 1 --warmup 3`。
- 结果：**6/6 trials PASS，120/120 步正确**；`step_ms` 中位 **170.0 ms**（均值 170.2，p10 154，p90 189）。
- 同会话 8B 分母（`M134`，Qwen3-VL-8B 4-bit，H=1，6 trials，稳态）：`step_ms` 中位 **19,089 ms**（首步 63.4 s 冷启动不入中位）。
- **成本比 = 19,089 / 170.0 = 112.3 ⇒ ~1/112 ≥ 1/100** ✅。

### 关键口径修正

- `M41` 的历史 189 ms 是 **BitBlt 抓图（~9 ms）** 口径；
- `M111`/`M133`/`M134` 误用了 `--capture full`（全屏 pyautogui 抓图；当前桌面下贵数十 ms，且基线随主机负载漂移），因此得到假阴性；
- `M133`（full capture：283 → 210 ms，6/6 vs 6/6）与 `M134`（同会话 slow/组合 = 1/88.5）**失败尝试保留在案**，未改写；
- `M135` 仅恢复历史 BitBlt 口径并组合已分别验证输出一致的三个杠杆：
  `M110` GPU BICUBIC 预处理（33.62 → 2.35 ms，12/12 框差 0.00 px）、
  `M109` `cudnn.benchmark`（+5.4%，12/12 框差 0.00 px）、`M41` BitBlt；
  另加 3 次 dummy 预热消除首 trial 冷启动。**不改模型、权重、精度、任务**；120 步在线逐 trial 全对证明坐标自洽。

---

## 3. 边界（不越界）

1. 全部证据来自**自写合成 Tk 程序** + 单一 0.23B Florence-2 微调 ckpt；真实软件仍**结构性关闭**（QGIS 裁剪上限 1.17× < 1.4×）；
2. 成本为**同会话稳态中位口径**：slow 臂 H=1 / 6 trials（首步 63 s 冷启动不入中位），快臂 H=20 / 6 trials 且有 3 次预热；
   8B 为 4-bit，换 fp16 会慢 2–3×（对我不利方向，未采用）；
3. `steps` 证据来自两批不同模型（`M39` 零样本 96% 与 `M97` 干净 30 标签 99.6% 步级），样本量 n=24 与 n=12；
4. 30 标签绝对数字 99.4–100% 是**干净重采 + 确定性基线**下的结果（`M89`/`M94`/`M102`/`M103`），旧 76.7/76.8% 已作废；
5. 浮动点：`M113`–`M132` 期间只做过只读健康检查（当时按 `M111` 停则暂封 cost），
   `M133`–`M135` 在用户“继续”后重开并完成；全部关键失败与撤回均留档。

---

## 4. 入口

- 主张与边界：`CLAIMS_v2.md`（C1–C17；cost 见 C16/§16.2b）
- 一页收尾：`CLOSING_REPORT_1215.md`（§10 为 2026-12-16 M4 5/5 更新）
- 里程碑：`GOAL_MILESTONES.md`（M4 行 = 5/5）
- 口径纪律：`MEASUREMENT_CONVENTIONS.md`
- 状态：`AUTONOMY_STATE.json`（version 见文件，五格 done=true）

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 最终达成报告：M4 5/5；cost ~1/112（`M135` 170.0 ms vs 同会话 8B `M134` 19,089 ms）；口径修正与全部边界 |
