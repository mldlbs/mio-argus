# M404 预注册（Scribus 像素任务 v1 数据采集：30 tasks seed 12；392×248 观测 + 数值 target x；红矩形 x 控制 + SLA 外部校验；1 次采集 / 0 训练）

> 日期：2026-12-21（今日训练 0/600 分钟；采集 0→1、cap null；本步 **0 训练、1 次采集**）；live ≤20 分钟
> 背景：M401–M403 已建立 Scribus DTP 第二非地图类别链路：像素动作→SLA 外部校验（1.0 pt/键）、选中校验与 d∈{1,3,6,10} 剂量-响应精确、headless Scribus Scripter 生成干净 1 页 1 红矩形 SLA（无模态、加载 0.14s、红域 area 48,060、点击红域中心+Right×5 → 页内 x +5.0 pt）。本步采集 Scribus 像素任务 v1 数据集：30 tasks seed 12，观测=392×248 窗口截图 + 数值 target_x，动作=点击红矩形 + 方向键（1.0 pt/键），外部校验=SLA 页内 x。
> `moves:` M5-V 主场景多样性：采集第二非地图类别 Scribus DTP 的像素任务 v1 数据集（30 tasks，392×248 观测，SLA 外部校验），扩展可验证 GUI 训练数据引擎。
> `expected_delta:` 30 tasks（seed 12；start_x∈[24,216]，k∈±{6,8,10,12,14,16,18,20,22,24,26,28,30}，target_x=start_x+k∈[12,236]；唯一对）；用**单次 headless Scribus Scripter** 批量生成 30 个全新 1 页 1 红矩形 SLA（180×120 pt，页内 y=60，页内 x=start_x，ProbeRed 211,58,58）到 `artifacts/computer_use/m5v/sprint3_scribus_v1/sla/task{NN}.sla`；逐 task：启动 Scribus GUI（QGIS 最小化）→ 循环处理模态（预期无）→ 等待白页 bbox → `focus_window_no_restore` → 红域像素检测（area≥5000）→ 点击红域中心 → **选中校验**（Right×1+Ctrl+S → 页内 x=start+1.0；Left×1+Ctrl+S → 回 start；最多 3 次）→ oracle 闭环 ≤8 步：每步 `clamp(round(target_x−x_cur),−15,15)`（1.0 pt/键）→ **392×248 窗口截图 PNG**（`pngs/task{NN}_step{S}.png`，x_before/target_x/dose/direction 记录）→ 方向键 → Ctrl+S 等 1.0s → 解析 SLA 页内 x（`XPOS−PAGEXPOS`）得 x_after；|x−target|≤1.0 成功停；每 task 清理本次 pid+子进程；结束恢复 QGIS 并 bridge 核对 canonical；记录 reset/selection/steps/dx/labels/png 唯一性/清理；**collected-ok = 30/30 tasks 有效（reset、红域检测、选中校验、最终 |x−target|≤1.0）+ 所有步 dx 精确 == dose×1.0 pt（≤0.01）+ 392×248 PNG 唯一/非坏图 + 标签不匹配 0 + 无残留 pid + QGIS canonical；partial = 24–29 有效；fail ≤23 或清理失败**；1 次采集（计数 1，cap null）、0 训练；保存 manifest.json + PNGs + `results/computer_use/m404_scribus_v1_collection.json` + `M404_RESULTS.md`。
> `stop_rule:` 一次采集 ≤20 分钟；0 训练、1 次采集（cap null）；仅 `artifacts/computer_use/m5v/sprint3_scribus_v1/` 数据与 `scribus_scratch/` 临时文件及本次启动 Scribus pid；只操作本次启动窗口；不碰用户文件/个人配置/网络；每 task 仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录/中止并诊断；不重训 Florence。

## 1. 判定（锁定）
- **collected-ok**：30/30 有效 + 所有步 dx 精确 == dose×1.0 pt + PNG 392×248 唯一非坏图 + 标签不匹配 0 + 无残留 + QGIS canonical；
- **partial**：24–29 有效且清理通过；
- **fail**：≤23 有效或清理失败。

## 2. 边界
- 单 Scribus 对象水平位置任务（红矩形 180×120 pt；页内 x 控制；1.0 pt/键；容差 ±1.0）；30 tasks seed12；1 次采集/0 训练；不宣称策略/跨应用/成本；不重训 Florence。
