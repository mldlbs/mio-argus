# M595 预注册（维护模式只读周期检查/等待新路线授权；0 训练/0 采集/不启动应用）

> 日期：2026-12-25（今日训练 7 次/85.36 分钟，上限 600；采集 9、cap null；本步 **0 训练、0 采集**，只读维护检查；墙钟 ≤10 分钟）
> 背景：M593 已关闭路线 B 并记录 H' Phase-2 负边界；M594 健康检查 594-health-ok。当前无离线可行新路线（预训练骨干离线不可用；新任务族/真实外观多样性/更强架构需新预注册与授权）。本步维护模式只读周期检查：
> - 检查 QGIS canonical 只读 canvas、无残留应用进程、git unpushed 0、预算/状态一致、关键证据文件 M454–M594；`check_status_numbers.py`（+ 必要时 nightly_audit/check_deliverable）；输出 `results/computer_use/m595_maintenance.json` + `M595_RESULTS.md`；
> - 不重复已关闭配置（M555–M592）；不启动训练/采集；**判定 595-maintenance-ok = 检查通过且 check_status_numbers 通过**；0 训练/0 采集。
> `moves:` 维护：Phase-2 关闭后只读周期检查/等待新路线授权（0 采集）。
> `expected_delta:` m595_maintenance.json + M595_RESULTS.md 维护状态；GOAL v3.13；changelog v3.40；判定 595-maintenance-ok；0 训练/0 采集。
> `stop_rule:` 只读维护：0 训练、0 采集、不启动应用（QGIS 只读 canvas）；不改既有结果 JSON；≤10 分钟；不重复已关闭路线配置。

## 1. 判定（锁定）
- **595-maintenance-ok**：检查通过 + check_status_numbers 通过；
- **partial**：仅可恢复项；**issue**：其他失败。

## 2. 边界
- 只读维护检查；0 训练/0 采集。
