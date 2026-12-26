# M651 结果：扩增数据 seed7 加权损失训练准备 **651-prep-ok**——M651/M652 预注册与脚本 `m652_weighted_loss_seed7_expanded_train.py` 就绪；py_compile 通过、预算闸门自测 blocked_by_budget（今日 3/3）、nightly_audit --fast PASS；0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 5 cap null）　预注册：`M651_PREREG.md`（651-prep-ok = 预注册/脚本写入 + py_compile 通过 + --check-gate blocked_by_budget + nightly_audit --fast PASS + 0 训练/0 采集）
> 成本：**0 训练、0 采集**（仅静态编译、闸门自测与 audit 检查）。

## 1. 完成内容
- `results/paper/M651_PREREG.md`（本步判定）与 `results/paper/M652_PREREG.md`（锁定 seed7 扩增数据训练预注册）：读 `expanded_seed63_manifest.json` **521 样本**（硬断言 n==521、无 gimp、帧存在）；同 M643 加权损失 `mean(w*(pred−y)^2), w=|y|/mean|y|`、新 seed7、Batch16/LR3e-4/400ep、在线水平翻转等变增强 p=0.5 标签取负；预算闸门 + 并发检查 + `--check-gate`；checkpoint `policy_phase1_pixelshift_flip_m652_seed7_expanded_weighted.pt`；训练后 GIMP seed60/61/62 离线评估平行报告（seed7_tta、five_12345_tta 复现、five_23457_tta、five_12347_tta、six_012345_tta 复现、six_123457_tta）；参数 6×13.7M=82.2M <1e8。
- `experiments/computer_use/m652_weighted_loss_seed7_expanded_train.py` 已实现并静态验证（2026-12-26 17:40）：`py_compile` OK；`--check-gate` → `blocked_by_budget: date=2026-12-26 nonworkday train_runs_today=3/3`、`gate_only_no_training`（exit 0，未训练）；`nightly_audit --fast` crop_fit/label_health PASS。
- 判定 **651-prep-ok**：全部条件满足，0 训练/0 采集。

## 2. 下一步（`M643` 仍排队优先：原 387 样本加权损失 seed6 训练 + GIMP 三套评估；随后 `M652`：扩增 521 样本 seed7 加权损失训练；均须跨日预算重置后通过运行时闸门；1 训练 ~12–16 分钟；0 采集）

- 跨日/预算重置后先执行 M643（`m643_weighted_loss_seed6_train.py`，1 run ~12min），再执行 M652（`m652_weighted_loss_seed7_expanded_train.py`，1 run ~16min，若当日预算允许）；运行前 `nightly_audit --fast` PASS + 无并发；若闸门仍 blocked_by_budget 则不训练并如实记录。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M651：扩增数据 seed7 加权损失训练准备 **651-prep-ok**（M651/M652 预注册 + m652 脚本就绪；py_compile OK、闸门自测 blocked_by_budget 3/3、nightly_audit --fast PASS；0 训练/0 采集） |
