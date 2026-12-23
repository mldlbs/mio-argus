# M504 结果：Scribus 诊断收口后只读健康检查 **health-ok**——首次检查发现 **QGIS canonical 漂移**（scale 26438.88 / extent 窄），经 bridge maximize+set_extent 恢复 canonical 后复检 ok；无残留应用进程、unpushed 0、预算一致、关键证据文件 141/141；0 训练/0 采集

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null）　预注册：`M504_PREREG.md`（504-health-ok = QGIS canonical 精确 + 无残留应用进程 + unpushed 0 + 关键证据文件全在）
> 成本：**0 训练、0 采集**（只读检查 + QGIS canonical 恢复操作）。

---

## 1. 结果（只读：QGIS bridge canvas；psutil 扫描 Inkscape/Scribus/Blender/GIMP/pcbnew/FreeCAD/KiCad；git rev-list/status；AUTONOMY_STATE 预算；M454–M503 预注册/结果 + 关键 JSON + M486 缺口分析）

| 检查项 | 首次 | 恢复后复检 |
|---|---|---|
| QGIS canonical | **漂移**：scale 26438.87591118857，extent [116.2792…, 40.3046…, 116.5025…, 40.4462…]（canvas rect [300,123,1956,1241]） | **ok**（scale 318059.1985124024，extent 精确；经 bridge `win maximize` + `set_extent` canonical 恢复） |
| 残留应用进程 | 无（[]） | 无（[]） |
| git 同步 | unpushed = 0；dirty 90 行为既有无关脏文件 | unpushed = 0；dirty 91（含本步新增脚本/结果） |
| 状态/预算一致 | ok（state v741、date 2026-12-23、train 2.1/600、collect 2 cap null） | ok |
| 关键证据文件 | **141/141** 存在 | 141/141 |
| issues | `["qgis_canonical_drift"]` | `[]` |
| **verdict** | issue | **health-ok** |

- 结果 JSON：`results/computer_use/m504_health_check.json`（最终为 health-ok 版本）。
- 结论：Scribus 诊断收口后环境/状态/证据链完整；健康检查发现 QGIS 画布被缩放/平移到非 canonical 状态（未查明外部来源；本期无应用残留进程），已按章程恢复 canonical（scale 318059.1985124024 + extent 精确）并复检通过。

## 2. 边界

- 只读健康检查 + QGIS canonical 恢复（未改结果 JSON/环境其他部分）；0 训练/0 采集。

## 3. 下一步（`M505`：Scribus 右侧域外修复路线 prereg + 目标采集——可选 P2 修复；0 训练，采集 1 次）

- 预注册草案：针对 M498/M502 的 x>203 域外外推失败，新 seed 生成约 15–20 个 **右侧覆盖任务**（start_x 偏向 190–236、target 覆盖 12–236 1.0 pt/键），用既有 m404 协议采集（只采 PNG，1 次采集会话，≤30 分钟，自有 pid 清理，QGIS canonical 不动/核验；采集后 20 分钟内不再训练/采集）；随后 M506 用原数据+右侧新数据训练 127k 策略（约 2–4 分钟）并在 M507 重跑同 20 live 任务验证是否修复；若采集或训练失败按 §5 降级并记录边界。**505-collect-ok = 新右侧任务采集全部有效并保存 manifest/PNG**；0 训练。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M504：Scribus 诊断收口后只读健康检查 **health-ok**（首次 QGIS canonical 漂移→bridge 恢复 canonical 后复检 ok；无残留进程、unpushed 0、预算一致、证据 141/141；0 训练/0 采集） |
