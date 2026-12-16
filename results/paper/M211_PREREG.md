# M211 预注册：**中心加权 jitter 校准 + 固定 0.75/0.25 双尺度坐标融合**（目标是 55%+）

> 日期：2026-12-16（今日训练预算 28.7/600 分钟；0 采集）
> 背景：`M210` partial 51.9%，但 per-row 分析显示 256/512 互补（both 75、only256 32、only512 20、neither 89；hit_any 58.8%）。
> 误差分析（同一冻结 216 行）发现固定加权坐标 `0.75*px256 + 0.25*px512` 达 55.1%，而 max-attention 置信选择只有 51.9%；
> 同时 S256/S512 训练 jitter 在 crop 内均匀分布，而实际 coarse 误差中位仅 23px（更靠中心）。
> 本步检验两个可训练改变：① **center-weighted refiner 训练**；② **固定的 0.75/0.25 几何融合**（不做每行阈值/学习选择器，避免过拟合）。
> `expected_delta:` 4-task-group LOOCV（216 行）：
> - **主臂 D（center-weighted 训练后的 S256/S512 再 0.75/0.25 融合）** cascade ≥55% 为强通过（M210 51.9%）；50–55% partial；<50% fail。
> - 次要诊断 A（直接复用 M210 保存的 px256/px512 做 0.75/0.25 融合，不训练）预期 ~55.1%；若 A ≥55 但 D<55 只记 partial 并说明校准公式过拟合/需调。
> `stop_rule:` 一次试点（≤90 分钟）；不再加尺度、不学习选择器参数、不重复 M209/M210 同配置；D<50% 停双尺度校准路线，转闭环反馈/更强模型。
> 成本：0 采集；复用 256/512 训练特征缓存（m209/m210），只重提 216×2 测试 crop 特征（~35s）+ 8 个加权 pointer 头（~1 分钟）；预算约 31/600 分钟。

## 1. 设计

- 数据/coarse/折：完全同 M208–M210（216 frozen QGIS，4 task 组 LOOCV；M208 out-of-fold `coarse_px`；m1d GT 折内排除测试前缀/screenshot）。
- 训练特征：256 crop 训练缓存 `m209_crop256_train.npy`（GT+jitter ±100）；512 crop 训练缓存 `m210_crop512_train.npy`（GT+jitter ±200）；
  rel 标签同 M209/M210（`rel = (target - crop_origin)/crop_size`）。
- **中心加权损失（arm B/C/D）**：对每个训练样本，`d = ||rel - 0.5||`（crop 内目标离中心距离，归一化 0–~0.55），
  `weight = 1 + 3*exp(-0.5*(d/0.15)^2)`（靠近中心权重最高 4×，远处 1×；按 batch 均值归一化使平均权重≈1）；
  loss = weighted_CE(logits, cell) + weighted_smoothL1(coord, rel, β=0.02)（同一 pointer 头/超参：d=192, 80 ep, batch256, lr1e-3 wd1e-4, seed20261216）。
- 测试预测：M208 coarse 点裁 256 与 512，Florence 空间 token/随机投影 128 + GPT2-wte 指令 → 分别得加权模型的 `px256_w`, `px512_w`；
  **arm D 融合** = `0.75*px256_w + 0.25*px512_w`（两尺度预测都在全图坐标，直接线性融合）。
- 诊断 arm A：直接用 M210 已保存的 per-row `px256/px512` 做同样 0.75/0.25 融合（不重新训练）；
  arm B/C：加权 S256/S512 单独；arm baseline M210 select=51.9%。

## 2. 判据（锁定）

| 4-group LOOCV（216 行） | 判定 |
|---|---|
| **arm D cascade ≥55%** | 强通过（≥M210+3.1pt） |
| arm D 50–55% | partial（若 arm A ≥55 但 D <55，记录校准/融合差异，不强通过） |
| **arm D <50%** | fail：停双尺度校准路线，下一步闭环反馈/换模型 |

## 3. 边界与诚实声明

- 0.75 权重来自对同一 216 行 M210 per-row 的**误差分析**（post-hoc 于冻结集），因此 arm A 的 55.1% 是乐观/需独立验证；
  因此强通过要求**重新训练的 arm D**（同一权重但用校准后的头）达到 ≥55%，而不仅 arm A；
- 256/512 训练仍是 GT 标签（audit 折内 rect 中心 + m1d GT，非教师点）；单 QGIS/4 组/216 行；教师 A3u 62.5% 上限参照；
- 非闭环；参数同 M208–M210 ~130M；不作对外主张。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：中心加权 jitter 训练 + 固定 0.75/0.25 双尺度融合；强通过 arm D（加权+融合）cascade ≥55%，arm A 仅诊断；50–55 partial，<50 停路线 |
