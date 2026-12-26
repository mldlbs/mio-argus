# M640 预注册（阻塞性仪器：离线残差偏差诊断——误差符号/缩放偏差/边界幅度比/位移分层；6 checkpoint × seed60/61/62；0 训练/0 采集；~1 分钟）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null；本步 **0 训练、0 采集**，仅离线模型推理；墙钟 ≤10 分钟；距 last_run 29 分钟）
> 背景：M634 三套独立 live 合计 37/60=0.617，失败均 1–2 键边界残差（Pass2 残差预测饱和于 0）；M636 平移 TTA、M638 鲁棒聚合均未达 live 门槛已停止。本步为**阻塞性仪器**（blocking-instrument），直接服务于下一次训练额度 seed6/7 的目标设计：诊断 five_12345 在离线集上是否存在系统性缩放偏差（回归均值/欠预测）、边界区预测幅度比、以及误差集中在哪些位移量分层。
> - `experiments/computer_use/m640_residual_bias_diagnostic.py`：加载 6 checkpoint（seed0..5）；三套离线集（seed60/61/62，各 20 任务，数据构造同 M624/M633/M636）；计算 five_12345（主）、six_012345 与 single seed5（诊断）每任务预测（翻转 TTA）；报告：
>   1. 全 60 任务与每套 signed error = d_pred − d_true 的均值/中位（是否系统性欠/过预测）；
>   2. 缩放/回归均值：对 |d_true|>0.01 任务 mean/median(d_pred/d_true)、corr(d_pred,d_true)、斜率 cov/var；
>   3. 边界区（|err_keys| ≤ 3 任务）预测幅度比 mean/median(|d_pred|/|d_true|) 与 signed error；
>   4. 按 |true_keys| 分层：小 ≤5 / 中 6–12 / 大 >12 的 n、视觉 px MAE、键当量 MAE、signed error 均值/中位、幅度比；
>   5. 按三套分层；
> - 输出 JSON + `M640_RESULTS.md`；**判定 640-ok = 三套诊断完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；**不调参/不选模型/不改 GIMP 评估**；若诊断显示系统性缩放/欠预测，仅记录为下次训练目标候选（如加权/Huber 损失或更大位移样本），不在本步实施。
> `moves:` H' 阻塞性仪器：三套离线集残差偏差诊断，为下一次训练额度 seed6/7 目标设计提供依据（0 训练/0 采集）。
> `expected_delta:` m640 JSON + M640_RESULTS.md：signed bias、ratio/corr/slope、边界区幅度比、|true_keys| 分层统计；判定 640-ok；GOAL v3.58；changelog v3.85；0 训练/0 采集。
> `stop_rule:` ≤10 分钟离线推理；0 训练、0 采集、不启动应用；不改既有结果 JSON/数据集；不调参/不选模型；保存 JSON；GIMP 仅评估。

## 1. 判定（锁定）
- **640-ok**：三套诊断完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法诊断。

## 2. 边界
- 仅诊断（blocking-instrument）；0 训练/0 采集；GIMP 留出不调参；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 已解。
