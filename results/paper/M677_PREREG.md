# M677 预注册（程序化非画布 GUI 合成渲染器 + ≤10⁸ screenshot-only 控件定位模型；1 次训练 ≤90min；0 采集）

> 日期：2026-12-28（M676 已建 13 真实截图/890 UIA 标注框与 Qwen3-VL-8B 零样本 0/40 基线；本步训练专用小型 screenshot-only 定位模型，向 10⁸ 通用 GUI 策略迈出学习闭环第一步）
> - `experiments/computer_use/m677_synth_gui_ground.py`：
>   1. **程序化合成渲染器**（离线 PIL，512×288 RGB 画布，16 比例）：随机主题（亮/暗/蓝/绿/灰）、菜单栏、菜单下拉、对话框、按钮/输入框/复选/列表/标签、随机位置/颜色/字号/中英文控件标签（固定词表 ~24 个中英文常见控件词：文件/编辑/查看/插入/格式/工具/表格/窗口/帮助/取消/确定/保存/打开/打印/关闭/设置/搜索/新建/属性 + File/Edit/View/Insert/Format/Tools/Help/Cancel/OK/Save/Open/Print/Close/Settings/Search/New/Properties… 去重后 V 个词）；每张图 8–16 个带框控件，精确记录 `(text, role, box)`；train 3000 张、holdout 500 张，图像与标注 manifest 写入 `artifacts/computer_use/m5v/synth_gui/m677/`（gitignored），每样本固定一条目标指令 `"Click the '<text>' <role>"`（train 按词表均衡采样）。
>   2. **模型（<10⁸ 参数）** `GuiGroundNet`：4 层 stride2 CNN 编码器（512×288 → 32×18 特征，通道 24/32/48/64）+ 指令词 Embedding(词表,32) 广播拼接 → 3×3 conv 64→1 热图（32×18 logits）；目标 = GT 控件中心 cell 的高斯热图（σ=1.0 cell）；BCEWithLogitsLoss，Adam lr 1e-3，batch 64，25 epochs，seed0；GPU fp32；记录参数量/训练秒/损失。
>   3. **评估**：① 合成 holdout 500 条 top1-in-box 命中率（argmax cell 中心映射回 512×288 落在 GT 框内）；② **真实非画布应用 held-out 泛化**：把 M676 的 13 张 2560×1440 截图 resize 到 512×288（GT 框 ×0.2），对其中控件文本匹配词表的全部标注（按 M676 apps 分组：train_apps={LibreOffice Writer/Calc, Notepad++, VLC}，holdout_apps={SumatraPDF, Explorer}）做 top1-in-box 命中率；同时报告随机框面积占比下界（平均 GT 面积/画布面积）；不调参/不用真实数据训练。
> - **判定**：`677-ok` = 合成数据集+训练完成+checkpoint+合成与真实评估+JSON/MD+check_status_numbers；验收参考（不强制停止）：合成 holdout top1-in-box ≥0.70 且真实 holdout > 随机下界 2×；若真实泛化接近 0 → 如实记录域差距负边界。1 次训练 ≤90min；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 仅离线合成渲染 + 1 次训练（seed0，无超参搜索）；真实应用截图仅评估（不训练/不调参）；0 采集；不宣称 10¹⁰ 或通用 GUI 已解。

## 2. 判定
- **677-ok**：渲染器 + 训练 + 评估 + JSON/MD + check_status_numbers；**partial**：缺项。
