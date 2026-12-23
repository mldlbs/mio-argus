# M520 预注册（维护与只读健康检查——含跨日预算重置处理；QGIS canonical / 无残留应用进程 / git 同步 / 预算一致 / 证据文件 M454–M519；0 训练/0 采集）

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**，只读健康检查 + 必要时预算跨日重置；墙钟 ≤10 分钟）
> 背景：M519 后例行维护；若当前日期与 state `budget.date` 不一致，按 AUTONOMY 规则将 `budget.date` 重置为今日并清零当日 train/collect 计数（cap 规则不变）；随后只读健康检查。
> `moves:` 维护：预算跨日重置（如需）+ 只读健康检查（QGIS canonical、残留进程、git 同步、预算一致、证据 M454–M519）；0 采集。
> `expected_delta:` 若跨日则更新 `AUTONOMY_STATE.json` budget.date/计数；写出 `results/computer_use/m520_health_check.json` + `M520_RESULTS.md`；**判定 520-health-ok = 预算一致 + QGIS canonical 精确 + 无残留进程 + unpushed 0 + 关键证据文件全在**；0 训练/0 采集。
> `stop_rule:` 只读健康检查 + 仅必要时预算日期重置；0 训练、0 采集；不启动应用（QGIS 仅 bridge canvas 只读/必要时 canonical 恢复）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **520-health-ok**：预算一致、QGIS canonical ok、无残留、unpushed 0、关键文件齐全；
- **partial**：有可修复小问题；**fail**：环境/状态损坏。

## 2. 边界
- 维护/健康检查；0 live/0 训练/0 采集。
