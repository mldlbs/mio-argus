# M595 结果：维护模式只读周期检查 **595-maintenance-ok**——QGIS canonical ok、无残留、unpushed 0、预算一致、证据 **378/378**；`check_status_numbers` OK；0 训练/0 采集

> 日期：2026-12-25（今日训练 7 次/85.36 分钟 cap 600；采集 9 cap null）　预注册：`M595_PREREG.md`（595-maintenance-ok = 检查通过 + check_status_numbers 通过）
> 成本：**0 训练、0 采集**；只读维护检查（`experiments/computer_use/m595_maintenance.py` → `results/computer_use/m595_maintenance.json`）。

## 1. 检查结果

| 检查项 | 结果 |
|---|---|
| QGIS canonical（只读 canvas） | **ok** |
| 残留应用进程 | **[]** |
| git 同步 | **unpushed 0** |
| 预算/状态一致（今日 2026-12-25、train 85.36/600、collect_cap null） | **ok** |
| 关键证据文件 M454–M594 | **378/378 present**（missing []） |
| issues | [] |
| `check_status_numbers.py` | **OK: 19 numbers and every cited file verified** |
| 判定 | **595-maintenance-ok** |

## 2. 状态

- 维持维护模式：H' Phase-2 负边界（M593）与路线 B 关闭不变；不重复旧配置（M555–M592）；无新授权不启动训练/采集。等待新路线授权（预训练骨干下载/放宽 >10⁸ 边界、新任务族/真实外观多样性重设计、更强架构+正则）。

## 3. 下一步（`M596`：维护模式只读周期检查/等待新路线授权；0 训练/0 采集）

- 继续只读维护核验（QGIS canonical、无残留、unpushed 0、预算/状态一致、check_status_numbers）；无新预注册路线不启动训练/采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M595：维护模式只读周期检查 **595-maintenance-ok**（QGIS ok、无残留、unpushed 0、预算一致、证据 378/378、check_status_numbers OK；0 训练/0 采集） |
