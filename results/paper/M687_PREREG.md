# M687 预注册（crop v5：更宽 CNN ~0.2M 参数 + 光照/噪声/模糊/±10% 尺度抖动增强；35 epochs；1 训练 ≤90min；0 采集）

> 日期：2026-12-28（M685/M686 数据扩容后 holdout plateau ~6.6-6.9%、train 59%；55k 参数远未用满 10⁸ 预算；本步测试容量+增强杠杆）
> - `experiments/computer_use/m687_crop_v5_capacity_aug.py`：
>   1. **数据**：合并 M679+M683+M685+M686（77 截图 / 1876 train_apps 匹配标注 / 111 holdout SumatraPDF 匹配标注；词表 train_apps top 80 过滤角落捷径，口径同 M685/M686，不用 holdout 标签）。
>   2. **模型**：`GuiGroundV5`（更宽 CNN：3→32 s2 → 64 s2 → 96 s1 → 128 s1，stride4 → 128×72 特征 + per-word 80 通道 1×1 热图头；参数量 ~20 万 <10⁸）。
>   3. **增强/训练**：随机偏移原生裁剪 + **±10% 尺度抖动**（裁剪窗口随机 0.9–1.1× 后插值回 512×288，GT 框按比例缩放）+ 亮度 0.8–1.2 + 对比度 0.8–1.2 + 高斯噪声 σ=0.02 + 3×3 模糊 p=0.2；35 epochs、每 epoch 最多 1400 标注、batch32、Adam lr1e-3、pos_weight20、seed0；1 次训练 ≤90min。
>   4. **评估**（固定协议同 M686）：holdout SumatraPDF 全部匹配标注 ×3 随机偏移 512×288 裁剪 top1-in-box（随机面积下界、命中词）；train_apps 抽样 400×3 sanity；对比 M686（holdout 22/333=6.61%，train 59.25%）。
> - **判定**：`687-ok` = 训练+评估+JSON/MD+check_status_numbers；若仍 plateau → 记录容量/增强未破跨应用负边界，下一步考虑真实域随机化合成/预训练骨干。0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 1 次训练 seed0 ≤90min；holdout 仅评估不调参；0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **687-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
