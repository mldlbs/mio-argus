# M693 预注册（正则化 crop v8：M687 197,360 参数架构 + Spatial Dropout p=0.2 + Adam weight_decay=1e-4 + 50 epochs；1 训练 ≤90min；0 采集）

> 日期：2026-12-29（M687 train sanity 75.6% vs holdout SumatraPDF 12.61% 严重过拟合；M692 排除聚合校准；本步测试正则化能否缩小泛化差距）
> - `experiments/computer_use/m693_regularized_crop_v8.py`：
>   1. 数据/评估完全同 M687：合并 77 截图/1876 train_apps/111 holdout SumatraPDF 匹配标注（vocab80 过滤捷径，不用 holdout 标签）；评估裁剪集按同 M687 协议（RandomState(29)：holdout 333、train sanity 1200）。
>   2. 模型：M687 `GuiGroundV5` 同架构（3→32 s2→64 s2→96 s1→128 s1 + per-word 80 通道头，197,360 参数），训练时 encoder 特征通道 **Spatial Dropout p=0.2**（整通道置零并 1/(1-p) 缩放，推理关闭）；Adam **weight_decay=1e-4**；50 epochs、每 epoch 最多 1400 标注、batch32、lr1e-3、seed0；温和增强同 M687（scale 0.9–1.1 + 亮度/对比 0.8–1.2 + 噪声 0.02 + 模糊 p=0.2）。
>   3. 评估：冻结后 holdout SumatraPDF 333 裁剪与 train sanity 1200 裁剪 top1-in-box、命中词、随机下界；对比 M687 seed0（holdout 42/333=12.61%、train 0.7558）。
> - **判定**：`693-ok` = 训练+评估+JSON/MD+check_status_numbers；若 holdout 提升保留 crop v8，否则记录负边界并转预训练骨干/真实应用覆盖；1 训练 ≤90min；0 采集；不宣称 10¹⁰。

## 1. 边界
- 1 次训练 seed0 ≤90min；holdout 仅评估不调参；0 采集；不触碰 GIMP/QGIS；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **693-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
