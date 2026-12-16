# M207 预注册：**高分辨率/tiled 10⁸ 学生 + 1102 GT + 预训练文本编码** 重试 2B A3u 蒸馏

> 日期：2026-12-16（今日训练预算 15.0/600 分钟；0 采集）
> 背景：`M206` 蒸馏失败（cascade 5.1%，oracle refiner 8.3%，coarse 1.9%；教师 43.1/62.5%）主要因 224 全图/裁剪 downscale、
> 仅 216 行、4 task 组、hashed BoW 无语义。本步按 M206 停止规则**改变输入分辨率/数据/文本编码**，不重复旧配置、不调同一特征。
> `expected_delta:` 4-task-group LOOCV（216 行冻结 QGIS）上 cascade 从 5.1% 提到 **≥30%**（partial），强通过 ≥50% 且 oracle-crop refiner ≥55%（M206 8.3%）。
> `stop_rule:` 一次试点（≤90 分钟）；cascade <30% ⇒ 停止 frozen ViT-224+MLP 路线，换 10⁸ 架构/任务框架；不在同配置加 epoch。
> 成本：0 采集；tile ViT 特征 + 特征 PCA/MLP 训练，GPU 约 5–10 分钟；今日预算约 25/600 分钟。

## 1. 学生与数据（改变三个变量）

1. **高分辨率 tiled 视觉编码**（不把 512 crop 缩成 224）：
   - 视觉学生：frozen ViT-base-patch16-224（86M）；
   - **全图 coarse**：1536×864 截图切 **4×2 块（384×432/块）**，每块 resize 224×224 → 8 个 CLS（8×768=6144 dim），保留 4× 局部放大；
   - **512 精修裁剪**：切 **2×2 块（256×256/块）**，每块 resize 224×224 → 4 个 CLS（4×768=3072 dim），不再 512→224 压扁。
2. **预训练文本编码**：本地缓存 GPT2 输入词嵌入 `wte`（38.6M，冻结），对 instruction token（截断 48）取均值 → 768 dim（替代 258 维 hashed BoW）；
   学生部署参数：86M ViT + 38.6M GPT2 wte + 小 MLP 头 (~1.5M) ≈ 126M（~10^8 量级；略高于 1e8 界限如实记）。
3. **训练数据加 1102 条 GT**：
   - 216 条 audit_manifest 教师标签（A1 粗点、A3u 最终点；用于 coarse/refiner 蒸馏）；
   - **1102 条 `m1d_train.json` 真实 QGIS 点击**（用修复后的 rect/params；点击点 `params` 映射到图像坐标）；
     折内**按 task 前缀 + screenshot 路径排除测试 task 的 m1d_train 行**（w27_r00/w27_r01/w26_v2_r00/w26_v2_r01 组间无泄漏）；
   - coarse 监督 = 教师 A1 点（216）+ GT 点击（其余）；
   - refiner 监督 = 教师 A3u 相对坐标（216，裁剪中心=教师 A1）+ GT 行按经验教师 A1 偏差分布采一个确定性偏移的 512 裁剪、目标 GT 点击相对坐标（1102，越界裁剪丢弃/记录）。
4. **折**：216 条按 **4 个 task 组 leave-one-task-out**（每组恰为测试折；M206 笔误 52 组已修正）；训练时排除同组/同截图 m1d_train。
5. **模型头**：coarse MLP 6912→128→128→2；refiner MLP 3840→128→128→2；ReLU/dropout0.2/Adam lr1e-3 wd1e-3，200 epoch，seed 20261216
   （与 M206 同优化预算，不额外调参）。评估口径与 M206 相同：最终点落 `rect_img` 内即 hit；报 4 折与总体、教师参考、误差。

## 2. 判据（锁定）

| 4-group LOOCV（216 行） | 判定 |
|---|---|
| cascade **≥50%** 且 oracle-crop refiner **≥55%** | 强通过：高分辨率 tiled 10⁸ 学生可蒸馏 2B active-zoom 行为 |
| cascade **30–50%** | partial：有蒸馏信号；记录 coarse/refiner 各自贡献，下一步再定数据/反馈升级 |
| cascade **<30%** | fail：停止 frozen ViT-224+MLP 路线，改 10⁸ 端到端视觉语言架构/任务框架（不再调此配置） |

## 3. 风险与边界

1. 输入分辨率提高但仍冻结 ImageNet ViT、无 UI/VLM 预训练；文本只取 GPT2 词嵌入均值（无上下文），语义有限；
2. m1d_train 真值混合教师标签：GT 点击点与教师最终点定义不同（前者真实标签、后者含误差），在结果中分开统计来源；
3. 216 冻结集仅 4 task 组，LOOCV 折间差异可能大；
4. 特征提取/结果缓存为 artifacts（gitignored）；重复运行结果写 JSON；仅用于内部方法筛选，不作对外主张。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | 预注册：tiled 4×2 全图 + 2×2 512 crop 高分辨率特征、GPT2 wte 文本编码、+1102 GT（折内去泄漏）、4 task 组 LOOCV；cascade ≥50% 强通过/30–50% partial/<30% 停路线 |
