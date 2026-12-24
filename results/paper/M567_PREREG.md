# M567 预注册（M565/M566 收口后只读健康检查：QGIS canonical、无残留进程、git 同步、状态/预算一致、M454–M566 证据文件；0 训练/0 采集）

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**，只读健康检查；墙钟 ≤10 分钟）
> 背景：M565 live 稳健视觉伺服（GIMP 留出 ≤1 键 18/20=0.90、审计误差 ≤1 px）与 M566 收口完成；在进入 Phase-2 A/B 规划前做只读健康检查，核实环境/状态/git/证据完整性。
> `moves:` Maintenance：M565/M566 收口后的只读健康检查与状态同步（0 采集）。
> `expected_delta:` `results/computer_use/m567_health_check.json` + `M567_RESULTS.md` 健康状态；**判定 567-health-ok = QGIS canonical ok + 无残留应用进程 + unpushed 0 + 预算一致 + 关键证据文件齐全**；0 训练/0 采集。
> `stop_rule:` 只读健康检查：0 训练、0 采集、不启动应用（仅 QGIS bridge 只读 canvas）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **567-health-ok**：qgis ok + leftovers 空 + unpushed 0 + budget ok + 证据文件无缺失；
- **partial**：仅 git_unpushed（可用代理重推后恢复）；**issue**：其他项失败。

## 2. 边界
- 只读健康检查；0 训练/0 采集/不启动应用。
