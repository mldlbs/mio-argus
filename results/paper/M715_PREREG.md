# M715 预注册（冻结 M687 全屏滑窗定位在 M696 20 张新截图的零样本评估——blocking-instrument；0 训练/0 采集）

> 日期：2026-12-29（M714：M687 对 M696 新屏 crop-oracle 零样本 75.00%/unique 79.42%；本步测量同一模型在全屏 2560×1440 滑窗下能否保持，对比 M691 legacy holdout 1.80%）
> - `experiments/computer_use/m715_fullscreen_sliding_m696.py`（离线；0 训练/0 采集）：复用 M691 冻结 M687 `GuiGroundV5` 滑窗评估：2560×1440，512×288 窗，stride 128×96（221 窗/屏），每窗目标词 logits 映射 640×360（4px cell）全屏 max 热图，全局 argmax 点击，命中=GT 框内；数据 M696 20 屏旧 vocab80 匹配 140 标注（Impress 62/Draw 57/VLC 9/SumatraPDF 6/NPP 5/Obsidian 1；unique 115/dup 25）；报告 overall/by app/unique-dup/chance area/耗时；对比 M691 legacy holdout 2/111=1.80%、M714 crop-oracle 同 M696 屏幕 315/420=75.00%；输出 `m715_fullscreen_sliding_m696.json` + MD；判据 `715-ok` = 评估+JSON/MD+check_status_numbers；不宣称 10¹⁰。

## 1. 边界
- 仅评估（0 训练/0 采集/离线；冻结模型不调参）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **715-ok**：评估+JSON/MD+check_status_numbers；**partial**：缺项。
