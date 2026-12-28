# M700 预注册（OCR 预处理召回 sweep + GT 重复标注审计与冻结 M687 去重重评——blocking-instrument；0 训练/0 采集）

> 日期：2026-12-29（M699 离线 RapidOCR：train strict 覆盖仅 3.7%、loose 25.4%，conditional 命中 84.6%；holdout open_dialog 发现 96/111 标注为 24×重复列头 UIA 假象；本步解决 OCR 小字体召回与 GT 可信度两个阻塞）
> - `experiments/computer_use/m700_ocr_preprocess_gt_audit.py`（system python，离线）：
>   1. **OCR 预处理 sweep**（同 M699 14 屏：holdout SumatraPDF 6 屏/111 标注 + train sanity 8 屏/351 标注）：变体 `native`（基线）、`up15`（1.5× LANCZOS）、`up2`（2×）、`tile2_native`（2×2 非重叠 1280×720 分块原尺寸）、`tile2_up15`（分块放大 1.5× 后合并坐标）；每变体统计秒/屏、框数/屏、strict/loose coverage、conditional top1、overall top1、oracle；holdout 额外分 **overall / unique_subset**（该屏同 norm_label 仅出现 1 次）/ **dedup_first**（每屏同标签保留首次）；train 同样报告。
>   2. **GT 重复审计**：对 5 个数据集（M679/M683/M685/M686/M696）逐屏统计 n_anns、唯一 norm_label 数、重复标签标注 (−1)、重复最严重屏幕 top（dup_frac>0.1）；数据集汇总 dup_rate；列出 legacy holdout 111 标注中重复/唯一子集大小。
>   3. **冻结 M687 crop 模型去重重评**（0 训练）：按 M687 完全同协议重建 legacy holdout 111 标注×3 裁剪（RandomState(29)），加载冻结 `policy_gui_ground_m687_crop_v5.pt` 评估每裁剪命中，按标注是重复标签（同屏同标签>1）vs 唯一标签拆分命中；另报 dedup_first 子集命中率；与 M687 原 42/333=12.61% 对照。
>   4. 输出 JSON/MD；0 训练/0 采集；不修改原数据集（仅写审计 sidecar）；不触碰 GIMP/QGIS；不宣称 10¹⁰。
> - **判定**：`700-ok` = sweep + 审计 + 冻结重评 + JSON/MD + check_status_numbers；若 2×/分块使 train strict coverage ≥60% 且 conditional ≥70% → 下一步 OCR 候选框 + 学习/规则排序全屏 grounding 及闭环试点。

## 1. 边界
- 仅评估/审计（0 训练/0 采集/离线）；不改原数据集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **700-ok**：sweep+audit+reeval+JSON/MD+check_status_numbers；**partial**：缺项。
