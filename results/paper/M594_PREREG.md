# M594 预注册（Phase-2 关闭后维护模式只读健康检查 + 三件套核验；0 训练/0 采集）

> 日期：2026-12-25（今日训练 7 次/85.36 分钟，上限 600；采集 9、cap null；本步 **0 训练、0 采集**，只读健康检查）
> 背景：M593 已记录 H' Phase-2 负边界与路线 B 关闭（最佳学习 M574 1.015 px/4.766 键/≤1 键 0.20/clamp MAE 3.55；手工 M565 18/20 非学习；未来需预训练骨干/新任务族/更强架构授权）。本步按维护模式做只读健康检查与三件套核验：
> - `experiments/computer_use/m594_health_check.py`（基于 m591 健康检查更新到 M454–M593）：QGIS canonical 只读 canvas、残留应用进程、git unpushed/dirty lines、预算/状态一致（今日 2026-12-25）、关键证据文件 M454–M593（PREREG/RESULTS 循环 + 关键 JSON + 报告/GOAL）；输出 `results/computer_use/m594_health_check.json`；
> - 运行维护三件套（只读/不训练/不采集）：`experiments/paper/nightly_audit.py`、`experiments/paper/check_status_numbers.py`、`experiments/paper/check_deliverable.py`；
> - 输出 `results/computer_use/M594_RESULTS.md`；**判定 594-health-ok = health 检查 ok（qgis ok + 无残留 + unpushed 0 + 预算一致 + 证据文件齐全）+ check_status_numbers 通过**；0 训练/0 采集；墙钟 ≤15 分钟。
> `moves:` 维护：Phase-2 关闭后只读健康检查与三件套核验。
> `expected_delta:` m594_health_check.json + M594_RESULTS.md 健康/审计状态；GOAL v3.12；changelog v3.39；判定 594-health-ok；0 训练/0 采集。
> `stop_rule:` 只读健康/维护检查：0 训练、0 采集、不启动应用（QGIS 只读 canvas）；不改既有结果 JSON；≤15 分钟。

## 1. 判定（锁定）
- **594-health-ok**：health ok + check_status_numbers 通过；
- **partial**：仅 git_unpushed 等可恢复项；**issue**：其他失败。

## 2. 边界
- 只读维护检查；0 训练/0 采集。
