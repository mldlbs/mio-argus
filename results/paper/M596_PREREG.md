# M596 预注册（维护模式只读周期检查/等待新路线授权；0 训练/0 采集）

> 日期：2026-12-25（今日训练 7 次/85.36 分钟，上限 600；采集 9、cap null；本步 **0 训练、0 采集**，只读维护检查；墙钟 ≤10 分钟）
> 背景：H' Phase-2 负边界与路线 B 关闭（M593）；M594 594-health-ok、M595 595-maintenance-ok。无离线可行新路线（需预训练骨干下载/新任务族/更强架构授权）。本步维护模式只读周期检查：QGIS canonical、无残留应用进程、unpushed 0、预算/状态一致、证据文件 M454–M595；`check_status_numbers.py`；输出 `results/computer_use/m596_maintenance.json` + `M596_RESULTS.md`；**判定 596-maintenance-ok = 检查通过 + check_status_numbers 通过**；0 训练/0 采集；不重复已关闭配置。
> `moves:` 维护：Phase-2 关闭后只读周期检查/等待新路线授权（0 采集）。
> `expected_delta:` m596_maintenance.json + M596_RESULTS.md 维护状态；GOAL v3.14；changelog v3.41；判定 596-maintenance-ok；0 训练/0 采集。
> `stop_rule:` 只读维护：0 训练、0 采集、不启动应用（QGIS 只读 canvas）；不改既有结果 JSON；≤10 分钟；不重复已关闭路线配置。

## 1. 判定（锁定）
- **596-maintenance-ok**：检查通过 + check_status_numbers 通过；
- **partial**：仅可恢复项；**issue**：其他失败。

## 2. 边界
- 只读维护检查；0 训练/0 采集。
