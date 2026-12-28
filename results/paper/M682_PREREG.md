# M682 预注册（原生像素 512×288 裁剪 screenshot-only 真实控件定位：过滤角落模板标签词表 + 随机偏移裁剪；1 次训练 ≤90min；0 采集）

> 日期：2026-12-28（M680/M681 全屏缩至 1024/1280 后文字 ~5px 不可读，模型塌缩到关闭按钮/系统图标角落捷径；本步用原生 1:1 像素裁剪保留真实字号并过滤角落模板标签）
> - `experiments/computer_use/m682_native_pixel_crop_grounding.py`：
>   1. **词表**：从 M679 train_apps 标注规范化文本选高频 top **60** 标签（count≥3），**排除角落/标题栏轨迹捷径标签** {系统, 最小化, 还原, 关闭, 最大化, 关闭窗口} 及以“关闭”开头标签；holdout（SumatraPDF/Explorer）标签不参与选词。
>   2. **原生像素裁剪**：在 M679 2560×1440 截图上取 512×288 裁剪（1:1 像素不缩小）；训练每 epoch 随机抽取最多 800 个 train_apps 匹配标注，每个随机选择裁剪原点使目标框完整落在裁剪内（随机偏移，不总居中），GT 框平移为裁剪坐标；测试对 holdout SumatraPDF 与 train_apps 各匹配标注生成 3 个确定性随机偏移裁剪，命中=argmax cell 中心落 GT 框内；随机面积下界=框面积/(512×288)。
>   3. **模型**：`GuiGroundV2(vocab=60)`（共享 CNN stride4 → 128×72 热图 cell=4px；per-word 60 通道 1×1 头；~5.7 万参数 <10⁸），从头训练；Adam lr1e-3、batch32、pos_weight20、**15 epochs**、seed0；不超参搜索。
>   4. **评估**：① 真实 holdout_apps SumatraPDF 裁剪 top1-in-box（全部词表匹配标注×3 裁剪）；② train_apps 匹配标注抽样 300×3 裁剪 top1-in-box（过拟合/学习 sanity）；报告总体/按 app/随机下界/命中样本词分布；若 holdout 仍 0 或仅固定模板捷径 → 如实记录负边界。
> - **判定**：`682-ok` = 训练+评估+JSON/MD+check_status_numbers；期望信号：holdout 裁剪命中 >随机下界且命中词多样（非单一角落标签）；1 次训练 ≤90min；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 仅 M679 现有真实标注 + 离线裁剪；1 次训练 seed0；holdout 仅评估不调参；0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **682-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
