# M494 预注册（最终只读健康检查与状态同步——P0/P1 收口后；QGIS canonical / 无残留应用进程 / git 同步 / 预算一致 / 证据文件 M454–M493；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，只读健康检查；墙钟 ≤10 分钟）
> 背景：P0 VLM 基线（M488/M490）、P1 端到端成本（M492）与收口文档（M489/M491/M493）完成后做最终健康检查与状态同步，确认环境/状态/git/证据链干净，为 P2 泛化或 P3 论文口径做准备。
> `moves:` 维护健康检查：QGIS canonical 校验、残留应用进程扫描、git 同步、状态/预算一致性、M454–M493 关键证据文件存在性（只读）。
> `expected_delta:` 写出 `results/computer_use/m494_health_check.json` + `results/computer_use/M494_RESULTS.md`；**判定 494-health-ok = QGIS canonical scale/extent 精确 + 无残留 Inkscape/Scribus/Blender/GIMP/pcbnew/FreeCAD/KiCad 进程 + unpushed 0 + 关键证据文件全在**；不满足则记录 issue；0 训练/0 采集。
> `stop_rule:` 只读检查（0 训练、0 采集；不启动应用；QGIS 仅 bridge canvas 只读）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **494-health-ok**：QGIS canonical ok、无残留、unpushed 0、关键文件齐全；
- **partial**：有可修复小问题；**fail**：环境/状态损坏。

## 2. 边界
- 只读健康检查；0 live/0 训练/0 采集。
