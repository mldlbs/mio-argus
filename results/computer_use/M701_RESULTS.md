# M701 结果：OCR 召回抢救 sweep 2（tile3 + 低阈值） **701-ok（blocking-instrument；未突破，记录 OCR 路线边界）**——4 变体 train strict 覆盖仍 3.42–3.99%、loose 最高 **31.62%**（tile2_low），远低于 60%/50% 判据；holdout top1 均 5/111=4.50%、唯一子集 1/12=8.33%；0 训练/0 采集 345.5s

> 日期：2026-12-29（M700 预处理 sweep 无突破但 conditional 84.6%；本步做更细分块 3×3 + 低阈值最后一次抢救；预注册 `M701_PREREG.md`）
> 成本：**0 训练/0 采集**；eval 345.5s（CPU）；RapidOCR 离线；原数据集不改。

## 1. 结果（`experiments/computer_use/m701_ocr_rescue_sweep.py` → `results/computer_use/m701_ocr_rescue_sweep.json`）
| 变体 | 秒/屏 | 框/屏 | holdout loose 覆盖/top1 | holdout unique top1 | train strict 覆盖/top1/cond | train loose 覆盖/top1/cond/oracle |
|---|---:|---:|---:|---:|---:|---:|
| native_low | 2.99 | 58.1 | 0.9009 / 0.0450 | 0.0833 | 0.0342 / 0.0313 / 0.9167 | 0.2906 / 0.0570 / 0.1961 / 0.0684 |
| **tile2_low** | 5.22 | 77.6 | 0.9009 / 0.0450 | 0.0833 | 0.0342 / 0.0285 / 0.8333 | **0.3162 / 0.0655 / 0.2072 / 0.0712** |
| tile3_native | 7.97 | 77.8 | 0.9009 / 0.0450 | 0.0833 | 0.0342 / 0.0285 / 0.8333 | 0.2877 / 0.0541 / 0.1881 / 0.0741 |
| tile3_low | 8.38 | 86.4 | 0.9009 / 0.0450 | 0.0833 | **0.0399 / 0.0313 / 0.7857** | 0.2764 / 0.0484 / 0.1753 / 0.0712 |
- 与 M700 最佳对比：tile2_native train loose 覆盖 30.20%/top1 6.55%/oracle 7.41%；M701 最佳 tile2_low loose 覆盖 **31.62%**（+1.4pp）/top1 6.55%/oracle 7.12%——小幅提升但远未达判据（train strict coverage <30%、loose <50%）。
- 结论：**记录 OCR 路线边界**——离线 RapidOCR（PP-OCRv4 检测/识别）在 2560×1440 密集小字体 UI 上检测召回不足；预处理上采样/2×2/3×3 分块与降低阈值（box_thresh 0.3/text_score 0.3/unclip 1.8）均无法把 strict 覆盖提到 >4%、loose >32%；conditional 准确率高（strict 78–92%）但覆盖率过低，不能作为唯一全屏 grounding 输入。下一步按预注册换路：**M702 去重 GT 后重训 crop 模型诚实评测**（M700 发现训练集 915 条重复标签标注，M687 唯一标签 41.67% vs 重复标签 9.09%）。

## 2. 下一步（M702，1 训练 ≤90min；0 采集）
- **crop v11 去重训练**：合并 97 截图，旧 vocab80 固定 V=80；训练前按屏去重 **dedup-first**（同屏同 norm_label 只保留首次标注，去掉 UIA 网格重复副本；预计 train ~1700–2000），holdout {sumatrapdf,firefox,explorer,obsidian,freecad}；`GuiGroundV5(80)` 197,360 参数同 M687 协议 35ep batch32 lr1e-3 seed0 max1400 标注/epoch 温和增强。
- 评估：(a) legacy M687 holdout 111 标注/333 裁剪精确同裁剪，报 overall + 重复标签/唯一标签/dedup_first/non_first 拆分（对比 M687 42/333=12.61%、dup 27/297=9.09%、unique 15/36=41.67%、dedup_first 17/51=33.33%）；(b) 旧 vocab80 holdout SumatraPDF 全匹配 117 标注按屏 dedup-first 后×3 裁剪；(c) train sanity dedup 400 标注×3 裁剪；JSON/MD + checkpoint `policy_gui_ground_m702_crop_v11_dedup.pt`。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M701：OCR 召回抢救 sweep 2 **701-ok（未突破，记录 OCR 边界）**（native_low/tile2_low/tile3_native/tile3_low；train strict 覆盖 3.4–4.0%、loose 最高 31.62%，holdout top1 4.50%/unique 8.33%；0 训练/0 采集 345.5s；下一步 M702 去重 GT 训练诚实评测） |
