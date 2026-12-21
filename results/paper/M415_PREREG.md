# M415 预注册（Blender 策略 v1 near-target/小偏移 live 评测；10 新任务 seed 19，k∈±{1,2,3,4,5}；0 训练/0 采集）

> 日期：2026-12-21（今日训练 1.9/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**——live 不保存数据集截图）；live ≤15 分钟
> 背景：M412 Blender 策略 v1 离线 learnable（near_target_exact 1.0）；M413（seed17）live strong 10/10 + M414（seed18）live strong 10/10 = 20/20（err 全 0.0）。本步验证 **near-target/小偏移** live：10 新任务 seed 19，k∈±{1,2,3,4,5}（目标距离 1–5 单位），同策略/同 M413–M414 协议。
> `moves:` M5-V 主场景多样性：验证 Blender 3D 策略 v1 在 near-target/小偏移任务的 live 像素-only 控制（第三类别 near-target 重点）。
> `expected_delta:` 策略 `policy_blender_v1_m412.pt`（127,009 参数，x_norm=20，tol ±0.25，max_units 8；M412 learnable）；10 新 tasks（seed 19；k∈±{1,2,3,4,5}；start∈[-6,6] int、target∈[-8,8]；排除 M411 seed16 + M413 seed17 + M414 seed18 共 50 对）；单次 headless Blender 生成 10 个全新 `.blend` 到 `blender_scratch/m415_live/task{NN}.blend`；同 M413/M414 协议（MoveWindow [120,80,1800,1050] → 点击空白关闭启动页 → 品红检测 → 点击中心 → 选中校验 `G X 1 Enter`/`G X -1 Enter`（重试≤3）→ 策略闭环 ≤8 步：392×248 截图仅内存 + target_x/20 → pred_x → dose=clamp(round(target_x−pred_x),−8,8) → `G X <signed int> Enter`（重试≤3）→ Ctrl+S 1.4s → headless `ProbeCube.location.x`；|x−target|≤0.25 成功停）；每 task 清理 pid+子进程；结束恢复 QGIS 并 bridge 核对 canonical；**strong ≥8/10 成功且 10/10 reset/选中/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M415_RESULTS.md`+JSON。
> `stop_rule:` 一次 live ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/blender_scratch/` 临时 `.blend` 与本次启动 Blender pid；只操作本次启动窗口；不保存数据集截图、不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤0.25 且 ≤8 步）且 10/10 起点/选中/清理通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复/清理通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 Blender 品红立方体 x 位置任务（1.0 单位/数字；容差 ±0.25）；near-target 小偏移（距离 1–5 单位）；10 tasks seed19；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
