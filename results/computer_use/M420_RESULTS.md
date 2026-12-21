# M420 结果：GIMP 3 像素任务 v1 数据采集 **collected-ok 30/30**——30 tasks seed20、46 步/46 张 392×248 唯一 PNG、所有步 dx 精确 == dose、final err 全 0.0、选中 30/30 首次、无残留、QGIS canonical

> 日期：2026-12-21（今日训练 1.9/600、采集 3→4、cap null）　预注册：`M420_PREREG.md`（collected-ok = 30/30 有效 + 所有步 dx 精确 == dose + PNG 392×248 唯一非坏图 + 无残留 + QGIS canonical；partial = 24–29；fail ≤23 或清理失败）
> 成本：**0 训练、1 次采集**（计数 4，cap null）；**1156.8s（19.3 分钟）**；今日训练预算 **1.9/600 分钟**、采集 **4（无上限）**。

---

## 1. 结果（30 tasks seed 20；`artifacts/computer_use/m5v/sprint3_gimp_v1/`；单次 headless GIMP Python 批量生成 30 个全新 XCF（白底 + `probe_red` 180×120 `#d33a3a` @ (start_x,60)）；逐 task GUI：等主窗排除 splash → 关闭小对话框 → MoveWindow [120,80,1800,1050] → focus → 红域检测 area 21,004 → 像素点击 Move 工具图标 (32,103) → 点击红域中心 → 选中校验 Right1/Left1 → oracle `Right/Left×dose` + Ctrl+S → headless `probe_red` offsets）

- **数据**：30 tasks；start_x∈[24,184]、target_x∈[15,206]、|Δ|∈{6,8,10,12,14,18,20,22,24,26,28,30}（6×2、8×4、10×2、12×3、14×3、18×4、20×1、22×2、24×3、26×2、28×2、30×2）；**46 步**（1 步 14 tasks、2 步 16 tasks）；**46 张 PNG 392×248**，唯一 46/46、坏图 0、重复 0。
- **动作与标签**：每步 dose=clamp(round(target−x),−15,15)（1.0 px/键；方向键 ±）；dose 分布 ±15×18、−14×2、−12×3、−10×1、−9×3、−8×3、−7×1、−6×1、−3×3、+3×1、+5×1、+6×1、+7×1、+8×1、+10×1、+11×2、+13×2、+14×1；**所有步 dx 精确 == dose（dx_bad=0，误差≤0.01）**；final err 全 0.0（30/30）；标签不匹配 0。
- **任务结果**：reset 30/30；红域检测 30/30（area 21,004）；选中校验 30/30（plus1 尝试全部 1 次、back 全部 1 次）；每步动作尝试全部 1 次；无残留 GIMP 进程；QGIS 最小化/恢复 True，bridge `win maximize` + `set_extent` canonical 核验 canvas rect [300,123,1956,1241]、scale **318059.20**、extent 与 canonical 完全一致；无用户文件/配置改动。
- **文件**：manifest `artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json`；XCF 30 个 `xcfs/task{NN}.xcf`；PNG 46 张 `pngs/task{NN}_step{S}.png`；结果 `results/computer_use/m420_gimp_v1_collection.json`；脚本 `experiments/computer_use/m420_gimp_v1_collection.py`。

## 2. 边界

- 单 GIMP 红色图层 x 位置任务（1.0 px/键；容差 ±1.0）；30 tasks seed20；oracle 数据采集（非策略）；0 训练；不宣称策略/跨应用/成本；不重训 Florence。

## 3. 下一步（`M421`：GIMP 像素策略 v1 离线训练——single-head 127,009 参数；固定留出 task%5==0；扩展 near-target 配对；0 采集/1 次训练）

- 预注册草案：加载 `sprint3_gimp_v1/manifest.json`（30 tasks/46 步/46 PNG 392×248）；固定留出 task%5==0（6 tasks），其余 24 tasks 训练；每步样本目标配对：orig target_x + x_before±{6,12,18,24,30} + near Δx∈{−6,−4,−2,0,2,4,6}（∈[12,216]；去重；dose=clamp(round(target−x),−15,15)；is_near=|Δ|≤6）；模型 `PixelPolicyInkscapeXOnly` 127,009 参数（392×248 RGB + target_x/400 → pred_x/400）；loss 1000·MSE(x/400)；seed0、lr 3e-4 余弦 400 epochs、batch32、grad clip5、GPU；保存 `policy_gimp_v1_m421.pt` + JSON；评测固定留出：x MAE（px）、dose exact/hit±1、near_target_exact、no_op_precision/recall、zero_true/pred、逐截图/task/距离分桶（0,1-2,3-6,7-16,17-32）；**learnable = x MAE ≤1.0 px 且 dose exact ≥0.80；partial = x MAE ≤2.0 px 或 dose hit±1 ≥0.70；fail 其他**；0 采集；训练计 1 次（实际 GPU 时长记录）；保存 `M421_RESULTS.md`+JSON。
- 若 learnable/partial → M422 GIMP 策略 v1 live 评测（10 新 tasks seed 21，同 M420 协议，strong ≥8/10 & 10/10 reset/选中/清理 & 无残留 & QGIS canonical；live 单独报告）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M420：GIMP 3 像素任务 v1 采集 **collected-ok 30/30**（30 tasks seed20、46 步/46 张 392×248 唯一 PNG、dx 全部精确 == dose、final err 全 0.0、labels 0、reset/红域/选中 30/30、无残留、QGIS canonical；1 次采集/0 训练；1156.8s）；下一步 M421 GIMP 策略 v1 离线训练 |
