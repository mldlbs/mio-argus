# M406 预注册（Scribus 策略 v1 live 像素-only 评测；10 新任务 seed 13；0 训练/0 采集）

> 日期：2026-12-21（今日训练 1.2/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**——live 不保存截图）；live ≤15 分钟
> 背景：M404 建成 Scribus v1 数据（30 tasks/46 步/46 张 392×248 PNG；1.0 pt/键；容差 ±1.0；SLA 页内 x 外部校验）；M405 训练 Scribus single-head 策略 v1 离线 **learnable**（固定留出 157 配对：x MAE 0.1479 pt、dose exact 1.0、near_target_exact 1.0、no_op 1.0/1.0；10/10 截图全对）。本步在 10 个**新任务（seed 13）**上做 live 像素-only 闭环评测。
> `moves:` M5-V 主场景多样性：在第二非地图类别 Scribus DTP 上验证像素策略 v1 live 闭环（清洁最小红矩形任务族）。
> `expected_delta:` 策略 `policy_scribus_v1_m405.pt`（`PixelPolicyInkscapeXOnly` 127,009 参数，x_norm=400，step 1.0 pt，tol ±1.0，max_keys 15；M405 verdict ∈ learnable/partial 校验）；10 新 tasks（seed 13；同 M404 规则 start∈[24,216]、k∈±{6..30 even}、target∈[12,236]；排除 M404 seed12 全部对）；单次 headless Scribus Scripter 生成 10 个全新 1 页 1 红矩形 SLA 到 `scribus_scratch/m406_live_task{NN}.sla`；逐 task：最小化 QGIS（按标题）→ 启动 Scribus → 循环处理模态（预期无）→ 等待白页 bbox → `focus_window_no_restore` 记录 fg_ok → 红域检测（最多 4 次重试 0.6s）→ 点击红域中心 → **选中校验**（Right×1+Ctrl+S → 页内 x=start+1.0；Left×1+Ctrl+S → 回 start；最多 3 次）→ 策略闭环 ≤8 步：392×248 窗口截图（不保存）+ target_x/400 → pred_x → dose=clamp(round(target_x−pred_x),−15,15)（1.0 pt/键；dose=0 则无方向键）→ 方向键 → Ctrl+S 等 1.0s → 解析 SLA 页内 x 得 x_after；|x−target|≤1.0 成功停；每 task 清理本次 pid+子进程；结束恢复 QGIS 并 bridge 核对 canonical；记录每步 pred_x/action_dose/x_before/x_after/step_err、selection、cleanup；**strong ≥8/10 成功且 10/10 reset/选中/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M406_RESULTS.md`+JSON。
> `stop_rule:` 一次 live ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/scribus_scratch/` 临时 SLA 与本次启动 Scribus pid；只操作本次启动窗口；不保存截图、不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤1.0 且 ≤8 步）且 10/10 起点/选中/清理通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复/清理通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 Scribus 红矩形水平位置任务（180×120 pt；1.0 pt/键；容差 ±1.0）；10 tasks seed13；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
