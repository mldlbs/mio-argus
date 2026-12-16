# M209 预注册：**只重建 refiner——256×256 crop（3× 放大到 768）+ GT 中心/点击监督**（沿用 M208 coarse 预测）

> 日期：2026-12-16（今日训练预算 21.9/600 分钟；0 采集）
> 背景：`M208` partial 通过：coarse 40.3%（教师 A1 43.1%），但 refiner oracle 仅 16.7%，cascade 33.8%（教师 A3u 62.5%）。
> 本步**不动 coarse**（直接复用 `m208_pointer_distillation.json` 中 216 行 out-of-fold `coarse_px`），只改 refiner：
> ① crop 从 512 缩到 **256×256，resize 768（3× 放大）**，Florence 24×24 网格每 cell ≈ **10.7 截图 px**（可解析 ~12px 高按钮）；
> ② 归一化监督从“教师 A3u 相对 + GT jitter 混合”改为 **纯 GT 目标中心/点击**（audit 训练折 `rect_img` 中心 + m1d_train GT 点击），
> 每个训练样本用确定性均匀抖动 `offset ∈ [-100,100] px` 构造 crop，目标相对位置 = (target - crop_origin)/256（必在 crop 内）；
> ③ 同一 Florence 24×24 空间 token(768)→固定随机投影 128 + GPT2-wte 指令 + 同一 Pointer 头/超参（不调参）。
> `expected_delta:` 4-task-group LOOCV（216 行）：**cascade ≥50%**（M208 33.8%）且 **oracle-inside refiner ≥70%**（M208 16.7%）为强通过；
> 30–50% cascade 为 partial；<30% fail 停 256-refiner 路线。
> `stop_rule:` 一次试点（≤90 分钟）；不调 coarse、不调同配置 epoch；若 <30% 停该路线并改多尺度/反馈；教师 A3u 62.5% 仍是上限参照。
> 成本：0 采集；256 crop Florence 特征缓存 ~100s + 4 折 pointer 训练 ~1 分钟；预算约 26/600 分钟。

## 1. 数据与评估（无泄漏）

- audit：216 行，4 个 task 组 LOOCV；测试折使用 `m208_pointer_distillation.json` 中该行 out-of-fold `coarse_px`（M208 已保存）作为 refiner 输入中心；
- refiner 训练（折内）：audit 训练折 182→（排除测试组）用 `rect_img` 中心 + 确定性 offset∈[-100,100]²（图像坐标，seed 20261216）构造 256 crop；
  m1d_train 1102 行按前缀+screenshot 排除测试组，用 GT 点击 `params` 映射到图像坐标 + 同分布 offset 构造 256 crop（全部目标在 crop 内）；
- **不混合教师 A3u 偏移**；教师 A1/A3u 仅作评估参考（不用于 M209 训练），排除标签噪声；
- 测试：
  - `cascade`：M208 coarse_px 处裁 256 → 学生 refiner → 映射回全图 → 命中判据仍为落 `rect_img` 内；
  - `oracle-inside`：教师 A1 处裁 256 → 学生 refiner → 命中；分母只取 **目标中心在 256 crop 内** 的 audit 行（M208 统计 n=147/216，必然上限 68%）；
    另报 raw oracle（全 216）与 `target_inside` 比例、目标在 student crop 内比例（M208 coarse 对 174/216 中心距 ≤120）。
- 模型/超参：与 M208 完全相同（Pointer d=192，80 epoch，batch256，lr1e-3 wd1e-4，seed 20261216），仅 crop 尺寸与监督改变。

## 2. 判据（锁定）

| 4-group LOOCV（216 行） | 判定 |
|---|---|
| **cascade ≥50%** 且 **oracle-inside ≥70%** | 强通过：256-refiner 补上瓶颈，cascade 接近教师 62.5% |
| cascade 30–50% | partial：记录 refiner 条件命中（目标在 crop 内时）与失败行，下一步多尺度/反馈 |
| **cascade <30%** | fail：停 256-refiner 路线，不再调同配置 |

## 3. 边界

- 只评估 refiner/cascade；coarse 是 M208 out-of-fold 预测（同一 4 组折）；不重训 coarse、不调阈值；
- 训练监督使用 GT，评估冻结 216 行（与教师同口径）；256 crop 在图像边角会被 clamp，目标相对坐标按实际 crop 原点算；
- 若学生 coarse 中心离目标 >128px，256 crop 物理上装不下目标，cascade 必 miss（M208 实测 174/216 在 ±120 内）；
- 单 QGIS、4 组、n=216；仅内部方法筛选；部署参数同 M208 ≈130M；非闭环。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：只换 refiner 为 256crop(3×)+纯 GT 监督（audit 训练折中心 + m1d GT，offset±100）；复用 M208 coarse 预测；强通过 cascade ≥50% 且 oracle-inside ≥70% |
