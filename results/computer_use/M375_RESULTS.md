# M375 结果：Inkscape v4 采集 **collected-ok 27/30**——38 步/38 张 392×248 PNG；`all_dx_exact=true`、重置 30/30、0 残留；task 3/16/29 选中校验失败（未空转）

> 日期：2026-12-20　预注册：`M375_PREREG.md`（collected-ok = ≥27/30 有效 且 all dx exact 且 resets 30/30 且无残留且 QGIS canonical；partial 22–26；fail <22 或 reset/清理失败）
> 成本：**1 次采集会话（collect 5→6；cap null）、0 训练**；墙钟 **427.4s（7.1 分钟，≤20 分钟）**；今日训练预算 **6.0/600 分钟**。

---

## 1. 结果（30 tasks seed 9，与 M369/M371/M373/M374 已有对无重叠；等待屏内主窗 ≥900×600 + 空白点击 + `5` Zoom Page；中心裁剪红域≥15,000 + 选中校验；392×248 PNG 存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/`）

| 指标 | 结果 |
|---|---|
| 主窗等待 | 每 task `window_wait_s=2.41`，window rect **[-8,-8,2576,1408]**（全屏主窗，修复 M374 离屏瞬态窗问题） |
| 有效轨迹 | **27/30**（每 task 1–3 步，终局 err 0.0；共 **38 步**、**38 张 392×248 PNG**，1,745,359 B） |
| 无效轨迹 | **3/30**：task **3/16/29** `selection_failed`（红域面积 26,491 / 26,611 / 22,725，bbox 213×140；点击后 Right1+CtrlS 解析 x 仍为起点，3 次重试失败；x_test 98/96/159 均未变）；未空转 0 步；按阈值 ≤3 个无效仍 collected-ok |
| 动作精确性 | **all_dx_exact=true**（38/38 步 Δx=±2d 误差≤0.01）；选中校验 Right1→+2、Left1→回起点全部通过 |
| 重置/清理/QGIS | resets 30/30；remaining_pids=[]；QGIS 恢复后 bridge 核对 scale **318059.20** / canonical extent 未变；无 Inkscape 残留 |
| **判定** | **collected-ok**（27 ≥27 阈值） |

- 数据产物：`artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/manifest.json`（30 tasks、27 valid、38 steps、每步 png/x_before/x_after/action_dir/action_d/dx_actual/dx_exact、summary）+ 38 张 392×248 PNG；`results/computer_use/m375_inkscape_v4_collection.json`。
- 无效任务 3/16/29 的特征：窗口可见区较小（crop_local [79,100,837,1000] vs 全屏 [204,112,2151,1120]，疑似 Inkscape 窗口非全屏 1074×1328 时页面更小、点击未命中 rect）；不影响 27 个有效轨迹，6 个留出任务（task%5==0）均有效。

## 2. 边界

- 单 Inkscape 任务族；3/30 选中失败记录在案；0 训练；不宣称策略/live 成功。

## 3. 下一步（`M376`：Inkscape 像素策略 v2 离线训练——392×248 输入，M375 v4 数据，129,024 参数同架构）

- 数据：`sprint2_inkscape_arrow_v4/manifest.json`（collected-ok）；task_idx%5==0 留出（6 tasks，均有效），其余 21 有效 tasks 训练（38 步）；每步图像 **392×248 RGB** + target_x/400，配对目标 orig 及 x_before±16/±32（∈[6,214]）→ 训练样本；标签 x_before（SVG 单位回归）+ 31 类 signed dose。
- 模型：`PixelPolicyInkscapeV1`（129,024 参数，4 conv 16-32-64-64 + AdaptiveAvgPool(4×4) + FC64 + x 头 + 31 类 dose 头；输入 392×248）；seed 0；Adam 1e-3；epochs 120；batch 32；GPU；loss=MSE(x)+CE(dose)；计 1.0 训练分钟、0 采集；保存 `policy_inkscape_v2.pt` + JSON。
- 判据：**learnable = held-out x MAE ≤1.0 SVG 单位 且 x 头 signed dose exact ≥0.80；partial = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；fail 其他**；若 learnable/partial → M377 live 评测（392×248 输入，固定 `5` 视口，10 新任务，≤8 步，±2.0 容差；strong ≥8/10）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M375：Inkscape v4 采集 collected-ok 27/30（主窗等待修复，全屏 [-8,-8,2576,1408]；38 步/38 张 392×248 PNG；all_dx_exact、reset 30/30、0 残留、QGIS canonical；task3/16/29 选中失败未空转；427.4s；1 采集计数6、0 训练）；下一步 M376 训练 392×248 像素策略 v2 |
