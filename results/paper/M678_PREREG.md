# M678 预注册（screenshot-only 非画布 GUI 定位 v2：per-word 独立热图头 + stride-4 细热图 cell=4px + 照明/噪声域随机化 + 30 epochs；1 次训练 ≤90min；0 采集）

> 日期：2026-12-28（M677 合成 holdout 0.434<0.70，真实零样本 3/93 巧合；根因：弱词条件化 embedding 广播、16px cell 过粗、域差）
> - `experiments/computer_use/m678_gui_ground_v2.py`（复用 M677 合成数据 `artifacts/computer_use/m5v/synth_gui/m677/` train 3000/hold 500，512×288，46 词；不新增采集）：
>   1. **架构 v2**：共享 CNN 主干（3→24 s2 → 32 s2 → 48 s1 → 64 s1，stride 4，特征 128×72）+ **per-word 独立 1×1 热图头**（输出 46 通道；训练时按样本目标词取对应通道，只用该通道 BCE；推理时按指令词取对应通道）→ 目标 cell 大小为 **4px**；目标 = GT 控件中心高斯（σ=1.0 cell，pos_weight=20）。
>   2. **训练**：30 epochs、batch 64、Adam lr 1e-3、seed0、GPU fp32；在线光照/噪声域随机化（每样本随机亮度 0.8–1.2 + 高斯噪声 σ=0.02）；记录参数量/损失/耗时（≤90min）。
>   3. **评估**：① 合成 holdout 500 条 top1-in-box（argmax cell 中心映射 512×288 落 GT 框内；参考目标 ≥0.70）；② M676 真实应用零样本迁移（13 张 2560×1440→512×288，GT 框×0.2，词表匹配 93 条；holdout SumatraPDF+Explorer 10 条；报告 hit vs 随机面积下界 0.00045，并检查命中是否仍为左上角巧合）；不训练/不调参真实数据。
> - **判定**：`678-ok` = 训练完成 + checkpoint + 合成/真实评估 + JSON/MD + check_status_numbers；合成 ≥0.70 为架构改进验收参考；真实迁移如实报告（若仍低记录合成→真实域差距）。

## 1. 边界
- 离线合成 + 1 次训练 seed0 无超参搜索；真实 app 仅评估；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 2. 判定
- **678-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
