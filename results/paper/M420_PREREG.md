# M420 预注册（GIMP 3 像素任务 v1 数据采集：30 tasks seed 20；392×248 观测 + 数值 target x；红层 x 控制 + headless XCF 外部校验；1 次采集 / 0 训练）

> 日期：2026-12-21（今日训练 1.9/600 分钟；采集 3→4、cap null；本步 **0 训练、1 次采集**）；live ≤20 分钟
> 背景：M418/M419 已建立第四非地图类别 GIMP 3 链路：headless GIMP Python 生成 XCF（白底 + `probe_red` 180×120 `#d33a3a`）；像素点击 Move 工具图标 (32,103) + 点击红层中心 + 方向键 ±1 px/键 + Ctrl+S；headless `Gimp.file_load` offsets 外部校验精确（d∈{1,3,6,10} 全部精确、选中校验回 60）。本步采集 GIMP 像素任务 v1 数据集：30 tasks seed 20，观测=392×248 窗口截图 + 数值 target_x，动作=像素点击 Move 工具 + 点击红层 + 方向键，外部校验=headless XCF offsets。
> `moves:` M5-V 主场景多样性：采集第四非地图类别 GIMP 3 光栅编辑的像素任务 v1 数据集（30 tasks，392×248 观测，headless XCF 外部校验）。
> `expected_delta:` 30 tasks（seed 20；start_x∈[24,196] 整数，k∈±{6,8,10,12,14,16,18,20,22,24,26,28,30}，target_x=start_x+k∈[12,216]；唯一对）；**单次 headless GIMP Python** 批量生成 30 个全新 `artifacts/computer_use/m5v/sprint3_gimp_v1/xcfs/task{NN}.xcf`（白底 + `probe_red` 180×120 `#d33a3a` @ (start_x,60)）；逐 task：启动 GIMP GUI（等主窗排除 `启动/Starting` splash；关闭小对话框；MoveWindow [120,80,1800,1050]；focus）；红域检测 area≥5,000；**像素点击 Move 工具图标 (32,103)** → 点击红域中心 → **选中校验**（`Right×1`+Ctrl+S → offsets x=start+1；`Left×1`+Ctrl+S → 回 start；每次最多重试 3 次）→ oracle 闭环 ≤8 步：每步 **392×248 窗口截图 PNG**（`pngs/task{NN}_step{S}.png`，记录 x_before/target_x/dose）→ `dose=clamp(round(target_x−x_cur),−15,15)` → `Right/Left`×dose → Ctrl+S 等 1.8s → headless 读取 `probe_red` offsets x 得 x_after（若未移动重试按键最多 3 次）→ |x−target|≤1.0 成功停；每 task 清理 pid+子进程；结束恢复 QGIS canonical（win maximize + set_extent + 校验 extent 精确）；**collected-ok = 30/30 有效 + 所有步 dx 精确 == dose（≤0.01）+ 392×248 PNG 唯一/非坏图 + 无残留 pid + QGIS canonical；partial = 24–29 有效；fail ≤23 或清理失败**；1 次采集（计数 4，cap null）、0 训练；保存 manifest.json + PNGs + `results/computer_use/m420_gimp_v1_collection.json` + `M420_RESULTS.md`。
> `stop_rule:` 一次采集 ≤20 分钟；0 训练、1 次采集（cap null）；仅 `artifacts/computer_use/m5v/sprint3_gimp_v1/` 数据与 `gimp_scratch/` 临时文件及本次启动 GIMP pid；只操作本次启动窗口；不碰用户文件/个人配置/网络；每 task 仅终止本次 pid+子进程；恢复 QGIS canonical 并核验；失败记录/中止并诊断；不重训 Florence。

## 1. 判定（锁定）
- **collected-ok**：30/30 有效 + 所有步 dx 精确 == dose + PNG 392×248 唯一非坏图 + 无残留 + QGIS canonical；
- **partial**：24–29 有效且清理通过；
- **fail**：≤23 有效或清理失败。

## 2. 边界
- 单 GIMP 红色图层 x 位置任务（1.0 px/键；容差 ±1.0）；30 tasks seed20；1 次采集/0 训练；不宣称策略/跨应用/成本；不重训 Florence。
