# M504 预注册（Scribus 诊断收口后只读健康检查与状态同步——QGIS canonical / 无残留应用进程 / git 同步 / 预算一致 / 证据文件 M454–M503；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，只读健康检查；墙钟 ≤10 分钟）
> 背景：P0/P1/P2 诊断/P3 收口后做只读健康检查，确认环境/状态/git/证据链干净，为后续（可选 Scribus 右侧修复或论文收尾）做准备。
> `moves:` 维护健康检查：QGIS canonical 校验、残留应用进程扫描、git 同步、状态/预算一致性、M454–M503 关键证据文件存在性（只读）。
> `expected_delta:` 写出 `results/computer_use/m504_health_check.json` + `results/computer_use/M504_RESULTS.md`；**判定 504-health-ok = QGIS canonical scale/extent 精确 + 无残留 Inkscape/Scribus/Blender/GIMP/pcbnew/FreeCAD/KiCad 进程 + unpushed 0 + 关键证据文件全在**；不满足则记录 issue；0 训练/0 采集。
> `stop_rule:` 只读检查（0 训练、0 采集；不启动应用；QGIS 仅 bridge canvas 只读）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **504-health-ok**：QGIS canonical ok、无残留、unpushed 0、关键文件齐全；
- **partial**：有可修复小问题；**fail**：环境/状态损坏。

## 2. 边界
- 只读健康检查；0 live/0 训练/0 采集。
