# M435 预注册（M5-V 只读健康检查/维护；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**；只读检查，不启动 GUI/不联网/不修改环境）
> 背景：M433 FreeCAD 探针启动过 GUI、M434 文档收口后，做只读健康检查确认 QGIS canonical、无残留应用进程、git 同步。
> `moves:` M5-V 维护：确认 QGIS canonical、无残留应用进程、git 同步。
> `expected_delta:` 只读检查 QGIS bridge ping/canvas（scale 318059.1985124024 + extent canonical）、残留 Inkscape/Scribus/Blender/GIMP/pcbnew/FreeCAD/KiCad 进程、git status/unpushed；保存 `results/computer_use/m435_health_check.json` + `M435_RESULTS.md`；**判定 health-ok = QGIS canonical 且无残留应用进程；否则 record-only**；0 训练/0 采集。
> `stop_rule:` 一次只读检查 ≤5 分钟，0 训练/0 采集；仅读取状态并写 results/state；不启动 GUI/不联网/不改环境；不重训 Florence。

## 1. 判定（锁定）
- **health-ok**：QGIS ping/canvas ok 且 scale+extent canonical 且无残留应用进程；
- **health-record-only**：任一异常仅记录；0 训练/0 采集。

## 2. 边界
- 仅只读健康检查；无新实验/采集/训练；不重训 Florence。
