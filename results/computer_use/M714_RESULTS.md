# M714 结果：冻结 crop 模型对 M696 20 张新截图零样本泛化 **714-ok（blocking-instrument；0 训练/0 采集，4.2s）**——M687（从未见过 M696）总体 **315/420=75.00%**（unique 274/345=79.42%）；按 app：Impress 152/186=81.72%、Draw 128/171=74.85%、VLC 24/27=88.89%、SumatraPDF 新状态 8/18=44.44%、NPP 3/15=20.00%、Obsidian 0/3；M698/M702（训练含 M696 train 截图）83.57%/83.33% 对照；SumatraPDF 新状态 M702 dedup 0/18 崩塌

> 日期：2026-12-29（M713 live 套件 v2 后评估 screenshot-only crop 路线对全新真实屏幕/新状态/未见应用的诚实泛化；预注册 `M714_PREREG.md`）
> 成本：0 训练/0 采集；离线 eval 4.2s；冻结 checkpoint 不调参。

## 1. 设置（`experiments/computer_use/m714_frozen_crop_zeroshot_m696.py` → `results/computer_use/m714_frozen_zeroshot_m696.json`）
- 数据：M696 20 张新截图，旧 vocab80 匹配 **140 标注**（Impress 62/Draw 57/VLC 9/SumatraPDF 6/NPP 5/Obsidian 1；unique 115 标注/345 裁剪，重复 25/75），每条 3 固定随机偏移裁剪（RandomState(714)）=**420 裁剪**；chance 面积 0.009629。
- 模型：冻结 M687（77 屏/1876 train，**未见过任何 M696 截图/标注**，真正零样本）；M698（97 屏/2009 train，含 M696 train-app 截图，Sumatra M696 仍 holdout）与 M702（dedup 1616 train，含 M696 train-app）作为“见过 M696 train 截图”对照（明确非零样本）。

## 2. 结果
| 模型 | 总体 420 | unique 345 | Draw 171 | Impress 186 | VLC 27 | Sumatra 新状态 18 | NPP 15 | Obsidian 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **M687（零样本 M696）** | **315/420 = 0.7500** | **274/345 = 0.7942** | 128/171=0.7485 | 152/186=0.8172 | 24/27=0.8889 | 8/18=0.4444 | 3/15=0.2000 | 0/3=0.0 |
| M698（含 M696 train） | 351/420 = 0.8357 | 303/345 = 0.8783 | 146/171=0.8538 | 168/186=0.9032 | 25/27=0.9259 | 9/18=0.5000 | 3/15=0.2000 | 0/3=0.0 |
| M702（含 M696 train, dedup） | 350/420 = 0.8333 | 296/345 = 0.8580 | 151/171=0.8830 | 171/186=0.9194 | 25/27=0.9259 | **0/18=0.0000** | 3/15=0.2000 | 0/3=0.0 |
- 结论：① **M687 从未见过 M696 截图，却在 20 张新屏 140 标注/420 裁剪上零样本 75.00%（unique 79.42%，chance 0.96%，78× chance）**——特别是未见训练应用 LibreOffice Impress 81.7%、Draw 74.9% 与 VLC 新状态 88.9%（同为 LibreOffice 视觉风格/旧词表中文菜单标签，crop-oracle 内定位可迁移）；② M698/M702 在这些已训练 M696 截图上更高（83.6%/83.3%），但对 holdout 新状态 SumatraPDF：M687 零样本 44.4%、M698 50.0%、M702 dedup **0/18 崩塌**（与 M702 legacy holdout 9.09% 低一致，去重训练损害跨应用新状态）；③ 说明历史 legacy holdout 12.61% 受 96/111 重复网格 GT 污染严重，**crop-oracle 口径下 M687 对相似风格新屏零样本可达 ~75–79%**；但 NPP 新屏 20%、Obsidian 0/3、SumatraPDF 新状态 44% 表明跨应用风格差异仍是瓶颈；④ 这是 crop 附近（oracle crop）指标，不是全屏点击 grounding。
- 诚实边界：M696 标注只覆盖旧词表匹配的 140/1050；M698/M702 非零样本；crop-oracle 非全屏；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M715，blocking-instrument；0 训练/0 采集）
- **M687 全屏滑窗定位在 M696 20 张新截图的零样本评估**：复用 M691 全屏滑窗（2560×1440，512×288 窗，stride 128×96→221 窗/屏；raw_logit max 聚合；全局 argmax 点击；命中=在 GT 框内），评估 M696 20 屏 140 匹配标注，报 overall/by app/unique-dup/chance，对比 M691 legacy holdout 2/111=1.80% 与 M714 crop-oracle 75.00%；检验“crop 零样本 75%”能否转化为全屏定位，或仍被多窗/全屏搜索压垮；耗时 ~15–25s；0 训练/0 采集。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M714：冻结 crop 模型 M696 新屏零样本泛化 **714-ok**（4.2s 0 训练/0 采集；M687 零样本 315/420=75.00%，unique 274/345=79.42%，Impress 81.7%/Draw 74.9%/VLC 88.9%/Sumatra 新状态 44.4%/NPP 20%/Obsidian 0% chance 0.96%；M698 83.57%/M702 83.33% 对照（含 M696 train）；M702 Sumatra 新状态 0/18 崩塌；下一步 M715 全屏滑窗 M696 评估） |
