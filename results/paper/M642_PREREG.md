# M642 预注册（次日训练额度准备：加权/幅度敏感损失 seed6 训练脚本与预注册；仅静态编译、预算闸门自测与 nightly_audit 检查，**不训练**；0 采集）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null；本步 **0 训练、0 采集**，静态准备工作；墙钟 ≤10 分钟；距 last_run 29 分钟）
> 背景：M640 阻塞性仪器诊断显示 five_12345 存在系统性幅度收缩约 9%（幅度比 0.910、斜率 0.964），大位移 >12 键任务更难（0.372 px/≤1 键 0.364 vs 6–12 键 0.225/0.519）；本次为次日训练额度准备一个预注册损失变体：`|y|` 加权 MSE（权重 = |y| / mean(|y|)），检验能否缓解幅度收缩并提升 GIMP 留出（seed60/61/62）指标。今日 non-workday 额度 3/3 已满，**M642 不训练**。
> - `experiments/computer_use/m643_weighted_loss_seed6_train.py`：同 M609/M615 协议（387 样本、`Phase1DualFrameNet` 13.7M、在线水平翻转等变增强 p=0.5 标签取负、seed6、Batch16、LR3e-4、400ep；硬断言训练样本无 gimp）；**唯一改动**：损失 = `mean( w_b * (pred − y_b)^2 )`，`w = |y| / mean(|y|)`（全局归一化，平均权重 1；翻转标签取负不改变 |y|）；运行时预算闸门（读本地日期 + AUTONOMY_STATE budget：non-workday 当日 train_runs_today ≥3 或 weekday train_minutes ≥600 则打印 `blocked_by_budget` 并 exit 0；检查无并发同脚本进程）；`--check-gate` 仅输出闸门判定不训练；checkpoint `policy_phase1_pixelshift_flip_m643_seed6_weighted.pt`；
> - 训练后 GIMP seed60/61/62 离线评估（平行报告、不调参）：seed6_tta、five_12345_tta（复现）、five_12346_tta（seeds1–4+6）、five_23456_tta（seeds2–6）、six_012345_tta（复现）、six_123456_tta（seeds1–6）；视觉 px MAE/max、键当量、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；参数量 ≤6×13.7M=82.2M <1e8；
> - **M642 判定 642-prep-ok = 预注册/脚本写入 + py_compile 通过 + `--check-gate` 输出 blocked_by_budget（今日 3/3）+ nightly_audit --fast PASS + 0 训练/0 采集**；M643（日期跨日/训练额度重置后）执行训练（1 run ~12min）+ 三套离线评估。
> `moves:` H' 次日训练准备：加权损失 seed6 预注册 + 训练/评估脚本 + 预算闸门自测 + audit gate（不训练，0 采集）。
> `expected_delta:` M642_PREREG.md + M643_PREREG.md + experiments/computer_use/m643_weighted_loss_seed6_train.py（py_compile 通过、预算闸门自测 blocked_by_budget、audit PASS）+ M642_RESULTS.md；判定 642-prep-ok；GOAL v3.60；changelog v3.87；0 训练/0 采集。
> `stop_rule:` ≤10 分钟静态工作；**不运行训练**、0 采集、不启动应用；不调 GIMP 参；硬断言训练样本无 gimp；仅单一预注册损失变体不做超参搜索。

## 1. 判定（锁定）
- **642-prep-ok**：预注册/脚本写入 + py_compile 通过 + `--check-gate` blocked_by_budget + nightly_audit --fast PASS + 0 训练/0 采集；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 静态准备与闸门自测；0 训练/0 采集；不宣称 H' 已解。
