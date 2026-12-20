# M404 结果：Scribus 像素任务 v1 数据采集 **collected-ok 30/30**——30 tasks seed12、46 步/46 张 392×248 唯一 PNG、dx 全部精确 == dose×1.0 pt、标签不匹配 0、选中 30/30 首次、无残留、QGIS canonical

> 日期：2026-12-21（今日训练 0/600、采集 0→2、cap null）　预注册：`M404_PREREG.md`（collected-ok = 30/30 有效 + 所有步 dx 精确 == dose×1.0 pt + PNG 392×248 唯一非坏图 + 标签不匹配 0 + 无残留 + QGIS canonical；partial = 24–29；fail ≤23 或清理失败）
> 成本：**0 训练、2 次采集尝试**（均计采集计数；cap null）；attempt1 364.3s + attempt2 367.9s；今日训练预算 **0/600 分钟**、采集 **2（无上限）**。

---

## 1. 尝试记录

| 尝试 | 结果 | 说明 |
|---|---|---|
| 1 | **partial 29/30**（45 步/45 PNG，dx_bad 0，labels 0，QGIS canonical） | task 1 `red_not_detected`：首次启动后白页 bbox 已出现（load 0.14s）、fg_ok=true，但单次红域检测未命中（疑似首启绘制时序；后续 task 2–30 全部正常） |
| 2（修复：红域检测最多 4 次重试 0.6s 间隔；清空旧 PNG 后重跑同 seed12） | **collected-ok 30/30**（46 步/46 PNG，dx_bad 0，labels 0，选中 30/30 首次，无残留，QGIS canonical） | 全部 30 tasks 有效；task 1 正常红域 [399,203,269,178] area 47,882 → 1 步 dose +14 精确到 159 |

## 2. 结果（M404 attempt 2，collected-ok；30 tasks seed 12；`artifacts/computer_use/m5v/sprint3_scribus_v1/`）

- **数据**：30 tasks（start_x 28–202，target_x 17–218；|Δ| 6–30 pt；k∈±{6..30 even}）；**46 步**（1 步 14 tasks、2 步 16 tasks）；**46 张 PNG 392×248**，唯一 46/46、坏图 0、重复 0。
- **动作与标签**：每步 dose=clamp(round(target−x),−15,15)（1.0 pt/键）；dose 分布：±15 共 21 步（+15×14、−15×7），其余 −14..+14；**所有步 dx 精确 == dose×1.0 pt（dx_bad=0，误差≤0.01）**；标签不匹配 0。
- **任务结果**：final err 0.0×27 tasks、1.0×3 tasks（|Δ|=16 → 15+1 落在容差 ±1.0 内），success 30/30；reset 30/30；红域检测 30/30（area 47,882–48,060）；选中校验 30/30 首次尝试；加载 0.14–0.15s；每 task 无模态（dialogs=[]）；fg_ok 30/30。
- **清理/环境**：remaining_pids=[]；QGIS 最小化/恢复 True，bridge canonical scale **318059.20** / canonical extent；无用户文件/配置改动。
- **文件**：manifest `artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json`；SLA 30 个 `sla/task{NN}.sla`；PNG 46 张 `pngs/task{NN}_step{S}.png`；结果 `results/computer_use/m404_scribus_v1_collection.json`；脚本 `experiments/computer_use/m404_scribus_v1_collection.py`。

## 3. 边界

- 单 Scribus 红矩形水平位置任务（180×120 pt；页内 y=60；1.0 pt/键；容差 ±1.0）；30 tasks seed12；oracle 数据采集（非策略）；0 训练；不宣称策略/跨应用/成本；不重训 Florence。

## 4. 下一步（`M405`：Scribus 像素策略 v1 离线训练——single-head 127,009 参数；固定留出 task%5==0；扩展 near-target 配对；0 采集/1 次训练）

- 预注册草案：加载 `sprint3_scribus_v1/manifest.json`（30 tasks/46 步）；固定留出 task%5==0（6 tasks），其余 24 tasks 训练；每步样本生成目标配对：orig target + x_before±{6,12,18,24,30} + near Δx∈{−6,−4,−2,0,2,4,6}（∈[12,236]；dose=clamp(round(target−x),−15,15)）；模型 `PixelPolicyInkscapeXOnly` 127,009 参数（392×248 RGB + target_x/400 → pred_x/400）；loss 1000·MSE(x/400)；seed0、lr 3e-4 余弦 400 epochs、batch32、grad clip5、GPU；保存 `policy_scribus_v1_m405.pt` + JSON；评测固定留出集：x MAE（pt）、dose exact/hit±1、near_target_exact、no_op_precision/recall、zero_true/pred、逐截图/task/距离分桶；**learnable = x MAE ≤1.0 pt 且 dose exact ≥0.80；partial = x MAE ≤2.0 pt 或 dose hit±1 ≥0.70；fail 其他**；0 采集；训练计 1 次（实际 GPU 时长记录）；保存 `M405_RESULTS.md`+JSON。
- 若 learnable/partial → M406 Scribus v1 策略 live 评测（10 新 tasks seed 13，同 M404 协议：headless 生成 SLA、红域检测重试、选中校验、392×248 观测 + target/400 → pred_x → dose 公式 → 方向键 → Ctrl+S → SLA 页内 x；strong ≥8/10 且恢复/清理通过且 QGIS canonical；live 单独报告）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M404：Scribus 像素任务 v1 采集 **collected-ok 30/30**（attempt1 partial 29/30 task1 red_not_detected；attempt2 加红域重试 collected-ok：30 tasks seed12、46 步/46 张 392×248 唯一 PNG、dx 全部精确 == dose×1.0 pt、labels 0、选中 30/30 首次、无残留、QGIS canonical；2 次采集/0 训练）；下一步 M405 Scribus 策略 v1 离线训练 |
