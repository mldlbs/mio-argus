# M691 结果：M687 最佳 crop 模型全屏滑窗定位评估 **691-ok（blocking-instrument）**——holdout SumatraPDF 全屏 **2/111=1.80%**（随机面积 0.000786，22.9×；远低于 crop-oracle 12.61%）；train 8 截图全屏 **261/351=74.36%**（1885× chance）；stride 128×96 与 64×48 相同；0 训练/0 采集

> 日期：2026-12-29（M690 web 数据负结果；回到 M687 最佳 197,360 参数模型测量 crop→全屏定位差距）　预注册：`M691_PREREG.md`（691-ok = 全屏滑窗评估 + JSON/MD + check_status_numbers）
> 成本：**0 训练/0 采集**；总评估 21.3s（GPU）；holdout 6 截图/111 匹配标注；train 8 截图/351 标注；无状态变更。

## 1. 设置（`experiments/computer_use/m691_fullscreen_sliding_eval.py` → `results/computer_use/m691_fullscreen_sliding_eval.json`）
- 冻结 M687 最佳模型（`GuiGroundV5` 197,360 参数、vocab80）；2560×1440 全屏上 512×288 滑窗（stride 128×96 → 221 窗/屏；holdout 另 stride 64×48 → 825 窗/屏）；每窗目标词通道 logits 映射到 640×360（4px cell）全屏热图取 max；每标注取该词全局 argmax cell 中心作为点击，命中=落在 GT 框内。
- Holdout：M679+M683+M685+M686 全部 SumatraPDF 6 截图（main/page2/open_dialog/zoom_in/zoom_out/single_page；111 匹配标注，其中 open_dialog 101 条）；Train sanity：确定性选 8 张 train_apps 截图（Calc/Writer 各 4 状态，351 匹配标注）。

## 2. 结果
| 评估 | 命中 | 随机面积下界 | 倍数 | 耗时 |
|---|---:|---:|---:|---:|
| **holdout SumatraPDF 全屏 stride 128×96（111）** | **2/111 = 0.0180** | 0.0007865 | 22.9× | ~0.55–0.79s/屏 |
| **holdout SumatraPDF 全屏 stride 64×48（111）** | **2/111 = 0.0180**（无改善） | 0.0007865 | 22.9× | ~2.0–2.1s/屏 |
| **train 8 截图全屏 stride 128×96（351）** | **261/351 = 0.7436**（Calc 107/138=0.775、Writer 154/213=0.723） | 0.0003944 | 1885× | ~0.54–0.68s/屏 |
| 中心先验（屏中心是否在框内） | 0/111、0/351 | — | — | — |
| 对照：M687 crop-oracle holdout | 42/333 = 0.1261 | 0.019662 | 6.41× | — |
- Holdout 2 命中：SumatraPDF open_dialog 文件对话框列头 `名称` (204,152,236,22)、`修改日期` (440,278,144,22)，全屏 argmax 均落在框内（GT 框较大列头）；5 个工具栏状态屏幕每个仅 2 条匹配标注（打开/关闭? 词表内匹配少），holdout 结果基本由 open_dialog 101 条主导。
- 结论：① 已见应用全屏定位高（74.4%，与 crop sanity 75.6% 相当），说明模型可跨屏找到已学词控件；② 未见应用 SumatraPDF 全屏仅 1.8%（crop-oracle 12.6% 的 1/7），跨应用全屏词定位仍极弱；③ 加密滑窗（stride 64×48）不改变结果（同 2 命中），瓶颈不是窗密度而是模型判别/跨应用泛化；④ 单屏推理 0.55–0.79s（221 窗），64×48 需 ~2s。
- 诚实边界：holdout 单应用/6 状态/111 标注且 101 条集中于 open_dialog；词表 80 限制标注覆盖；full-screen argmax 存在多窗高响应校准问题（下一步可试词间 softmax/contrastive 校准）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M692）
- 全屏聚合校准（0 训练/0 采集）：对同一 M687 模型与全屏滑窗 logits，(a) 原 raw logit max（M691 基线）；(b) 每 cell 80 词 softmax 后取目标词概率（instruction-conditioned）；(c) target-minus-best-other margin；(d) 每窗归一化（softmax 熵/峰度加权）；比较 holdout SumatraPDF 全屏与 train sanity 命中，检验是否抑制多窗假峰；若仍低记录负边界并考虑真实域数据/words 覆盖/两阶段候选窗。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M691：M687 最佳 crop 模型全屏滑窗评估 **691-ok**（holdout SumatraPDF 2/111=1.80% vs 随机 0.000786；stride 64×48 同 2/111；train 8 屏 261/351=74.36%；0 训练/0 采集 21.3s） |
