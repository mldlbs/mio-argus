# M692 结果：全屏滑窗聚合校准评估 **692-ok（全部校准方法均劣于 raw_max；负结果）**——raw_max holdout **2/111=1.80%**、train **261/351=74.36%** 仍最佳；词 softmax/margin/均值/最佳窗 margin 均降低 train（0.19–0.58）且 holdout ≤1/111；0 训练/0 采集 16.5s

> 日期：2026-12-29（M691 raw-logit max 全屏 holdout 1.80%、train 74.36%；本步测试指令条件校准能否抑制跨应用假峰）　预注册：`M692_PREREG.md`（692-ok = 5 种聚合评估 + JSON/MD + check_status_numbers）
> 成本：**0 训练/0 采集**；总评估 16.5s（GPU）；同一 M687 冻结模型（197,360 参数，vocab80）；holdout SumatraPDF 6 截图/111 标注 + train 8 截图/351 标注。

## 1. 结果（`experiments/computer_use/m692_fullscreen_aggregation_calibration.py` → `results/computer_use/m692_fullscreen_aggregation_calibration.json`）
| 聚合方法 | holdout SumatraPDF（111） | train 8 截图（351） |
|---|---:|---:|
| **raw_max（M691 基线）** | **2/111 = 0.0180** | **261/351 = 0.7436** |
| prob_max（每 cell 80 词 softmax 目标词概率 max） | 1/111 = 0.0090 | 180/351 = 0.5128 |
| margin_max（top2 目标词 − 最大其他词 margin max） | 1/111 = 0.0090 | 166/351 = 0.4729 |
| prob_mean（重叠窗 softmax 概率均值） | 0/111 = 0.0 | 204/351 = 0.5812 |
| best_window_margin（窗级 margin 最大窗内 argmax） | 1/111 = 0.0090 | 67/351 = 0.1909 |
- 结论：所有指令条件校准（softmax/margin/窗归一化）**均显著降低 train 且未提升 holdout**（raw logit max 的幅度校准反而是最佳）；说明 M687 crop 模型输出 logit 的绝对幅度/峰值位置已携带最多定位信号，跨应用 holdout 失败不是多窗假峰校准问题，而是模型在未见应用上的词判别/特征泛化不足。
- 诚实边界：holdout 仅 SumatraPDF 111 标注（101 条 open_dialog）；raw_max 全屏 1.8% vs crop-oracle 12.6%；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M693）
- 针对 M687 crop 模型 train 75.6% vs holdout 12.6% 的严重过拟合，测试**正则化**杠杆（1 次训练 ≤90min，0 采集）：M687 197,360 参数架构 + head 前 Spatial Dropout p=0.2 + Adam weight_decay=1e-4 + 50 epochs（同数据/温和增强/评估协议，seed0），评估 crop holdout SumatraPDF 与 train sanity；若提升则保留为 crop v8，否则记录负边界并考虑预训练视觉骨干/更大真实应用覆盖。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M692：全屏聚合校准 **692-ok（全劣于 raw_max）**（raw_max holdout 2/111=1.80%、train 261/351=74.36%；prob_max/margin_max/prob_mean/best_window_margin holdout ≤1/111、train 0.19–0.58；0 训练/0 采集 16.5s） |
