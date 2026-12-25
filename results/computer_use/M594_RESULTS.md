# M594 结果：H' Phase-2 关闭后维护模式只读健康检查 **594-health-ok**——QGIS canonical ok、无残留、unpushed 0、预算一致、证据 **375/375**；`check_status_numbers` OK、`nightly_audit` 0 FAIL、`check_deliverable` DELIVERABLE OK；0 训练/0 采集

> 日期：2026-12-25（今日训练 7 次/85.36 分钟 cap 600；采集 9 cap null）　预注册：`M594_PREREG.md`（594-health-ok = health ok + check_status_numbers 通过）

## 1. 健康检查（`experiments/computer_use/m594_health_check.py` → `results/computer_use/m594_health_check.json`）

| 检查项 | 结果 |
|---|---|
| QGIS canonical（scale 318059.1985124024、extent 匹配、bridge ok） | **ok** |
| 残留应用进程（inkscape/scribus/blender/gimp/pcbnew/freecad/kicad） | **[]** |
| git 同步（origin/master..HEAD） | **unpushed 0** |
| 状态/预算一致（date 今日 2026-12-25、train 85.36/600、collect_cap null） | **ok** |
| 关键证据文件 M454–M593（PREREG/RESULTS 循环 + 关键 JSON + 报告/GOAL） | **375/375 present**（missing []） |
| issues | [] |
| 判定 | **594-health-ok** |

- 维护三件套（只读）：`nightly_audit.py` → 0 FAIL（data_leak ACK 历史已确认；tests SKIP 为 pytest 输出解析提示）；`check_status_numbers.py` → **OK: 19 numbers and every cited file verified**；`check_deliverable.py` → **DELIVERABLE: OK**（armA OK / armB OK）。
- 注：dirty_lines 89–90 为既有未提交改动（AGENTS.md、duck_* 等，非本步）；本步仅提交指定 M594 文件。

## 2. 边界

- 只读健康/维护检查；0 训练/0 采集；H' Phase-2 负边界与路线 B 关闭维持不变（M593）；不宣称 H' 或任意界面已解。

## 3. 下一步（`M595`：维护模式只读周期检查/等待新路线授权；0 训练/0 采集）

- 预注册草案：保持维护模式（每轮只读核验 QGIS canonical、无残留、unpushed 0、预算/状态一致、`check_status_numbers` + `nightly_audit`/`check_deliverable`；0 训练/0 采集不启动新实验）；若用户/新预注册授权新路线（联网预训练骨干 10⁷–10⁸ 或放宽 >10⁸、新任务族/真实外观多样性、更强架构+正则），再按新预注册执行。当前无新授权则不重复旧实验配置。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M594：Phase-2 关闭后维护只读健康检查 **594-health-ok**（QGIS ok、无残留、unpushed 0、预算一致、证据 375/375；nightly_audit 0 FAIL、check_status_numbers OK、check_deliverable OK；0 训练/0 采集） |
