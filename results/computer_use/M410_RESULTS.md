# M410 结果：Blender 3D 任务族标定 **calib-ok**——d∈{1,3,6,10} 剂量-响应全部精确（dx=+1/+3/+6/+10），d=1 选中校验 `G X -1 Enter` 回 0.0

> 日期：2026-12-21（今日训练 1.2/600、采集 2 cap null）　预注册：`M410_PREREG.md`（calib-ok = 品红检测 + 四剂量 dx 精确 == d + d=1 选中校验回 0 + 无残留 + QGIS canonical；partial = 选中校验通过但剂量偏差；fail = 打开/清理失败）
> 成本：**0 训练、0 采集**（blocking-instrument 标定）；总 **99.6s**；今日训练预算 **1.2/600 分钟**、采集 **2（无上限）**。

---

## 1. 结果（4 个全新 `.blend` 各启动一次 Blender GUI：`m410_dose{1,3,6,10}.blend`；品红 ProbeCube size 2.0 位于原点；每 run：MoveWindow [120,80,1800,1050] → 点击空白关闭启动页 → 品红检测 area 8,888 → 点击中心 [865,585] → `G`→`X`→数字→`Enter`（数字逐字符，按键间隔 0.5–0.7s）→ Ctrl+S → headless 读取 `ProbeCube.location.x`；若首次 dx 未达预期最多重试 3 次）

| d | start x | end x | dx | 期望 | 精确 | 尝试次数 | 选中校验 | mag area | fg_ok | 清理 |
|---:|---:|---:|---:|---:|---|---:|---|---:|---|---|
| 1 | 0.0 | 1.0 | **+1.0** | +1.0 | ✅ | 2（attempt1 未移动 → attempt2 成功） | `G X -1 Enter` → 回 **0.0**（dx_back 0.0） | 8,888 | true | rem=[] |
| 3 | 0.0 | 3.0 | **+3.0** | +3.0 | ✅ | 2（attempt1 未移动 → attempt2 成功） | — | 8,888 | true | rem=[] |
| 6 | 0.0 | 6.0 | **+6.0** | +6.0 | ✅ | 2（attempt1 未移动 → attempt2 成功） | — | 8,888 | true | rem=[] |
| 10 | 0.0 | 10.0 | **+10.0** | +10.0 | ✅ | 1 | — | 8,888 | true | rem=[] |

- **预注册判定 calib-ok**：selection_ok=true、doses_ok=true、magenta_ok=true、cleanup_ok=true、qgis_ok=true；每 run `.blend` sha 变化（保存成功）；无残留 Blender 进程；QGIS 最小化/恢复 True，bridge canonical scale **318059.20** / canonical extent；无用户文件/配置改动。
- **标定事实**：Blender `G`→`X`→整数数字（逐字符，负数先 `-`）→`Enter` 精确移动 N 个单位（1.0 单位/数字，整数步长）；`Ctrl+S` 保存 `.blend`；headless `blender -b file.blend --python-expr` 读 `ProbeCube.location.x` 外部校验精确；**首轮按键偶发未注册（dx=0）→ 重试最多 3 次可稳定成功**（与 M409 观察一致）。

## 2. 边界

- 仅标定（blocking-instrument）；0 训练/0 采集；未建立 Blender 任务数据/策略；不宣称跨应用/成本；不重训 Florence。

## 3. 下一步（`M411`：Blender 像素任务 v1 数据采集——30 tasks，392×248 观测 + 数值 target x，品红立方体 x 控制，headless `.blend` 外部校验；1 次采集）

- 预注册草案：30 tasks seed 16；start_x∈[-6,6] 整数，k∈±{2,3,4,5,6,7,8,10,12}，target_x=start_x+k∈[-8,8]，唯一对；每 task：headless Blender 生成全新 `m411_task{NN}.blend`（品红 ProbeCube size 2.0 位于 (start_x,0,0)）；启动 Blender GUI，MoveWindow，点击空白关闭启动页，品红检测 area≥3,000 点击中心；选中校验（`G X 1 Enter` → +1；`G X -1 Enter` → 回 start；带重试）；oracle 闭环 ≤8 步：每步 392×248 窗口截图（`pngs/task{NN}_step{S}.png`，x_before/target_x/dose 记录）+ `clamp(round(target_x−x_cur),−8,8)` → `G X dose Enter`（负数逐字符 `-`）→ Ctrl+S 1.5s → headless 读取 x_after（若未移动重试按键最多 3 次）→ |x−target|≤0.25 成功停；每 task 清理 pid+子进程；结束恢复 QGIS canonical；**collected-ok = 30/30 有效 + 所有步 dx 精确 == dose + 392×248 PNG 唯一/非坏图 + 无残留 + QGIS canonical；partial 24–29；fail ≤23 或清理失败**；1 次采集（计数 3，cap null）、0 训练；保存 manifest+PNGs+`M411_RESULTS.md`+JSON。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M410：Blender 3D 任务族标定 **calib-ok**（4 个全新 .blend d∈{1,3,6,10}：品红 area 8,888、点击中心+G X d Enter+Ctrl+S → headless location.x dx=+1/+3/+6/+10 全部精确；d=1 选中校验 G X -1 Enter 回 0.0；首轮按键偶发未注册→重试≤3 稳定；无残留；QGIS canonical；0 训练/0 采集；99.6s）；下一步 M411 Blender v1 数据采集 30 tasks |
