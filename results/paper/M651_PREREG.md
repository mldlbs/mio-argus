# M651 预注册（扩增数据 seed7 加权损失训练准备：预注册 + 训练/评估脚本，仅静态编译/预算闸门自测/audit，**不训练**；0 采集）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 5 cap null；本步 **0 训练、0 采集**，静态准备；墙钟 ≤10 分钟；距 last_run 28 分钟）
> 背景：M650 已构建并核对扩增训练域 manifest（旧 387 + seed63 新 134 = **521 样本**；0 gimp/0 缺失/0 重复）；M643 seed6 加权损失（原 387 样本）排队待跨日预算重置；本步为扩增数据准备第二个加权损失预注册：seed7 在 521 样本上训练，待预算重置后先 M643 seed6、再 M652 seed7。今日 non-workday 额度 3/3 已满，**M651 不训练**。
> - `experiments/computer_use/m652_weighted_loss_seed7_expanded_train.py`：读取 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/expanded_seed63_manifest.json`（硬断言 n==521、无 gimp 字符串、全部帧存在）；同 M643 加权损失 `mean(w*(pred−y)^2), w=|y|/mean|y|`（全局归一化）、seed7、Batch16、LR3e-4、400ep、在线水平翻转等变增强 p=0.5 标签取负；运行时预算闸门（读本地日期 + AUTONOMY_STATE budget：non-workday runs≥3 或 weekday minutes+25>600 → `blocked_by_budget` 退出；查同脚本并发进程）；`--check-gate` 仅自测不训练；checkpoint `policy_phase1_pixelshift_flip_m652_seed7_expanded_weighted.pt`；
> - 训练后 GIMP seed60/61/62 离线评估（平行报告、不调参）：seed7_tta、five_12345_tta（复现）、five_23457_tta（seeds2,3,4,5,7）、five_12347_tta（seeds1,2,3,4,7）、six_012345_tta（复现）、six_123457_tta（seeds1–5,7）；视觉 px MAE/max、键当量、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；参数量 6×13.7M=82.2M <1e8 断言；
> - **M651 判定 651-prep-ok = 预注册/脚本写入 + py_compile 通过 + `--check-gate` 输出 blocked_by_budget（今日 3/3）+ nightly_audit --fast PASS + 0 训练/0 采集**；M652 执行待跨日/预算重置后（在 M643 seed6 之后或按预算）。
> `moves:` H' 训练准备：扩增 521 样本 seed7 加权损失预注册 + 训练/评估脚本 + 闸门自测/audit（不训练，0 采集）。
> `expected_delta:` M651_PREREG.md + M652_PREREG.md + experiments/computer_use/m652_weighted_loss_seed7_expanded_train.py（py_compile OK、闸门 blocked_by_budget、audit PASS）+ M651_RESULTS.md；判定 651-prep-ok；GOAL v3.68；changelog v3.95；0 训练/0 采集。
> `stop_rule:` ≤10 分钟静态工作；**不运行训练**、0 采集、不启动应用；不调 GIMP 参；硬断言 manifest 无 gimp/521 样本；单一预注册损失变体不做超参搜索。

## 1. 判定（锁定）
- **651-prep-ok**：预注册/脚本写入 + py_compile 通过 + `--check-gate` blocked_by_budget + nightly_audit --fast PASS + 0 训练/0 采集；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 静态准备与闸门自测；0 训练/0 采集；不宣称 H' 已解。
