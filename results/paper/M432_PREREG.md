# M432 预注册（M5-V 只读健康检查/维护——QGIS canonical、无残留应用进程、git 同步；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**；只读检查，不启动 GUI/不联网/不修改环境）
> 背景：M395–M431 长线 M5-V 完成后（四类别 120/120 live + 成本 + 跨类别边界 + KiCad 第五候选边界），做只读健康检查确认环境 canonical 与清理状态。
> `moves:` M5-V 维护：确认 QGIS canonical、无残留应用进程、git 同步。
> `expected_delta:` 只读检查：① QGIS bridge `ping` 与 `canvas`（scale 318059.1985124024、extent canonical `[115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]`；若非 canonical 仅记录不修改）；② 枚举进程检查无 Inkscape/Scribus/Blender/GIMP/pcbnew 残留；③ `git status --short` 与 `git rev-list --count origin/master..HEAD` 记录；输出 `results/computer_use/m432_health_check.json` + `M432_RESULTS.md`；**判定 health-ok = QGIS bridge ok 且 canonical（scale+extent 精确）且无残留应用进程；否则 record-only（不修改）**；0 训练/0 采集。
> `stop_rule:` 一次只读检查 ≤5 分钟，0 训练/0 采集；仅读取状态并写 results/state；不启动 GUI/不联网/不改环境；不重训 Florence。

## 1. 判定（锁定）
- **health-ok**：QGIS ping/canvas ok 且 scale+extent canonical 且无残留应用进程；
- **health-record-only**：任一异常仅记录（不修改）；0 训练/0 采集。

## 2. 边界
- 仅只读健康检查；无新实验/采集/训练；不重训 Florence。
