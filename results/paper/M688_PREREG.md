# M688 预注册（crop v6：更大容量 CNN ~0.58M 参数 + 更强增强（尺度 0.85–1.15、旋转 ±3°、光照/噪声/模糊/量化）+ 40 epochs；1 训练 ≤90min；0 采集）

> 日期：2026-12-28（M687 容量+增强打破 plateau：197k 参数 holdout 6.61%→12.61%、train 59.3%→75.6%；仍仅用 10⁸ 预算 0.2%；本步沿此杠杆继续）
> - `experiments/computer_use/m688_crop_v6_capacity_aug.py`：
>   1. **数据**：同 M687 合并 77 截图 / 1876 train_apps 匹配标注 / 111 holdout SumatraPDF 匹配标注（词表 top 80 过滤角落捷径，不用 holdout 标签）。
>   2. **模型 `GuiGroundV6`**：3→48 s2（k5）→96 s2→128 s1→160 s1→160 s1 + per-word 80 通道 1×1 热图头，~58 万参数（<<10⁸）。
>   3. **更强增强/训练**：随机偏移原生裁剪 + 尺度抖动 **0.85–1.15**（插值回 512×288，GT 同步缩放）+ 亮度/对比 0.7–1.3 + 高斯噪声 σ=0.03 + 3×3 模糊 p=0.3 + 随机量化（posterize levels 24–64 p=0.2）+ 随机旋转 **±3°** p=0.3（GPU affine grid_sample，GT 中心同步旋转）；40 epochs、每 epoch 最多 1400 标注、batch32、Adam lr1e-3、pos_weight20、seed0；1 次训练 ≤90min。
>   4. **评估**（固定协议同 M686/M687）：holdout SumatraPDF 333 裁剪 top1-in-box（随机下界/命中词）；train sanity 1200 裁剪；对比 M687（holdout 42/333=12.61%，train 75.58%）。
> - **判定**：`688-ok` = 训练+评估+JSON/MD+check_status_numbers；若继续提升记录并规划更大容量/全屏滑窗/真实多应用；若停滞记录负边界。0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 1 次训练 seed0 ≤90min；holdout 仅评估不调参；0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **688-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
