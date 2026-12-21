# M411 预注册（Blender 3D 像素任务 v1 数据采集：30 tasks seed 16；392×248 观测 + 数值 target x；品红立方体 x 控制 + headless `.blend` 外部校验；1 次采集 / 0 训练）

> 日期：2026-12-21（今日训练 1.2/600 分钟；采集 2→3、cap null；本步 **0 训练、1 次采集**）；live ≤20 分钟
> 背景：M409/M410 已建立第三非地图类别 Blender 3D 链路：品红 ProbeCube（size 2.0）+ 像素检测/点击 + `G`→`X`→数字→`Enter` 精确移动（1 单位/数字）+ headless `ProbeCube.location.x` 外部校验；d∈{1,3,6,10} 精确、选中校验回 0。本步采集 Blender 像素任务 v1 数据集：30 tasks seed 16，观测=392×248 窗口截图 + 数值 target_x，动作=点击立方体 + `G X <signed int> Enter`，外部校验=headless `.blend location.x`。
> `moves:` M5-V 主场景多样性：采集第三非地图类别 Blender 3D 的像素任务 v1 数据集（30 tasks，392×248 观测，`.blend` 外部校验），扩展可验证 GUI 训练数据引擎到 3D 创作类别。
> `expected_delta:` 30 tasks（seed 16；start_x∈[-6,6] 整数，k∈±{2,3,4,5,6,7,8,10,12}，target_x=start_x+k∈[-8,8]；唯一对）；**单次 headless Blender** 批量生成 30 个全新 `artifacts/computer_use/m5v/sprint3_blender_v1/blends/task{NN}.blend`（品红 ProbeCube size 2.0 位于 (start_x,0,0)）；逐 task：启动 Blender GUI → `MoveWindow` 到 [120,80,1800,1050] → `focus_fixed` → 点击视口空白关闭启动页 → 等待品红检测（area≥3,000）→ 点击中心 → **选中校验**（`G X 1 Enter`+Ctrl+S → headless x=start+1.0；`G X -1 Enter`+Ctrl+S → 回 start；每次按键序列最多重试 3 次并重新点击品红中心）→ oracle 闭环 ≤8 步：每步 **392×248 窗口截图 PNG**（`pngs/task{NN}_step{S}.png`，记录 x_before/target_x/dose）→ `dose=clamp(round(target_x−x_cur),−8,8)` → `G X <dose> Enter`（负数先 `-`，数字逐字符，间隔 0.5–0.7s）→ Ctrl+S 等 1.5s → headless 读取 `ProbeCube.location.x` 得 x_after（若未移动重试按键最多 3 次）→ |x−target|≤0.25 成功停；每 task 清理本次 pid+子进程；结束恢复 QGIS 并 bridge 核对 canonical；记录 reset/selection/steps/dx/labels/png 唯一性/清理；**collected-ok = 30/30 tasks 有效（reset、品红检测、选中校验、最终 |x−target|≤0.25）+ 所有步 dx 精确 == dose（≤0.01）+ 392×248 PNG 唯一/非坏图 + 标签不匹配 0 + 无残留 pid + QGIS canonical；partial = 24–29 有效；fail ≤23 或清理失败**；1 次采集（计数 3，cap null）、0 训练；保存 manifest.json + PNGs + `results/computer_use/m411_blender_v1_collection.json` + `M411_RESULTS.md`。
> `stop_rule:` 一次采集 ≤20 分钟；0 训练、1 次采集（cap null）；仅 `artifacts/computer_use/m5v/sprint3_blender_v1/` 数据与 `blender_scratch/` 临时文件及本次启动 Blender pid；只操作本次启动窗口；不碰用户文件/个人配置/网络；每 task 仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录/中止并诊断；不重训 Florence。

## 1. 判定（锁定）
- **collected-ok**：30/30 有效 + 所有步 dx 精确 == dose + PNG 392×248 唯一非坏图 + 标签不匹配 0 + 无残留 + QGIS canonical；
- **partial**：24–29 有效且清理通过；
- **fail**：≤23 有效或清理失败。

## 2. 边界
- 单 Blender 品红立方体 x 位置任务（1.0 单位/数字；容差 ±0.25）；30 tasks seed16；1 次采集/0 训练；不宣称策略/跨应用/成本；不重训 Florence。
