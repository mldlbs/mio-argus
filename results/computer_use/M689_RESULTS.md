# M689 结果：M687 配置 seed1 + 2-seed 集成 + 尺度 TTA **689-ok（holdout 未提升；seed0 12.61% 仍最佳）**——seed1 holdout **25/333=7.51%**（seed 方差大）；2-seed 集成 **38/333=11.41%**；TTA 0.95/1.05 反而降至 **8.41%**；train sanity 集成 **932/1200=77.67%**、ens+TTA **941/1200=78.42%**（略升）；1 次训练 ~256s、0 采集

> 日期：2026-12-28（M688 更大容量/更强增强负结果；本步回到 M687 最优配置训练 seed1 并测集成/TTA）　预注册：`M689_PREREG.md`（689-ok = seed1 训练 + 集成/TTA 评估 + JSON/MD + check_status_numbers）
> 成本：**1 次训练**（seed1 35ep ~256s=4.27min；评估复用 checkpoint 13.6s；0 采集）；197,360 参数（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m689_crop_v5_seed1.pt`（gitignored）。

## 1. 设置（`experiments/computer_use/m689_m687_seed1_ensemble_tta.py` → `results/computer_use/m689_m687_seed1_ensemble_tta.json`）
- M687 配置（GuiGroundV5 197,360 参数；77 截图/1876 train_apps/111 holdout SumatraPDF 匹配标注 vocab80；温和增强 scale 0.9-1.1/亮度对比/噪声/模糊；35 epochs batch32 lr1e-3），仅 seed=1 训练第二个模型；评估固定裁剪集同 M687（RandomState(29)：holdout 333、train sanity 1200）。
- 变体：seed0 (M687 ckpt)、seed1、2-seed 概率平均集成（sigmoid）；尺度 TTA 0.95/1.0/1.05（把 TTA 热图逆映射回原坐标后平均 sigmoid）。首跑评估因 `affine_grid` batch 维度与 `probs` 空列表 bug 报错，修复后复用已训 seed1 ckpt 仅评估（不重复训练）。

## 2. 结果
| 变体 | holdout SumatraPDF（333） | train sanity（1200） |
|---|---:|---:|
| seed0（M687） | **42/333 = 0.1261**（最佳） | 907/1200 = 0.7558 |
| seed1 | 25/333 = 0.0751 | 892/1200 = 0.7433 |
| 2-seed 概率集成 | 38/333 = 0.1141 | **932/1200 = 0.7767** |
| seed0 + 尺度 TTA | 28/333 = 0.0841 | 919/1200 = 0.7658 |
| seed1 + 尺度 TTA | 25/333 = 0.0751 | 911/1200 = 0.7592 |
| 2-seed 集成 + 尺度 TTA | 27/333 = 0.0811 | **941/1200 = 0.7842** |
- 结论：① seed 方差大（seed1 仅 25 vs seed0 42 hits，111 标注×3 裁剪小样本）；2-seed 集成在 train 略升（0.756→0.777）但 holdout 略低于 seed0（0.126→0.114）；② 尺度 TTA（0.95/1.05）在 holdout 反而明显降（seed0 0.126→0.084），说明该模型对输入尺度敏感/训练分布窄；③ M687 seed0 仍是当前最佳 crop 模型（holdout 42/333=12.61%，6.41× chance）。
- 诚实边界：holdout 仅 SumatraPDF 单应用 111 标注（×3 裁剪）；crop 评估非全屏定位；ens/TTA 未提升 holdout → 记录负结果；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M690）
- 数据/域多样化新来源（离线，0 采集）：用本地 Chrome headless 渲染程序化本地 HTML 非画布 GUI 页面（2560×1440，真实浏览器字体/抗锯齿/控件：菜单栏、表单、按钮、输入框、复选框、列表、对话框/卡片；CSS 绝对布局使得标注框精确已知）生成多样「真实渲染 web GUI」截图数据集（train ~150-250 张 / 新 holdout 应用页 ~30-50 张）；把 M690 数据与 M679-M686 真实应用标注合并，按 M687 配置训练 crop v7（197k 参数、温和增强、35ep），评估 **真实 SumatraPDF holdout** 与 **web-holdout** 裁剪；检验真实字体/域随机化能否继续提升跨应用泛化；1 训练 ≤90min，0 采集。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M689：seed1 + 2-seed 集成/尺度 TTA **689-ok（holdout 未提升）**（seed0 42/333=0.1261；seed1 25/333=0.0751；ens 38/333=0.1141；TTA 0.0841/0.0751/0.0811；train ens 0.777/ens+TTA 0.784；1 训练 ~4.27min 0 采集） |
