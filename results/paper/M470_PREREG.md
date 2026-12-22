# M470 预注册（只读健康检查维护——QGIS canonical / 无残留应用进程 / git 同步 / 状态预算一致 / 关键证据文件；0 训练/0 采集）

> 日期：2026-12-22（今日训练 190.1/600 分钟；采集 1、cap null；本步 **0 训练、0 采集**，只读健康检查；墙钟 ≤10 分钟）
> 背景：纠偏闭环（M437–M469）后做环境/状态健康检查，确认多轮 live 评测与长训练日无残留副作用。
> `moves:` 维护健康检查：QGIS canonical 校验、残留应用进程扫描、git 同步、状态/预算一致性、M454–M469 关键证据文件存在性（只读）。
> `expected_delta:` 写出 `results/computer_use/m470_health_check.json` + `results/computer_use/M470_RESULTS.md`；**判定 470-health-ok = QGIS canonical scale/extent 精确 + 无残留 Inkscape/Scribus/Blender/GIMP/pcbnew/FreeCAD/KiCad 进程 + unpushed 0 + 关键证据文件全在**；不满足则记录 issue 列表；0 训练/0 采集。
> `stop_rule:` 只读检查（0 训练、0 采集；不启动应用；QGIS 仅 bridge canvas 只读；若漂移只允许 `win maximize`+`set_extent` canonical 恢复并复核）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **470-health-ok**：QGIS canonical ok、无残留、unpushed 0、关键文件齐全；
- **partial**：有可修复小问题（如 git 未同步）；**fail**：环境/状态损坏。

## 2. 边界
- 只读健康检查；0 live/0 训练/0 采集。
