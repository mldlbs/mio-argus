# M548 预注册（H' Phase-1 Scribus+Inkscape 跨应用联合校准接受与 helper 默认 tol 更新——只读/脚本准备；0 训练/0 采集/0 推理/不启动应用）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 2、cap null；本步 **0 训练、0 采集、0 推理**，只读图像统计 + 脚本更新/编译/dry-run；墙钟 ≤15 分钟）
> 背景：M546 默认 tol=0.002 来自 Scribus；M547 Inkscape 上 tol=0.002 只 correct 17/20（max diff 0.00361），tol=0.004 correct 20/20 且 wrong FPR 2.89%。本步写只读联合校准脚本 `experiments/computer_use/m548_joint_calibration.py`：同法重算 M545 Scribus + M547 Inkscape 的阈值表（tol 0.001–0.01，correct rate + all-pairs wrong-template FPR + 合并 FPR），检验共享 **tol=0.004** 在两应用均 correct 20/20 且 FPR ≤5%（合并 ≤5%）；若通过更新 `m544_phase1_collect_prep.py generic_success` 默认 tol 0.002→**0.004**（记录联合校准）；编译+dry-run 验证；输出 `results/computer_use/m548_joint_calibration.json` + `M548_RESULTS.md`；changelog v2.93；GOAL v2.65；GIMP 留出零接触不参与。
> `moves:` H' Phase-1：跨应用校准接受（Scribus+Inkscape）与 helper 默认阈值更新（只读/脚本准备）。
> `expected_delta:` m548_joint_calibration.json 两应用阈值表 + tol=0.004 判定；helper 默认 tol=0.004；编译+dry-run prep_ok；M548_RESULTS；changelog v2.93；GOAL v2.65；**判定 548-ok = 联合表写入 + tol=0.004 通过（或如实记录失败）+ helper 更新 + 编译/dry-run + check_status_numbers 通过**；0 训练/0 采集/0 推理。
> `stop_rule:` 只读图像/JSON 统计 + 脚本编辑/编译/dry-run（不启动应用、0 训练、0 采集、不推理）；不改既有结果 JSON；≤15 分钟。

## 1. 判定（锁定）
- **548-ok**：联合校准表写入 + tol=0.004 两应用 correct 20/20 且 FPR≤5%（否则如实记录）+ helper 更新 + 编译/dry-run + M548_RESULTS + changelog v2.93 + GOAL v2.65 + check_status_numbers；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读统计/脚本更新；0 训练/0 采集/不启动应用；不使用 GIMP 留出数据；Blender 未采，后续需再校准。
