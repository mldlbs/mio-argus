# M413 预注册（Blender 策略 v1 live 像素-only 评测；10 新任务 seed 17；0 训练/0 采集）

> 日期：2026-12-21（今日训练 1.9/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**——live 不保存数据集截图）；live ≤15 分钟
> 背景：M411 建成 Blender 3D 像素任务 v1 数据（collected-ok 30/30；32 步/32 张 392×248 PNG；1.0 单位/数字；容差 ±0.25；headless `.blend location.x` 外部校验）；M412 训练 Blender single-head 策略 v1 离线 **learnable**（固定留出 68 配对：x MAE 0.0013 单位、dose exact 1.0、near_target_exact 1.0、no_op 1.0/1.0；6/6 截图全对）。本步在 10 个**新任务（seed 17）**上做 live 像素-only 闭环评测。
> `moves:` M5-V 主场景多样性：在第三非地图类别 Blender 3D 上验证像素策略 v1 live 闭环（品红立方体 x 位置任务族）。
> `expected_delta:` 策略 `policy_blender_v1_m412.pt`（`PixelPolicyInkscapeXOnly` 127,009 参数，x_norm=20，tol ±0.25，max_units 8；M412 verdict ∈ learnable/partial 校验）；10 新 tasks（seed 17；同 M411 规则 start∈[-6,6] int、k∈±{2,3,4,5,6,7,8,10,12}、target∈[-8,8]；排除 M411 seed16 全部 30 对）；单次 headless Blender 生成 10 个全新 `.blend` 到 `blender_scratch/m413_live_task{NN}.blend`（品红 ProbeCube size 2.0 位于 start_x）；逐 task：最小化 QGIS（按标题）→ 启动 Blender GUI → 等窗口并 `MoveWindow` 到 [120,80,1800,1050] → `focus_fixed` → 点击视口空白（rr+300,300）关闭启动页 → 品红检测（area≥3,000）→ 点击中心 → **选中校验**（`G X 1 Enter`+Ctrl+S → headless x=start+1.0；`G X -1 Enter`+Ctrl+S → 回 start；每次最多重试 3 次并重新点击品红中心）→ 策略闭环 ≤8 步：392×248 窗口截图（仅内存，不保存）+ target_x/20 → pred_x → dose=clamp(round(target_x−pred_x),−8,8) → `G X <signed int> Enter`（负数先 `-`，数字逐字符，按键重试最多 3 次）→ Ctrl+S 等 1.4s → headless 读取 `ProbeCube.location.x` 得 x_after；|x−target|≤0.25 成功停；每 task 清理本次 pid+子进程；结束恢复 QGIS 并 bridge 核对 canonical；记录每步 pred_x/action_dose/x_before/x_after/err、selection、cleanup；**strong ≥8/10 成功且 10/10 reset/选中/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M413_RESULTS.md`+JSON。
> `stop_rule:` 一次 live ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/blender_scratch/` 临时 `.blend` 与本次启动 Blender pid；只操作本次启动窗口；不保存数据集截图、不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤0.25 且 ≤8 步）且 10/10 起点/选中/清理通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复/清理通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 Blender 品红立方体 x 位置任务（1.0 单位/数字；容差 ±0.25）；10 tasks seed17；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
