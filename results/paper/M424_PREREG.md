# M424 预注册（GIMP 策略 v1 near-target/小偏移 live 评测；10 新任务 seed 23，k∈±{1,2,3,4,5}；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**——live 不保存数据集截图）；live ≤15 分钟
> 背景：M421 GIMP 策略 v1 离线 learnable（near_target_exact 0.8028）；M422（seed21）live strong 10/10 + M423（seed22）live strong 10/10 = 20/20（err 0–1）。本步验证 **near-target/小偏移** live：10 新任务 seed 23，k∈±{1,2,3,4,5}（目标距离 1–5 px），同策略/同 M422–M423 协议。
> `moves:` M5-V 主场景多样性：验证 GIMP 3 光栅编辑策略 v1 在 near-target/小偏移任务的 live 像素-only 控制（第四类别 near-target 重点）。
> `expected_delta:` 策略 `policy_gimp_v1_m421.pt`（127,009 参数，x_norm=400，tol ±1.0，max_keys 15；M421 learnable）；10 新 tasks（seed 23；k∈±{1,2,3,4,5}；start∈[24,196] int、target∈[12,216]；排除 M420 seed20 + M422 seed21 + M423 seed22 共 50 对）；单次 headless GIMP Python 生成 10 个全新 XCF 到 `gimp_scratch/m424_live/task{NN}.xcf`；同 M422/M423 协议（等主窗排除 splash → 关闭小对话框 → MoveWindow [120,80,1800,1050] → focus → 红域检测 area≥5,000 → 像素点击 Move 工具图标 (32,103) → 点击红域中心 → 选中校验 Right1/Left1（重试≤3）→ 策略闭环 ≤8 步：392×248 截图仅内存 + target_x/400 → pred_x → dose=clamp(round(target_x−pred_x),−15,15) → Right/Left×dose → Ctrl+S 1.8s → headless XCF offsets；|x−target|≤1.0 成功停）；每 task 清理 pid+子进程；结束恢复 QGIS canonical（win maximize+set_extent+校验 extent）；**strong ≥8/10 成功且 10/10 reset/选中/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M424_RESULTS.md`+JSON。
> `stop_rule:` 一次 live ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/gimp_scratch/` 临时 XCF/脚本/截图与本次启动 GIMP pid；只操作本次启动窗口；不保存数据集截图、不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical 并核验；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤1.0 且 ≤8 步）且 10/10 起点/选中/清理通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复/清理通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 GIMP 红色图层 x 位置任务（1.0 px/键；容差 ±1.0）；near-target 距离 1–5；10 tasks seed23；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
