# M501 结果：M500 显式标定基线收口 **501-ok**——报告 §6.2.9 + §1 + M486 P0 更新；只读文档，0 训练/0 采集

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2 cap null）　预注册：`M501_PREREG.md`（501-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `results/paper/M5_REAL_GUI_REPORT.md` §6.2.9 追加 **M500 显式标定对照**：类别标定拟合表（Inkscape/Scribus/Blender/GIMP 的 a,b,R²,MAE 与行数）+ 16 对结果（exact 0.0625、hit±1 0.1875、MAE 12.375 键；分类 MAE 17.75/13.0/4.5/14.25）+ 与零样本 M488（13.0）和 few-shot M490（14.56）对照 + 结论（差距非简单缺示例或缺标定公式）+ 边界；耗时 40.8s（加载 19.3s）。
- §1 诚实口径摘要 VLM 行同步更新（加入 M500）。
- `results/paper/M486_CLAIM_GAP_ANALYSIS.md` §5 追加 M500/M501：P0 本地 8B 级基线子线收口（零/few/显式标定 exact 均 0.0625）；残余 10¹⁰ 级/更大样本。
- `GOAL_MILESTONES.md` v2.18；报告 changelog v2.46；判定 **501-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步候选
- P2 残余：Scribus 右边界失败离线诊断（在既有 collection PNGs 上做只读离线前向，检查 x>target/右边界时策略预测；0 训练/0 采集，blocking-instrument 分析）；
- 维护健康检查；或 P3/论文收尾。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M501：M500 显式标定基线收口 **501-ok**（报告 §6.2.9 追加 + §1 VLM 行 + M486 P0；GOAL v2.18 + changelog v2.46；只读；0 训练/0 采集） |
