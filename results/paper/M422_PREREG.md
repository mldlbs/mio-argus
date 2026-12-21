# M422 预注册（GIMP 策略 v1 live 像素-only 评测；10 新任务 seed 21；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**——live 不保存数据集截图）；live ≤15 分钟
> 背景：M420 建成 GIMP 3 像素任务 v1 数据（collected-ok 30/30；46 步/46 张 392×248 PNG；1.0 px/键；容差 ±1.0；headless XCF offsets 外部校验）；M421 训练 GIMP single-head 策略 v1 离线 **learnable**（固定留出 157 配对：x MAE 0.3002 px、dose exact 0.879、hit±1 1.0、near_target_exact 0.8028、no_op 1.0/0.8；8/10 截图 exact 1.0，2/10 弱）。本步在 10 个**新任务（seed 21）**上做 live 像素-only 闭环评测。
> `moves:` M5-V 主场景多样性：在第四非地图类别 GIMP 3 光栅编辑上验证像素策略 v1 live 闭环（红层 x 位置任务族）。
> `expected_delta:` 策略 `policy_gimp_v1_m421.pt`（`PixelPolicyInkscapeXOnly` 127,009 参数，x_norm=400，tol ±1.0，max_keys 15；M421 verdict ∈ learnable/partial 校验）；10 新 tasks（seed 21；同 M420 规则 start∈[24,196] int、k∈±{6..30 even}、target∈[12,216]；排除 M420 seed20 全部 30 对）；单次 headless GIMP Python 生成 10 个全新 XCF 到 `gimp_scratch/m422_live/task{NN}.xcf`；逐 task：最小化 QGIS（按标题）→ 启动 GIMP GUI → 等主窗排除 `启动/Starting` splash → 关闭小对话框 → `MoveWindow` [120,80,1800,1050] → `focus_fixed` → 红域检测 area≥5,000 → 像素点击 Move 工具图标 (32,103) → 点击红域中心 → **选中校验**（`Right×1`+Ctrl+S → offsets x=start+1；`Left×1`+Ctrl+S → 回 start；每次最多重试 3 次）→ 策略闭环 ≤8 步：392×248 截图（仅内存，不保存）+ target_x/400 → pred_x → dose=clamp(round(target_x−pred_x),−15,15) → `Right/Left`×dose → Ctrl+S 等 1.8s → headless 读取 `probe_red` offsets 得 x_after（若未移动重试按键最多 3 次）→ |x−target|≤1.0 成功停；每 task 清理本次 pid+子进程；结束恢复 QGIS canonical（win maximize + set_extent + 校验 extent 精确）；记录每步 pred_x/action_dose/x_before/x_after/err、selection、cleanup；**strong ≥8/10 成功且 10/10 reset/选中/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M422_RESULTS.md`+JSON。
> `stop_rule:` 一次 live ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/gimp_scratch/` 临时 XCF/脚本/截图与本次启动 GIMP pid；只操作本次启动窗口；不保存数据集截图、不碰用户文件/个人配置/网络；仅终止本次 pid+子进程；恢复 QGIS canonical 并核验；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤1.0 且 ≤8 步）且 10/10 起点/选中/清理通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复/清理通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 GIMP 红色图层 x 位置任务（1.0 px/键；容差 ±1.0）；10 tasks seed21；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
