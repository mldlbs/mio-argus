# M522 预注册（新一天预算重置后只读健康检查——QGIS canonical / 无残留应用进程 / git 同步 / 预算一致 / 证据文件 M454–M521；0 训练/0 采集）

> 日期：2026-12-24（新一天训练 0/600 分钟；采集 0 cap null；本步 **0 训练、0 采集**，只读健康检查；墙钟 ≤10 分钟）
> 背景：M521 完成跨日预算重置（date 2026-12-24、计数清零）后做新一天首次只读健康检查，确认 budget_ok、环境/状态/git/证据链干净。
> `moves:` 维护健康检查：预算日期/计数确认、QGIS canonical 校验、残留应用进程扫描、git 同步、证据 M454–M521 存在性（只读）。
> `expected_delta:` 写出 `results/computer_use/m522_health_check.json` + `results/computer_use/M522_RESULTS.md`；**判定 522-health-ok = 预算一致（date 2026-12-24、计数 0）+ QGIS canonical 精确 + 无残留进程 + unpushed 0 + 关键证据文件全在**；不满足记录 issue（QGIS 漂移则恢复 canonical 后复检并记录）；0 训练/0 采集。
> `stop_rule:` 只读检查（0 训练、0 采集；不启动应用；QGIS 仅 bridge canvas 只读/必要时 canonical 恢复）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **522-health-ok**：预算 ok、QGIS canonical ok、无残留、unpushed 0、关键文件齐全；
- **partial**：有可修复小问题；**fail**：环境/状态损坏。

## 2. 边界
- 只读健康检查；0 live/0 训练/0 采集。
