# M642 结果：次日训练准备 **642-prep-ok**——加权损失 seed6 预注册与训练/评估脚本就绪；py_compile 通过、预算闸门自测输出 blocked_by_budget（今日 3/3）、nightly_audit --fast PASS；0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null）　预注册：`M642_PREREG.md`（642-prep-ok = 预注册/脚本写入 + py_compile 通过 + --check-gate blocked_by_budget + nightly_audit --fast PASS + 0 训练/0 采集）
> 成本：**0 训练、0 采集**（仅静态编译、闸门自测与 audit 检查）。

## 1. 完成内容
- `results/paper/M642_PREREG.md`（本步判定）与 `results/paper/M643_PREREG.md`（锁定训练预注册）：同 M609/M615 协议（387 样本、`Phase1DualFrameNet` 13.7M、在线水平翻转等变增强 p=0.5 标签取负、seed6、Batch16、LR3e-4、400ep；硬断言训练样本无 gimp）；**唯一改动**：损失 `mean( w_b * (pred−y_b)^2 )`，`w = |y|/mean(|y|)`（全局归一化，平均权重 1）；单次预注册变体不做超参搜索；GIMP seed60/61/62 留出仅评估不调参（平行报告 seed6_tta、five_12345_tta、five_12346_tta、five_23456_tta、six_012345_tta、six_123456_tta）。
- `experiments/computer_use/m643_weighted_loss_seed6_train.py`：实现预算闸门（读本地日期 + AUTONOMY_STATE budget；non-workday 当日 runs ≥3 或 weekday minutes ≥600 则 blocked_by_budget 退出；查无并发同脚本进程）、`--check-gate` 仅自测不训练；训练后自动三套离线评估并输出 `m643_weighted_loss_seed6_eval.json`；checkpoint `policy_phase1_pixelshift_flip_m643_seed6_weighted.pt`（gitignored）。
- 自测（2026-12-26 13:40）：`py_compile` OK；`--check-gate` → `[gate] blocked_by_budget: date=2026-12-26 nonworkday train_runs_today=3/3`、`gate_only_no_training`（exit 0，未训练）；`nightly_audit --fast` crop_fit/label_health PASS。
- 判定 **642-prep-ok**：全部条件满足，0 训练/0 采集。

## 2. 下一步（`M643`：加权损失 seed6 训练 + GIMP seed60/61/62 留出离线评估；须本地日期跨日且预算重置后执行；1 次训练 ~12 分钟；0 采集）

- 执行前：检查本地日期/预算（非工作日 runs <3）、`nightly_audit --fast` PASS、无并发；运行 `artifacts\audit_env\Scripts\python.exe experiments/computer_use/m643_weighted_loss_seed6_train.py`（~12 分钟）；确认 checkpoint 写入 + `m643_weighted_loss_seed6_eval.json` 三套评估完整；对照 five_12345 基线（seed60/61/62 视觉 0.280/0.263/0.374 px、≤1 键 0.50/0.50/0.30、clamp MAE 0.70/0.50/0.80）与 M640 幅度收缩 9% 诊断；判定 643-ok = 训练 + checkpoint + 三套评估 + JSON/MD + check_status_numbers；状态 budget 按新日期更新（若跨日重置）。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M642：次日训练准备 **642-prep-ok**（加权损失 seed6 预注册+脚本就绪；py_compile OK、闸门自测 blocked_by_budget 3/3、nightly_audit --fast PASS；0 训练/0 采集） |
