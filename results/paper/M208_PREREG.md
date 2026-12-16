# M208 预注册：**Florence-2 视觉空间特征 + 跨模态 pointer 头**（换架构，不再 frozen ViT-224+MLP）

> 日期：2026-12-16（今日训练预算 17.3/600 分钟；0 采集）
> 背景：`M206`/`M207` 连续失败（cascade 5.1% / 3.2%，教师 A3u 62.5%）；按 `M207` 预注册 **停止 frozen ViT-224+MLP** 路线。
> 本步换两个架构要素：① 用 **Florence-2-base 的 768 输入视觉空间 token（24×24×768，冻结）** 替代 ImageNet ViT-224 CLS；
> ② 用 **跨模态 pointer 头**（指令 query 对 576 个空间 token 做 attention + 软坐标 + 残差回归），不是 concat-MLP 回归。
> `expected_delta:` 同一 216 冻结 QGIS 行、4 个 task 组 LOOCV；cascade 从 3.2% 提到 **≥30%（partial）**；
> 强通过 ≥50% 且 oracle-crop refiner ≥55%；若仍 <30% ⇒ 停该架构并记录（不再追加同一配置）。
> `stop_rule:` 一次试点 ≤90 分钟；不做同配置加 epoch/调特征；teacher 仍用缓存 A1/A3u 点；额外 GT 用修正 rect 的 1102 m1d_train。
> 成本：0 采集；Florence 768 视觉特征提取（批量，预计 ~1 分钟）+ 4 折 pointer 头训练（GPU ~数分钟）；预算约 25/600 分钟。

## 1. 学生架构（部署参数 ~10⁸ 量级）

- **视觉编码（冻结）**：Florence-2-base 的视觉塔 + `_encode_image` 输出（768 输入；screenshot 整图或 512 crop 直接 resize 768），
  去掉第一个 `spatial_avg_pool` token，保留 **24×24=576 个 temporal_avg_pool 空间 token，每 token 768 维**；
  用固定随机矩阵把 768 维投影到 **128 维**（seeded Gaussian/JL，只降存储/计算，不改空间分辨率）后缓存；
- **文本 query**：GPT2 输入词嵌入 `wte`（38.6M 冻结，同 M207）对 instruction token 取均值 → 768，经 `q_proj` → 192；
- **Pointer 头**（可训练，约 0.25M/个）：`k_proj,v_proj(128→192)`；`logits_t = <q,k_t>/√192`（576 个空间 token）；
  - attention softmax 后算加权空间期望坐标 `c_soft = Σ p_t · grid_t`（grid 为 24×24 cell 中心归一化坐标）；
  - 残差回归 `res = MLP([context, q])` → 微调坐标 `c = c_soft + 0.05*tanh(res)`；
  - 损失：cell 交叉熵（目标归一化坐标落 24×24 cell）+ smooth-L1(β=0.02) 对最终坐标；
  - 训练：Adam lr1e-3 wd1e-4，80 epoch，batch 256，seed 20261216（不调超参）。
- **coarse 头**：输入整图 Florence 空间 token（576×128）+ 指令 → 归一化全图点；监督 = 教师 A1 点（216 audit 训练折）+ GT 点击（m1d_train 过滤折）。
- **refiner 头**：输入以 coarse 点为心的 512×512 裁剪（resize 768）Florence 空间 token + 指令 → 裁剪内相对点；
  监督 = 教师 A3u 相对坐标（216 audit 训练折，裁剪中心=教师 A1）+ m1d GT jitter 裁剪（1102，按 M207 同确定性偏移、valid_rel only）。
- **cascade**：学生 coarse 点 → 512 crop → 学生 refiner → 全图点；命中判据同前（落 `rect_img`）。
- **折**：4 个 task 组 leave-one-task-out；训练时排除同前缀/同 screenshot 的 m1d_train；216 行冻结集评估。

## 2. 判据（锁定）

| 4-group LOOCV（216 行） | 判定 |
|---|---|
| cascade **≥50%** 且 oracle-crop refiner **≥55%** | 强通过：10⁸ 级 pointer 架构成功蒸馏 2B active-zoom 行为 |
| cascade **30–50%** | partial：有蒸馏信号；记录 coarse/refiner 贡献，下一步数据/闭环升级 |
| cascade **<30%** | fail：停该架构，不再同配置加 epoch；记录结构边界并考虑换任务/更强预训练 VLM/新数据采集 |

## 3. 边界与风险

1. Florence-2-base 完整模型 232M 用于特征提取，但部署学生 = **视觉塔+投影（冻结）+ GPT2 wte（冻结）+ pointer 头**；
   实际参数计数在结果中报告（若 >1e8 如实记，但为 10⁸ 量级）；
2. 空间 token 仍来自 768 输入：全图 QGIS 文字 ~6px 对 coarse 仍难；crop 512→768 放大 1.5× 给 refiner；
3. 教师标签仅点（无 logits）；1102 GT 与教师分布混合；216 行仅 4 task 组；
4. 结果仅内部方法筛选，非对外主张；非闭环。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：Florence-2 768 空间 token(24×24×768→128)+GPT2 wte query+跨模态 pointer 头（soft-argmax+残差），4 组 LOOCV；cascade ≥50% 强/30–50% partial/<30% 停架构 |
