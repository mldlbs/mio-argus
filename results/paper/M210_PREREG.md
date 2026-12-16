# M210 预注册：**双尺度 refiner（256 + 512 crop）+ 注意力置信选择**——覆盖 coarse 误差大的 39 行

> 日期：2026-12-16（今日训练预算 24.5/600 分钟；0 采集）
> 背景：`M209` partial：cascade 49.5%，crop 内条件 60.5%，oracle-inside 49.0%；coarse 点有 177/216 目标在 256 crop 内，
> 另 39 行因 coarse 误差 >128 px 物理上不在 256 视野。M210 增加一个 **512×512 crop（±256 覆盖）refiner** 作为大视野分支，
> 与 256 refiner 组成双尺度；用 pointer 头的 **attention 最大概率** 作为置信度选择分支（无标签泄漏）。
> `expected_delta:` 同一 216 行 / 4 task 组 LOOCV、M208 coarse 不变；confidence-select cascade 从 49.5% → **≥55%** 为强通过；
> 50–55% partial；<50% fail。另报 256-only（应复现 49.5%）、512-only、两类 oracle 覆盖上界。
> `stop_rule:` 一次试点（≤90 分钟）；不重训 coarse、不调 head 超参、不加 epoch；<50% 停 256+512 refiner 路线，下一步多 crop/反馈或换模型。
> 成本：0 采集；512 crop Florence 特征提取缓存约 100–130s + 8 个头训练 ~2 分钟；预算约 30/600 分钟。

## 1. 设计

- 数据/折/coarse：完全沿用 M208 `coarse_px`（out-of-fold）与 216 audit、4 task 组 LOOCV；m1d_train 折内排除测试前缀/screenshot。
- **256 分支（S256）**：复用 M209 配方与缓存 `m209_crop256_train.npy`（256 crop around GT+jitter ±100，GT 目标）；测试 256 crop around M208 coarse（M209 已有缓存流程）。
- **512 分支（S512）**：新提取 `m210_crop512_train.npy`——以 GT 目标为中心 + 确定性均匀偏移 `[-200,200]^2`（保证目标在 512 crop 内）的 512×512 crop，resize 768；
  Florence 24×24 空间 token(768→随机投影128) + GPT2-wte 指令 + 同 M208 Pointer 头/超参（80 ep, batch256, lr1e-3 wd1e-4, seed20261216）；
  测试 512 crop 以 M208 coarse 点为中心。
- **置信度**：对每个 scale 的 pointer 输出 softmax attention 在 576 个 token 上的最大概率 `conf_s = max_t p_t`；
- **预注册主臂（confidence-select）**：每行选 `conf_S256 >= conf_S512` 则用 256 预测点，否则用 512 预测点（平局选 256）；两尺度都映射回全图后用同一 `rect_img` 判 hit。
- 同期报告：S256-only、S512-only；诊断（不入判据）：目标落在 S256 crop 内比例、512 crop 内比例、任一 crop 内比例；
  `oracle-select`（若任一尺度预测命中，上界）与 `oracle-inside`（同 M209，S256 教师 crop）。
- 不改 coarse，不改两种 crop 的模型结构；仅 crop 视野与选择规则。

## 2. 判据（锁定）

| 4-group LOOCV（216 行） | 判定 |
|---|---|
| **confidence-select cascade ≥55%** | 强通过（比 M209 49.5% 至少 +5.5pt）；记 256/512 各自或共同贡献 |
| confidence-select 50–55% | partial：记录 512 覆盖增益与置信度选择误差 |
| **<50%** | fail：停双尺度 refiner；下一步改多 crop 覆盖/反馈或换模型 |

## 3. 边界

- 两分支均用 GT 监督（audit 训练折 rect 中心 + m1d GT），非教师点；评估 216 行同前；
- 512 crop 1.5× 放大，grid cell 21.3 px；大视野但分辨率比 256 差，可能误点；
- 置信度 max attention 是否校准未知（本轮直接检验）；n=216/4 组/单 QGIS；非闭环、非对外主张；
- 若 S512-only 覆盖 39 行但精度低，confidence-select 可能仍丢行（记录失败），不事后修改规则。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：256+512 双尺度 refiner、attention 最大概率选择；强通过 confidence-select cascade ≥55%，50–55 partial，<50 fail |
