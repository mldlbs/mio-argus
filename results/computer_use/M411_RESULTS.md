# M411 结果：Blender 3D 像素任务 v1 数据采集 **collected-ok 30/30**——30 tasks seed16、32 步/32 张 392×248 唯一 PNG、所有步 dx 精确 == dose、标签不匹配 0、选中 30/30、无残留、QGIS canonical

> 日期：2026-12-21（今日训练 1.2/600、采集 2→3、cap null）　预注册：`M411_PREREG.md`（collected-ok = 30/30 有效 + 所有步 dx 精确 == dose + PNG 392×248 唯一非坏图 + 标签不匹配 0 + 无残留 + QGIS canonical；partial = 24–29；fail ≤23 或清理失败）
> 成本：**0 训练、1 次采集**（计数 3，cap null）；**1054.0s（17.6 分钟）**；今日训练预算 **1.2/600 分钟**、采集 **3（无上限）**。

---

## 1. 结果（30 tasks seed 16；`artifacts/computer_use/m5v/sprint3_blender_v1/`；每 task 全新 headless Blender `.blend`（品红 ProbeCube size 2.0 位于 (start_x,0,0)）；GUI MoveWindow [120,80,1800,1050] → 点击空白关闭启动页 → 品红检测（area 9,949–11,542）点击中心 → 选中校验 `G X 1 Enter`（+1）/ `G X -1 Enter`（回 start）→ oracle `G X <dose> Enter` + Ctrl+S → headless `ProbeCube.location.x`）

- **数据**：30 tasks；start_x∈[-6,6] 整数（全 12 个起点均覆盖）、target_x∈[-8,8]、|Δ|∈{2,3,4,5,6,8,10}（2×9、3×4、4×5、5×4、6×5、8×1、10×2）；**32 步**（1 步 28 tasks、2 步 2 tasks）；**32 张 PNG 392×248**，唯一 32/32、坏图 0、重复 0。
- **动作与标签**：每步 dose=clamp(round(target−x),−8,8)（1 单位/数字；负数先 `-`）；dose 分布 ±8×3、±6×5、±5×4、±4×5、±3×4、±2×11；**所有步 dx 精确 == dose（dx_bad=0，误差≤0.01）**；final err 全 0.0（30/30）；标签不匹配 0。
- **任务结果**：reset 30/30；品红检测 30/30；选中校验 30/30（plus1 尝试：1 次×7、2 次×23；back 全部 1 次；每步动作尝试全部 1 次——首轮按键偶发未注册由重试机制吸收）；加载/窗口就绪正常；每 task 无残留。
- **清理/环境**：remaining_pids=[]；无 Blender 残留；QGIS 最小化/恢复 True，bridge canonical scale **318059.20** / canonical extent；无用户文件/配置改动。
- **文件**：manifest `artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json`；blends 30 个 `blends/task{NN}.blend`；PNG 32 张 `pngs/task{NN}_step{S}.png`；结果 `results/computer_use/m411_blender_v1_collection.json`；脚本 `experiments/computer_use/m411_blender_v1_collection.py`。

## 2. 边界

- 单 Blender 品红立方体 x 位置任务（1.0 单位/数字；容差 ±0.25）；30 tasks seed16；oracle 数据采集（非策略）；0 训练；不宣称策略/跨应用/成本；不重训 Florence。

## 3. 下一步（`M412`：Blender 像素策略 v1 离线训练——single-head 127,009 参数；固定留出 task%5==0；扩展 near-target 配对；0 采集/1 次训练）

- 预注册草案：加载 `sprint3_blender_v1/manifest.json`（30 tasks/32 步/32 PNG 392×248）；固定留出 task%5==0（6 tasks），其余 24 tasks 训练；每步样本目标配对：orig target + x_before±{3,4,5,6,8} + near Δx∈{−2,−1,0,1,2}（∈[−8,8]；去重；dose=clamp(round(target−x),−8,8)；is_near=|Δ|≤2）；模型 `PixelPolicyInkscapeXOnly` 127,009 参数（392×248 RGB + target_x/20 → pred_x/20）；loss 1000·MSE(x/20)；seed0、lr 3e-4 余弦 400 epochs、batch32、grad clip5、GPU；保存 `policy_blender_v1_m412.pt` + JSON；评测固定留出：x MAE（单位）、dose exact/hit±1、near_target_exact、no_op_precision/recall、zero_true/pred、逐截图/task/距离分桶；**learnable = x MAE ≤0.5 单位 且 dose exact ≥0.80；partial = x MAE ≤1.0 单位 或 dose hit±1 ≥0.70；fail 其他**；0 采集；训练计 1 次（实际 GPU 时长记录）；保存 `M412_RESULTS.md`+JSON。
- 若 learnable/partial → M413 Blender 策略 v1 live 评测（10 新 tasks seed 17，同 M411 协议，strong ≥8/10 & 10/10 reset/选中/清理 & 无残留 & QGIS canonical；live 单独报告）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M411：Blender 3D 像素任务 v1 采集 **collected-ok 30/30**（30 tasks seed16、32 步/32 张 392×248 唯一 PNG、dx 全部精确 == dose、labels 0、reset/品红/选中 30/30、无残留、QGIS canonical；1 次采集/0 训练；1054.0s）；下一步 M412 Blender 策略 v1 离线训练 |
