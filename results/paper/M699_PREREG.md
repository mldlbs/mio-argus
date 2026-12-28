# M699 预注册（离线通用 OCR RapidOCR 全屏文字候选框定位评估——blocking-instrument；0 训练/0 采集）

> 日期：2026-12-29（M698 证实 crop 路线平台 ~12% 且 M691 全屏滑窗 holdout 仅 1.8%；本步检验 H' 允许的 generic OCR 输入能否把 2560×1440 全屏 instruction-conditioned 定位提升到可用水平，决定是否投资 OCR 候选框+学习排序/闭环路线）
> - `experiments/computer_use/m699_rapidocr_fullscreen_eval.py`（system python，`rapidocr_onnxruntime` 离线）：
>   1. 探针：加载 `RapidOCR()`，记录包内 onnx 模型文件与大小；离线识别 1 张真实 2560×1440 截图，记录检测框数/文本样例/耗时。
>   2. 评估屏幕（与 M691 完全同选择）：holdout SumatraPDF 6 截图（M679+M683+M686，旧 vocab80 匹配 111 标注）；train sanity 8 截图（确定性每 (app,set) 首个，M691 同款：Calc/Writer 各 4，351 标注）。
>   3. 每屏运行 RapidOCR 获取文本框（4 点框）+ 文本 + 置信度；每标注 norm_label 规范化词，与 OCR 文本比较：**strict** = norm_label(ocr) 去空白大小写不敏感相等；**loose** = strict 或 互相子串包含。匹配多个框时 top1 = OCR 置信度最高（并列取面积大者），另报 oracle（任一匹配框中心在 GT 框内）与 coverage（有匹配标注占比）与 conditional hit（coverage 内命中率）；命中 = 点击框中心落入 GT 框；报告整体 top1-in-box、chance area、per app/label、每秒/每屏框数与 OCR 耗时。
>   4. 对比：M691 滑窗 raw_max holdout 2/111=1.80%、train 261/351=74.36%；M687 crop-oracle holdout 42/333=12.61%。
> - **判定**：`699-ok` = 离线探针 + 全屏定位评估 + JSON/MD + check_status_numbers；0 训练/0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。若 holdout overall ≥10%（显著高于滑窗 1.8%）且耗时合理 → 下一步 OCR 候选框+学习排序/反馈闭环；若 <5% 记录负边界并分析 OCR 漏检/中文识别。

## 1. 边界
- 仅评估/probe（0 训练/0 采集/离线）；不改动屏幕内容；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **699-ok**：probe+eval+JSON/MD+check_status_numbers；**partial**：RapidOCR 不可用/缺项。
