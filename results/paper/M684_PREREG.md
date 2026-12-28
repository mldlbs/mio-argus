# M684 预注册（合并 M679+M683 真实标注训练 crop 模型 v2：词表 ~80 过滤捷径 + 20 epochs + 原生 512×288 随机偏移裁剪；1 次训练 ≤90min；0 采集）

> 日期：2026-12-28（M682 crop 首次非捷径真实信号：holdout SumatraPDF 17/336=5.1%，train 46%；M683 新状态迁移 12/48=25%）
> - `experiments/computer_use/m684_merged_crop_v2.py`：
>   1. **合并数据**：M679（34 截图/2533 标注）+ M683（16 截图/283 标注）=50 截图/2816 标注；词表从 train_apps 合并标注规范化后选 top **80**（count≥2，排除 系统/最小化/还原/关闭/最大化/关闭窗口 及 关闭*；不用 holdout 标签选词）。
>   2. **训练样本**：所有 train_apps（Writer/Calc/Notepad++/VLC）匹配标注随机偏移 512×288 原生 1:1 裁剪（每 epoch 最多 1000 标注，单裁剪/标注）；holdout_apps={SumatraPDF, Explorer, Obsidian, FreeCAD} 不训练。
>   3. **模型/训练**：`GuiGroundV2(vocab=80)`（共享 CNN stride4 cell=4px + per-word 80 通道热图头，~6 万参数 <10⁸），从头训练 **20 epochs**、batch32、Adam lr1e-3、pos_weight20、seed0；不超参搜索。
>   4. **评估**：① holdout_apps SumatraPDF 全部词表匹配标注 ×3 随机偏移裁剪（含 M679 main/page2/open_dialog + M683 zoom_in）top1-in-box 命中、命中词分布、随机面积下界；② train_apps 抽样 400 标注 ×3 裁剪 sanity（过拟合检查）；对比 M682（holdout 5.1%，train 46%）。
> - **判定**：`684-ok` = 训练+评估+JSON/MD+check_status_numbers；期望 holdout 命中较 M682 提升且非捷径；1 次训练 ≤90min；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 1 次训练 seed0；holdout 仅评估不调参；0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **684-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
