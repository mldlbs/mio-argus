# M692 预注册（全屏滑窗聚合校准评估：raw max vs 词 softmax / margin / 均值 / 最佳窗 margin；0 训练/0 采集）

> 日期：2026-12-29（M691：M687 模型全屏 raw-logit max 聚合 holdout SumatraPDF 2/111=1.80%，train 74.36%；crop-oracle holdout 12.61%；本步测试指令条件校准能否抑制跨应用多窗假峰）
> - `experiments/computer_use/m692_fullscreen_aggregation_calibration.py`：
>   1. 冻结 M687 `GuiGroundV5`（197,360 参数，vocab80）；同一评估屏幕与滑窗（stride 128×96，512×288 窗，2560×1440 屏）：holdout SumatraPDF 6 截图/111 标注 + train 8 截图/351 标注。
>   2. 每窗模型输出 logits [V,72,128]；对目标词通道各聚合方法：
>      (a) `raw_max`：原 logit 全屏 max（M691 基线）；
>      (b) `prob_max`：每 cell 80 词 softmax 后目标词概率全屏 max；
>      (c) `margin_max`：目标词 logit − 同 cell 最大其他词 logit（用 top2 向量化）全屏 max；
>      (d) `prob_mean`：softmax 概率全屏重叠窗均值（sum/count）；
>      (e) `best_window_margin`：每窗窗口级 margin=目标词窗内峰 logit − 其他词窗内峰 logit，取 margin 最大窗内目标词 argmax cell。
>      预测点击 cell 中心（4px）→ 命中=GT 框内；报告各方法 holdout/train top1-in-box、随机面积下界、命中词、耗时。
>   3. 对比 M691 raw_max holdout 2/111=1.80%、train 261/351=74.36%。
> - **判定**：`692-ok` = 5 种聚合评估 + JSON/MD + check_status_numbers；0 训练/0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 仅评估（0 训练/0 采集/不调参）；GIMP/QGIS 不触碰；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **692-ok**：5 方法评估 + JSON/MD + check_status_numbers；**partial**：缺项。
