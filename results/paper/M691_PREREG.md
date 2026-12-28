# M691 预注册（M687 最佳 crop 模型全屏滑窗定位评估——blocking-instrument；0 训练/0 采集）

> 日期：2026-12-29（M690 web 数据负结果后回到 M687 最佳 197,360 参数模型；测量 crop 模型 → 2560×1440 全屏定位差距）
> - `experiments/computer_use/m691_fullscreen_sliding_eval.py`：
>   1. 加载 M687 checkpoint `policy_gui_ground_m687_crop_v5.pt`（GuiGroundV5 197,360 参数，vocab80；冻结，不训练不调参）。
>   2. 数据：合并 M679+M683+M685+M686 真实截图与标注（与 M687 同）；**holdout_apps SumatraPDF 全部 6 张截图**（M679 main/page2/open_dialog、M683 zoom_in、M686 zoom_out/single_page）上所有词表匹配标注；**train sanity** 从 train_apps 选 8 张截图（Writer/Calc/VLC/NPP 混合，确定性选）所有匹配标注。
>   3. 全屏滑窗：512×288 窗口在 2560×1440 上滑窗，主 stride **128×96**（17×13=221 窗口/屏），holdout 另加 stride **64×48**（33×25=825 窗口/屏）；每窗口模型输出 [V,72,128]，对目标词通道映射到全屏 640×360（4px cell）热图并逐 cell 取 max；对每个标注取该词全屏热图全局 argmax cell 中心作为预测点击，命中=落在 GT 框内；报告 top1-in-box 命中率、随机面积下界（框面积/屏面积）、中心预测先验（屏中心是否在框内）、按 app/词/屏统计、耗时。
>   4. 对比：M687 crop-oracle holdout 42/333=12.61%（随机 1.97%）。
> - **判定**：`691-ok` = 全屏滑窗评估 + JSON/MD + check_status_numbers；0 训练/0 采集；不触碰 GIMP/QGIS；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 1. 边界
- 仅评估：0 训练/0 采集/不调参；GIMP/QGIS 不触碰；不宣称 10¹⁰。

## 2. 判定
- **691-ok**：全屏滑窗评估 + JSON/MD + check_status_numbers；**partial**：缺项。
