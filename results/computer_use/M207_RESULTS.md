# M207 结果：高分块 ViT + GPT2 词嵌入 + 1102 GT 蒸馏仍失败——cascade **3.2%**（<30%），停止 ViT-224+MLP 路线

> 日期：2026-12-16　预注册：`M207_PREREG.md`（强通过 cascade ≥50% 且 oracle refiner ≥55%；partial 30–50%；fail <30%）
> 成本：**0 采集**；tiled 特征缓存 103s + 4 折小头训练（重跑 0.4 min）；今日训练预算 **17.3/600 分钟**

---

## 1. 结果（216 行真实 QGIS 冻结集，4 个 task 组 leave-one-task-out）

| 指标 | M206（ViT-224 整图/裁剪 + BoW） | **M207（tiled 4×2/2×2 + GPT2-wte + 1102 GT）** | 教师参考 |
|---|---|---|---|
| coarse-only hit | 1.9% | **1.4%** | A1 43.1% |
| oracle-crop refiner hit | 8.3% | **3.7%** | — |
| **cascade hit** | **5.1%** | **3.2%** | A3u **62.5%** |

逐 task 组（n=34/34/74/74）cascade：2.9% / 0.0% / 4.1% / 4.1%，全部远低于 30%；oracle refiner 2.9% / 0.0% / 4.1% / 5.4%。
数据：audit 216 + m1d GT 1102（折内排除测试组 prefix/screenshot，训练 GT 920–1102，refiner 有效 jitter 769–929）；GPT2 wte 220 条指令 768 维；
全图 4×2 tile = 6912 维、512 裁剪 2×2 tile = 3840 维，ViT 86M + GPT2 wte 38.6M + 头 ~1.5M (~126M)。

## 2. 判定与归因

- 预注册判据 **fail**（cascade <30%）；按 stop rule：**停止 frozen ViT-224 + MLP 路线**，不再加 epoch/扫特征。
- M207 相对 M206 **没有改善**（3.2% vs 5.1%，oracle refiner 3.7% vs 8.3%），说明失败不只是“输入 224 太小/数据少/BoW 无语义”：
  1. 冻结 ImageNet ViT 的 tile CLS 与指令向量简单 concat 给 MLP，**没有跨模态空间注意力/指针机制**；即使看到包含目标的高分 tile，头也无法把指令与局部空间位置绑定；
  2. 教师 A3u 的输出是 2B 模型 Qwen2-VL 解码器经过预训练 UI grounding 后的点，**行为/表示无法只靠坐标回归头从通用视觉特征里蒸馏出来**；
  3. m1d GT 点击混入（真实 clicks）与教师点混合监督也未救；MLP 输出接近先验区域（均值 (545,375)/(672,422)），大量样本未击中。
- 边界：216 行/4 task 组、单 QGIS；teacher 仅缓存点；冻结 ViT 224/分块；头仅 MLP；结果不能证明所有 10⁸ 蒸馏不可行，但足以关闭这条具体架构路线。

## 3. 下一步（`M208`，换架构而非调参）

按预注册切换：**不再用冻结 ImageNet ViT+MLP**。候选新架构（一次预注册选一个）：
- **方案 A：Florence-2-base（232M，已缓存）当指针/回归学生**：用其 768 视觉编码器 + BART 文本编码，外接**pointer/heatmap 头**（不用自由生成 loc-token），
  在修正 rect 的 1102 GT + 216 教师点上训练；768 输入/active-zoom 裁剪（512→768 放大）保留文字细节；
- **方案 B：跨模态候选/区域注意力**（若保留 10⁸ 级 ViT）：对 4×2 tile 做指令条件 cross-attention/pointer，而非 concat-MLP；
- **方案 C：回到环境候选但用真正语义文本编码器**（GPT2/Florence BART 句子嵌入 + 候选裁剪 ViT），并在真实 QGIS 上用语义反馈（目标窗口/内容校验）而非“任意新窗口”；
- 先用已有 216 冻结集 + 4 组 LOOCV 判据（cascade ≥30% partial / ≥50% strong，oracle ≥55%），仍 <30% 则该架构也停；**M207 同配置不再跑**。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | M207 tiled ViT+GPT2 wte+1102 GT 蒸馏仍失败：cascade 3.2%、oracle 3.7%、coarse 1.4%（教师 43.1/62.5%）；关闭冻结 ViT-224+MLP 路线，下一步换指针/跨模态注意力/强语义编码架构 |
