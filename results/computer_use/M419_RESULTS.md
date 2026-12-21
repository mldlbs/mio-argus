# M419 结果：GIMP 3 任务族标定 **calib-ok**——Move 工具像素点击 + 方向键剂量-响应 d∈{1,3,6,10} 全部精确（dx=+1/+3/+6/+10 px），d=1 选中校验 `Left×1` 回 60.0

> 日期：2026-12-21（今日训练 1.9/600、采集 3 cap null）　预注册：`M419_PREREG.md`（calib-ok = 红域检测 + 四剂量 dx 精确 == d + d=1 选中校验回 60 + 无残留 + QGIS canonical；partial = 选中校验通过但剂量偏差或方向键无效；fail = 打开/清理失败）
> 成本：**0 训练、0 采集**（blocking-instrument 标定）；总 **105.7s**；今日训练预算 **1.9/600 分钟**、采集 **3（无上限）**。

---

## 1. 结果（4 个全新 `.xcf` 各启动一次 GIMP GUI：`m419_dose{1,3,6,10}.xcf`；白底 + `probe_red` 180×120 `#d33a3a` @ (60,60)；每 run：等主窗（排除 `GIMP 启动` splash）→ 关闭小对话框（无）→ MoveWindow [120,80,1800,1050] → focus → 红域检测 area 21,004 → 像素点击 Move 工具图标 (32,103) → 点击红域中心 → `Right`×d → Ctrl+S → headless 读取 `probe_red` offsets）

| d | start x | end x | dx | 期望 | 精确 | 尝试次数 | 选中校验 | red area | dialogs | 清理 |
|---:|---:|---:|---:|---:|---|---:|---|---:|---|---|
| 1 | 60.0 | 61.0 | **+1.0** | +1.0 | ✅ | 1 | `Left×1` → 回 **60.0**（dx_back 0.0） | 21,004 | [] | rem=[] |
| 3 | 60.0 | 63.0 | **+3.0** | +3.0 | ✅ | 1 | — | 21,004 | [] | rem=[] |
| 6 | 60.0 | 66.0 | **+6.0** | +6.0 | ✅ | 1 | — | 21,004 | [] | rem=[] |
| 10 | 60.0 | 70.0 | **+10.0** | +10.0 | ✅ | 1 | — | 21,004 | [] | rem=[] |

- **预注册判定 calib-ok**：selection_ok=true、doses_ok=true、red_ok=true、cleanup_ok=true、qgis_ok=true；每 run XCF sha 变化（保存成功）；无残留 GIMP 进程；QGIS 最小化/恢复 True，bridge 核验 `win maximize` + `set_extent` canonical（canvas rect [300,123,1956,1241]、scale **318059.20**、extent 与 canonical 完全一致）；无用户文件/配置改动。
- **标定事实**：GIMP 3 像素点击 Move 工具图标（窗口局部 (32,103)）后，点击红层中心选中图层，**方向键 `Right`/`Left` = ±1 px/键**（无需拖拽）；Ctrl+S 直接保存 XCF；headless `Gimp.file_load` + `layer.get_offsets()` 外部校验精确；每步首次尝试均成功。

## 2. 边界

- 仅标定（blocking-instrument）；0 训练/0 采集；未建立 GIMP 策略/数据；不宣称跨应用/成本；不重训 Florence。

## 3. 下一步（`M420`：GIMP 像素任务 v1 数据采集——30 tasks，392×248 观测 + 数值 target x，红层 x 控制，headless XCF 外部校验；1 次采集 / 0 训练）

- 预注册草案：30 tasks seed 20；start_x∈[24,196] 整数，k∈±{6,8,10,12,14,16,18,20,22,24,26,28,30}，target_x=start_x+k∈[12,216]，唯一对；**单次 headless GIMP Python** 批量生成 30 个全新 `sprint3_gimp_v1/xcfs/task{NN}.xcf`（白底 + `probe_red` 180×120 @ (start_x, 60)）；逐 task：启动 GIMP GUI（等主窗排除 splash；关闭小对话框；MoveWindow [120,80,1800,1050]；focus）；红域检测 area≥5,000；像素点击 Move 工具图标 (32,103)；点击红域中心；**选中校验**（`Right×1`+Ctrl+S → offsets x=start+1；`Left×1`+Ctrl+S → 回 start；每次最多重试 3 次）；oracle 闭环 ≤8 步：每步 **392×248 窗口截图 PNG**（`pngs/task{NN}_step{S}.png`，记录 x_before/target_x/dose）→ `dose=clamp(round(target_x−x_cur),−15,15)` → `Right/Left`×dose → Ctrl+S 等 1.8s → headless 读取 offsets x 得 x_after（若未移动重试按键最多 3 次）→ |x−target|≤1.0 成功停；每 task 清理 pid+子进程；结束恢复 QGIS canonical（win maximize+set_extent+校验 extent）；**collected-ok = 30/30 有效 + 所有步 dx 精确 == dose + 392×248 PNG 唯一/非坏图 + 无残留 + QGIS canonical；partial 24–29；fail ≤23 或清理失败**；1 次采集（计数 4，cap null）、0 训练；保存 manifest+PNGs+`M420_RESULTS.md`+JSON。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M419：GIMP 3 任务族标定 **calib-ok**（4 个全新 .xcf d∈{1,3,6,10}：Move 工具像素点击 + 方向键 Right×d + Ctrl+S → headless offsets dx=+1/+3/+6/+10 全部精确；d=1 选中校验 Left×1 回 60.0；红域 21,004；无残留；QGIS canonical 精确核验；0 训练/0 采集；105.7s）；下一步 M420 GIMP v1 数据采集 30 tasks |
