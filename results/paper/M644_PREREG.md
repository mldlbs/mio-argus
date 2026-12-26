# M644 预注册（阻塞性仪器：训练域样本上的幅度收缩诊断 + 仅用训练样本估计增益校正的零训练检验；0 训练/0 采集；~2 分钟）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null；本步 **0 训练、0 采集**，仅离线模型推理；墙钟 ≤10 分钟；M643 训练被预算闸门阻塞：`blocked_by_budget: date=2026-12-26 nonworkday train_runs_today=3/3`，未训练）
> 背景：M640 在 GIMP 三套离线集发现 five_12345 幅度比 0.910（系统性收缩 9%）。在等待次日训练额度期间，需先确认该收缩是否也存在于训练域（387 训练样本）以及能否从**训练样本**（绝不用 GIMP 评估集）估计一个标量增益校正来零训练缓解收缩。若训练域也有明显收缩且训练样本估计的增益能改善 GIMP 留出指标，则可作为零训练策略候选（之后 live 验证）；若训练域无收缩（内侧比≈1），则说明收缩是泛化/分布偏移现象，为 M643 加权损失训练提供依据。
> - `experiments/computer_use/m644_training_shrinkage_diagnostic.py`：加载 6 checkpoint（seed0..5）；① 在 387 训练样本（`build_combined_samples`；硬断言无 gimp）上计算 five_12345（主）、six_012345、seed5 的翻转 TTA 预测：幅度比 `mean(|d_pred|/|d_true|)`（|d_true|>0.01）、signed ratio、signed error、corr、斜率，并分 app（scribus_v1/inkscape_v7/blender_v1）报告；② 仅用训练样本估计标量最小二乘增益 `g_ls = sum(d_true*d_pred)/sum(d_pred^2)`（five_12345，训练样本|d_true|>0.01），断言估计过程不读 GIMP 数据；③ 将 `d_corr = g_ls * d_pred` 应用于 GIMP seed60/61/62 三套离线集的 five_12345 预测（预测值取自既有离线计算逻辑、与 M633/M640 同数据构造），平行报告校正前后视觉 px MAE/max、键当量、≤1 键率、clamp ±15 hit±1/MAE；**判定 644-ok = 训练域诊断 + 训练样本增益估计 + GIMP 三套校正前后评估完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；不调参/不选模型；"仅用训练样本估计增益"若 GIMP 三套视觉与 ≤1 键一致改善，则 M645 预注册 live 验证；否则记录并等待 M643 加权损失训练窗口。

## 1. 判定（锁定）
- **644-ok**：训练域诊断 + 训练样本增益估计 + GIMP 三套校正评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法评估。

## 2. 边界
- blocking-instrument 诊断与训练域校准检验（0 训练/0 采集）；校准标量仅由 387 训练样本估计（绝不使用 GIMP 评估集估计）；不宣称 H' 已解。
