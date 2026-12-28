# M689 预注册（回到 M687 最优配置训练 seed1 + 2-seed 集成与尺度 TTA 评估；1 训练 ≤90min；0 采集）

> 日期：2026-12-28（M688 更大容量/更强增强负结果 holdout 8.41%；M687 配置 197,360 参数 + 温和增强仍最佳 12.61%；本步用 seed1 与集成/TTA 低风险杠杆）
> - `experiments/computer_use/m689_m687_seed1_ensemble_tta.py`：
>   1. **数据/配置**：同 M687（合并 77 截图/1876 train_apps/111 holdout SumatraPDF 匹配标注；vocab80 过滤捷径；`GuiGroundV5` 197,360 参数；温和增强 scale 0.9–1.1 + 亮度/对比 0.8–1.2 + 噪声 0.02 + 模糊 p=0.2；35 epochs、每 epoch 最多 1400 标注、batch32、Adam lr1e-3）。仅改 **seed=1** 训练第二个模型 `policy_gui_ground_m689_crop_v5_seed1.pt`。
>   2. **评估**（固定评估裁剪复现 M687 协议：RandomState(29) 生成 holdout 333 / train sanity 1200 裁剪）：(a) seed0（M687 ckpt）；(b) seed1；(c) 2-seed 概率集成（两模型目标词通道 sigmoid 平均）；(d) 尺度 TTA（每输入生成 zoom 0.95/1.05 两尺度 + 原尺度，把 TTA 热图映射回原坐标后平均 sigmoid，单模型与 2-seed 集成各评一次）；报告 holdout/train top1-in-box、随机下界、命中词；对比 M687 seed0 42/333=12.61% / train 75.58%。
> - **判定**：`689-ok` = seed1 训练 + 集成/TTA 评估 + JSON/MD + check_status_numbers；0 采集；若集成/TTA 提升 holdout 则保留；否则记录负边界；不宣称 10¹⁰。

## 1. 边界
- 1 次训练 seed1 固定配置 ≤90min；holdout 仅评估不调参；0 采集；不触碰 GIMP/QGIS；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **689-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
