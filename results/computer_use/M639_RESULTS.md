# M639 结果：M638 负结果收口 + 路线决策 **639-ok**——报告 §6.3.28 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null）　预注册：`M639_PREREG.md`（639-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.28：M638 聚合方式表（five_12345 mean 视觉 0.280/0.263/0.374 px、≤1 键 0.50/0.50/0.30、clamp MAE 0.70/0.50/0.80 vs median 0.486/0.404/0.541、0.30/0.30/0.05、0.95/0.85/0.90 与 trimmed 0.440/0.350/0.521、0.35/0.35/0.10、0.85/0.60/0.90；six/five_01234/triple 同向；负结果停止聚合方向）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M638–M639 结论/下一步：推理时路线（平移 TTA、聚合方式）均已混合/负结果停止；M640 预注册阻塞性仪器离线残差偏差诊断（误差符号/缩放偏差、边界区预测幅度比、按难度/位移分层；0 训练/0 采集 ~1 分钟），为 seed6/7 训练目标设计提供依据；下次训练额度再考虑 seed6/7 或记录边界。
- `GOAL_MILESTONES.md` v3.57；报告 changelog v3.84；判定 **639-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M640`：阻塞性仪器——离线残差偏差诊断；6 checkpoint × seed60/61/62；0 训练/0 采集；~1 分钟）

- 预注册草案：`experiments/computer_use/m640_residual_bias_diagnostic.py`（标注 blocking-instrument：为下一次训练额度 seed6/7 目标设计提供依据）：加载 6 checkpoint；三套离线集（同 M624/M633/M636 数据构造）；计算 five_12345（主）与 six_012345/single seed5（诊断）的每任务 d_pred/d_true、signed error（d_pred−d_true）、err_keys；报告：① 全 60 任务与每套的 signed error 均值/中位（是否系统性欠预测/过预测）；② 回归均值/缩放比：对 |d_true|>0.01 任务拟合/比值 mean(d_pred/d_true)、corr(d_pred,d_true)、斜率；③ 边界区（|err_keys|≤3 任务）预测幅度比 mean(|d_pred|/|d_true|) 与 signed error；④ 按 |true_keys| 分层（小 ≤5 / 中 6–12 / 大 >12）的视觉 px MAE、键 MAE、符号偏差；⑤ 按三套分层；输出 JSON + `M640_RESULTS.md`；**判定 640-ok = 三套诊断完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；不调参/不选模型/不据结果改 GIMP 评估；若诊断显示系统性缩放/欠预测，记录为下次训练目标（如 Huber/weighted loss 或更大位移样本）候选。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M639：M638 负结果收口 + 路线决策 **639-ok**（报告 §6.3.28 + M486 §8 + GOAL v3.57 + changelog v3.84；只读；0 训练/0 采集） |
