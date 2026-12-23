# M514 结果：复现清单后只读健康检查 **health-ok**——QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、关键证据文件 167/167；0 训练/0 采集

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3、cap null）　预注册：`M514_PREREG.md`（514-health-ok = QGIS canonical 精确 + 无残留应用进程 + unpushed 0 + 关键证据文件全在）
> 成本：**0 训练、0 采集**（只读检查）。

---

## 1. 结果（只读：QGIS bridge canvas；psutil 扫描 Inkscape/Scribus/Blender/GIMP/pcbnew/FreeCAD/KiCad；git rev-list/status；AUTONOMY_STATE 预算；M454–M513 预注册/结果 + 关键 JSON + M486 缺口分析）

| 检查项 | 结果 |
|---|---|
| QGIS canonical | **ok**（scale 318059.1985124024，extent 精确一致） |
| 残留应用进程 | **无**（[]） |
| git 同步 | **unpushed = 0**；dirty 89 行为既有无关脏文件（不触碰） |
| 状态/预算一致 | **ok**（state v751、date 2026-12-23、train 6.78/600、collect 3 cap null） |
| 关键证据文件 | **167/167 存在** |
| issues | `[]` |
| **verdict** | **health-ok** |

- 结果 JSON：`results/computer_use/m514_health_check.json`。
- 结论：M513 复现清单后环境干净、状态/预算一致、证据链完整（167/167）、git 已同步。

## 2. 边界

- 只读健康检查；未改任何结果 JSON/环境；0 训练/0 采集。

## 3. 下一步（`M515`：报告关键数字 ↔ 结果 JSON 只读交叉审计——自动化核对核心断言数字；只读；0 训练/0 采集）

- 预注册草案：写只读审计脚本 `experiments/paper/m515_claim_number_audit.py`，从既有结果 JSON 直接重算/核对报告 §1 与 §6.2 核心断言：m507 success 20/20 steps 30、m498 four cats 78/80、m455/454/457/458 各 10/10、m488 exact 0.0625、m490 exact 0.0625、m500 exact 0.0625、m460 GPU 0.379–0.485ms、m492 per_task 12.92–41.85s、m506 right gt203 exact 1.0 & old exact 0.267、params 127,009（checkpoint state_dict 参数量）；输出 `results/computer_use/m515_claim_number_audit.json` + `results/computer_use/M515_RESULTS.md`；**判定 515-audit-ok = 所有核对项与 JSON 值一致（或如实记录不一致）且 check_status_numbers 通过**；0 训练/0 采集/0 推理（仅读 JSON/checkpoint 元数据）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M514：复现清单后只读健康检查 **health-ok**（QGIS canonical ok、无残留进程、unpushed 0、预算一致、证据 167/167；0 训练/0 采集） |
