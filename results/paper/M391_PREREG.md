# M391 预注册（Sprint 3E live 复测：reset 选中失败 relaunch fallback + M389 single-head v6 策略，10 新任务 seed 4248；0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 14.8/600 分钟；采集 7、cap null；本步 **0 训练、0 采集**——live 不保存截图）；live ≤15 分钟
> 背景：M390 v6 live strong 9/10（有效策略 episode 9/9 全成功、11 步；唯一失败 task3 reset selection_failed）。本步不改策略/控制器，仅强化 reset：选中校验失败时在现有 3 次重定位点击之外增加 **relaunch fallback**（终止本次 Inkscape pid，重新启动同一临时 SVG，重做 `5`/红域检测/点击/选中校验，最多 1 次 relaunch），在 10 新任务（seed 4248）复测 v6。
> `moves:` M5-V 主场景多样性 Sprint 3E：消除 M387/M390 唯一剩余失败来源（reset 选中失败）并复现 v6 live strong。
> `expected_delta:` 策略 `policy_single_head_v6_m389.pt`（127,009 参数，x_norm=400；M389 verdict 3d-ok/adopted_v6 校验）；10 新 tasks（seed 4248；排除 manifests v1–v4 + M386 closed-loop + seed4242–4247 全部已有对）；每 task 新临时 SVG；最小化 QGIS（按标题）→ 启动 Inkscape → 等待屏内主窗 ≥900×600 → 强化前台聚焦 → 空白点击 + `5` + 0.65s → 中心裁剪红域≥15,000 + 点击 + 选中校验（Right1+CtrlS +2 / Left1+CtrlS 回起点，最多 3 次）；若仍失败则 **relaunch**（仅终止本次 pid+子进程，重新启动同一 SVG、重做窗口等待/聚焦/`5`/红域点击/选中校验，最多 1 次；记录 `relaunch_count`）；选中后 ≤8 步：392×248 截图 + target_x/400 → pred_x → dose 公式 → 方向键 → Ctrl+S 0.9s → 外部解析 `rect@x` → |x−target|≤2.0 成功停；每 task 清理本次 pid；结束恢复 QGIS 并 bridge 核对 canonical；**strong ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M391_RESULTS.md`+JSON。
> `stop_rule:` 一次 live ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；QGIS 最小化/恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口；不保存截图、不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/选中/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 Inkscape 对象水平位置任务；10 tasks seed4248；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
