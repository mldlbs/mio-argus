# M641 结果：M640 诊断收口 + 路线决策 **641-ok**——报告 §6.3.29 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null）　预注册：`M641_PREREG.md`（641-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.29：M640 诊断表（five_12345 全 60 任务视觉 0.306 px/键 1.427/≤1 键 0.433、signed error≈0、幅度比 mean 0.910/中位 0.911、三套 0.905/0.899/0.922、corr 0.998/斜率 0.964；边界区 |err|≤3 幅度比 0.938；6–12 键 n=27 0.225 px/1.078/0.519；>12 键 n=33 0.372 px/1.712/0.364 幅度比 0.910；six 0.875/0.926/0.317；seed5 0.838/0.887/0.25；解释 live Pass2 近零饱和；候选训练目标仅记录未实施）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M640–M641 结论/下一步：M642 为次日训练额度准备（预注册 + 实现加权/幅度敏感损失 seed6 训练脚本，同 387 样本/M609/M615 协议，仅损失改为 |d_true| 加权 MSE 或 MSE+幅度一致项；仅静态编译/闸门检查不训练），待日期跨日/额度重置后 M643 执行训练 + GIMP 留出评估。
- `GOAL_MILESTONES.md` v3.59；报告 changelog v3.86；判定 **641-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M642`：次日训练额度准备——加权损失 seed6 训练脚本/预注册；仅静态编译与闸门检查，**不训练**；0 采集）

- 预注册草案：`experiments/computer_use/m642_weighted_loss_seed6_prep.py` 或作为 `m643_weighted_loss_seed6_train.py` 的脚本+预注册：同 M609/M615 协议（387 样本、seed0/Batch16/LR3e-4/400ep、在线水平翻转等变增强 p=0.5 标签取负；GIMP 留出零训练硬断言无 gimp），仅损失改为 `|d_true|` 加权 MSE（权重 = |y| / mean(|y|)，或 MSE + 幅度一致项 λ·(d_pred·sign?)；**仅一个预注册损失变体，不做超参搜索**）；脚本必须在运行时检查本地日期与 AUTONOMY_STATE budget：若当日 non-workday 训练已达 3/3 或预算未重置则拒绝执行（exit 0 并打印 blocked_by_budget）；训练前需 nightly_audit --fast PASS + 无并发；新 checkpoint `policy_phase1_pixelshift_flip_m643_seed6_weighted.pt`；M642 只写预注册+脚本并 py_compile + `nightly_audit --fast` 检查，不启动训练；待额度重置后 M643 训练（1 run ~12min）+ GIMP seed60/61/62 留出离线评估（five_12345+seed6 等平行报告、不调参）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M641：M640 诊断收口 + 路线决策 **641-ok**（报告 §6.3.29 + M486 §8 + GOAL v3.59 + changelog v3.86；只读；0 训练/0 采集） |
