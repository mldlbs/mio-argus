# M408 预注册（Scribus 策略 v1 混合偏移 live 复现；10 新任务 seed 15；0 训练/0 采集）

> 日期：2026-12-21（今日训练 1.2/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**——live 不保存截图）；live ≤15 分钟
> 背景：M406 Scribus 策略 v1 大偏移 live **strong 10/10**（seed13，|Δ| 8–30 pt）；M407 near-target live **strong 10/10**（seed14，|Δ| 3–8 pt）；合计 20/20。本步做第三次独立 live 复现：10 新任务 seed 15，k 混合抽取自 {2,3,4,5,6,7,8,10,12,14,16,18,20,22,24,26,28,30}，同策略/同 M406–M407 协议，确认稳定性。
> `moves:` M5-V 主场景多样性：Scribus DTP 策略 v1 混合偏移 live 第三次独立复现（seed15），确认稳定后考虑第三类别或成本/8B 对照。
> `expected_delta:` 策略 `policy_scribus_v1_m405.pt`（127,009 参数，x_norm=400，step 1.0 pt，tol ±1.0，max_keys 15；M405 learnable）；10 新 tasks（seed 15；k∈±{2,3,4,5,6,7,8,10,12,14,16,18,20,22,24,26,28,30}；start∈[24,216]、target∈[12,236]；排除 M404 seed12 + M406 seed13 + M407 seed14 共 50 对）；单次 headless Scribus Scripter 生成 10 个全新 SLA 到 `scribus_scratch/m408_live_task{NN}.sla`；同 M407 协议（`focus_scribus` 标题栏实际 y+14；红域 12 次重试 + 失焦重置前；点击红域中心；选中校验 Right1/Left1；策略闭环 ≤8 步：392×248 截图不保存 + target_x/400 → pred_x → dose=clamp(round(target_x−pred_x),−15,15) → 方向键 → Ctrl+S 1.0s → 解析 SLA 页内 x；|x−target|≤1.0 成功停）；每 task 清理 pid+子进程；结束恢复 QGIS 并 bridge 核对 canonical；**strong ≥8/10 成功且 10/10 reset/选中/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M408_RESULTS.md`+JSON。
> `stop_rule:` 一次 live ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/scribus_scratch/` 临时 SLA 与本次启动 Scribus pid；只操作本次启动窗口；不保存截图、不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤1.0 且 ≤8 步）且 10/10 起点/选中/清理通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复/清理通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 Scribus 红矩形水平位置任务（180×120 pt；1.0 pt/键；容差 ±1.0）；混合偏移 k∈±{2..30}；10 tasks seed15；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
