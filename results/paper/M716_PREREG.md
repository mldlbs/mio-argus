# M716 预注册（M696 全屏定位模型/协议消融：M698/M702 全屏、M687 stride 64×48、prob_max/margin_max——blocking-instrument；0 训练/0 采集）

> 日期：2026-12-29（M715：冻结 M687 全屏 M696 新屏 75/140=53.57%、unique 60.87%；本步诊断模型数据/窗密度/聚合的贡献）
> - `experiments/computer_use/m716_fullscreen_ablation_m696.py`（离线；0 训练/0 采集）：同 M715 数据（M696 20 屏旧 vocab80 匹配 140 标注，12 屏有匹配）： 
>   1. 冻结 **M698**（97 屏 2009 train，含 M696 train-app 截图）滑窗 stride 128×96 raw_logit max；
>   2. 冻结 **M702**（dedup 1616 train，含 M696 train-app）滑窗 stride 128×96 raw_logit max；
>   3. 冻结 **M687** 加密滑窗 **stride 64×48**（825 窗/屏）raw_logit max；
>   4. 冻结 **M687** stride 128×96 的 **prob_max**（每 cell 80 词 softmax 目标词概率 max）与 **margin_max**（top2 目标−最大其他词 margin max）聚合（复用 M692 逻辑）；对照 M687 raw_max 53.57%。
>   5. 全部报 overall/unique/dup/by app/hit labels/耗时；输出 JSON/MD；判据 `716-ok` = 5 组评估+JSON/MD+check_status_numbers；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅评估（0 训练/0 采集/离线；冻结模型不调参）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **716-ok**：评估+JSON/MD+check_status_numbers；**partial**：缺项。
