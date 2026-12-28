# M701 预注册（OCR 召回抢救 sweep 2：3×3 分块 + 低阈值 box_thresh/text_score/unclip——blocking-instrument；0 训练/0 采集）

> 日期：2026-12-29（M700：1.5×/2×/2×2 分块未突破 RapidOCR 小字体召回（train strict 3.4–4.6%、loose 25–30%），但 conditional 命中 84.6%；本步做最后一次廉价 OCR 召回抢救——更细分块与更低检测/识别阈值）
> - `experiments/computer_use/m701_ocr_rescue_sweep.py`（system python，离线；同 M700 14 屏：holdout SumatraPDF 6 屏/111 标注 + train sanity 8 屏/351 标注）：
>   1. 变体（RapidOCR `__call__(img, box_thresh=..., unclip_ratio=..., text_score=...)`）：
>      - `native_low`：整屏 + 低阈值（box_thresh=0.3, text_score=0.3, unclip_ratio=1.8）；
>      - `tile2_low`：2×2 非重叠 1280×720 分块 + 低阈值；
>      - `tile3_native`：3×3 非重叠 ~853×480 分块，默认阈值（box_thresh=0.5, text_score=0.5, unclip_ratio=1.6）；
>      - `tile3_low`：3×3 分块 + 低阈值（并尝试把 det postprocess thresh 0.2，失败忽略）。
>   2. 每变体统计：秒/屏、框/屏；strict/loose coverage、top1、conditional、oracle，分 holdout 全体/唯一子集（n=12）/dedup_first（n=17）与 train 全体/去重子集（n=295/323）；与 M700 最佳（tile2_native train loose coverage 30.2%、top1 6.55%）对比。
>   3. 输出 JSON/MD；0 训练/0 采集；原数据集不改；不触碰 GIMP/QGIS；不宣称 10¹⁰。
> - **判定**：`701-ok` = 4 变体评估 + JSON/MD + check_status_numbers；若 train strict coverage ≥60% 且 conditional ≥70% → OCR 路线可行，下一步构建 OCR 候选框+学习/规则排序全屏 grounding；若 best train strict <30% 或 loose <50% → 记录 OCR 路线边界（当前离线 RapidOCR 不适合密集小字体 UI），下一轮转去重 GT 后重训 crop 模型诚实评测或 UIA/闭环 live 路线。

## 1. 边界
- 仅评估（0 训练/0 采集/离线）；不改原数据集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **701-ok**：4 变体+JSON/MD+check_status_numbers；**partial**：缺项。
