# M546 预注册（M545 校准接受与 helper 修订——tol 默认 0.02→0.002 + dup 说明；只读/脚本准备；0 训练/0 采集/0 推理/不启动应用）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 1、cap null；本步 **0 训练、0 采集、0 推理**，只读/脚本更新 + 编译/dry-run；墙钟 ≤15 分钟）
> 背景：M545 采集 Scribus 20/20 有效（5 类帧、105 PNG/85 唯一，dup 20 全为 noop==final post 有意相同），离线校准显示 tol=0.02 wrong-template FPR 25.3% >5%，tol=0.002 → correct 20/20、FPR 1.58%（6/380）。本步更新 `experiments/computer_use/m544_phase1_collect_prep.py`：`generic_success` 默认 `tol_norm_width` 0.02→**0.002**；文档注明唯一性检查应排除 `noop_01 == final_post` 的有意相同；写 M546_RESULTS 接受 M545 数据集；重跑编译+dry-run 确认 prep_ok；changelog v2.91；GOAL v2.63；next_action M547（Inkscape 采集）。
> `moves:` 主线纠偏：接受 M545 Phase-1 Scribus 数据并统一校准默认阈值（只读/脚本准备）。
> `expected_delta:` m544 脚本默认 tol 0.002 + dup 说明；编译+dry-run prep_ok；`M546_RESULTS.md` 校准接受摘要（tol 表、dup 解释、剩余校准边界）；changelog v2.91；GOAL v2.63；**判定 546-ok = 脚本编译/dry-run 通过 + 文档写入 + check_status_numbers 通过**；0 训练/0 采集/0 推理。
> `stop_rule:` 只读/脚本编辑+编译+dry-run（不启动应用、0 训练、0 采集、不推理）；不改既有结果 JSON；≤15 分钟。

## 1. 判定（锁定）
- **546-ok**：脚本更新（tol=0.002 + dup 说明）+ 编译+dry-run prep_ok + M546_RESULTS + changelog v2.91 + GOAL v2.63 + check_status_numbers；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 脚本准备/校准接受；0 训练/0 采集/不启动应用；tol=0.002 需在 Inkscape/Blender 采集中再校准，GIMP 留出零接触。
