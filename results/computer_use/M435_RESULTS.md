# M435 结果：M5-V 只读健康检查/维护 **health-ok**——QGIS canonical、无残留应用进程、unpushed=0

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M435_PREREG.md`（health-ok = QGIS ping/canvas ok 且 scale+extent canonical 且无残留应用进程；否则 record-only）
> 成本：**0 训练、0 采集**（只读检查）；不启动 GUI/不联网/不修改环境。

---

## 1. 检查结果

- **QGIS bridge**：ping ok（3.44.15-Solothurn，pid 23908）；canvas ok，rect [300,123,1956,1241]，scale **318059.1985124024**，extent **`[115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]`** → **canonical = true**。
- **残留应用进程**：Inkscape/Scribus/Blender/GIMP/pcbnew/FreeCAD/KiCad 枚举 **0 个**。
- **git**：`unpushed = 0`；`git status --short` 90 行（均为先前存在的无关 dirty 文件；未改动/未提交）。
- **判定 health-ok**；结果 `results/computer_use/m435_health_check.json`。

## 2. 边界

- 仅只读健康检查；无新实验/采集/训练；不重训 Florence。

## 3. 下一步（`M436`：只读健康检查/维护；0 训练/0 采集）

- 预注册草案：同 M435 只读检查（QGIS canonical、无残留应用进程、git 同步）；若环境异常仅记录；保存 `M436_RESULTS.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M435：M5-V 只读健康检查 **health-ok**（QGIS canonical scale 318059.20 + extent 精确；无残留应用进程；unpushed=0；git status 90 行均为既有无关 dirty 文件；0 训练/0 采集）；下一步 M436 只读健康检查 |
