# M584 结果：外观多样性试点 live 采集（Inkscape seed63 5 色 × 20 任务）**584-collect-ok**——20/20 valid、每色 4 任务、新增样本 **49**（pre+post）、109 PNG/89 唯一、0 意外重复、M550 检测器 tol 0.004 **18/20**（task8 差 0.00578、task11 差 0.00408 为 ±2 px 量化）；无残留/QGIS canonical ok；1 次采集 509.8s、0 训练

> 日期：2026-12-25（今日预算：训练 6 次/72.62 分钟 cap 600；采集 6→7、cap null）　预注册：`M584_PREREG.md`（584-collect-ok = 20/20 valid + JSON + 无残留 + QGIS canonical ok）
> 成本：**1 次 live 采集（509.8s = 8.50 分钟）**、0 训练；新数据仅在 `inkscape_v7_colordiverse_seed63`；既有 seed60/61/62 与 GIMP 留出未动。

## 1. 采集结果（`experiments/computer_use/m583_inkscape_colordiverse_collect.py` → `results/computer_use/m583_inkscape_colordiverse_collection.json`）

| 指标 | 结果 |
|---|---|
| valid / n | **20 / 20**（脚本 verdict `collected-ok`；0 失败） |
| 每色任务数 | 红 #d33a3a / 蓝 #3366cc / 绿 #2e8b57 / 橙 #e07b00 / 紫 #8e44ad 各 **4** |
| 帧数 / 唯一 | 109 / 89；重复 20 组均为有意 noop==post，意外重复 **0** |
| 新训练样本（pre+post） | **49**（20 pre + 29 step post；按色红 10/蓝 11/绿 8/橙 10/紫 10） |
| 冻结 M550 检测器（tol 0.004，final vs target template） | **18/20 = 0.90**（max diff 0.00578）；按色：红 3/4、蓝 4/4、绿 3/4、橙 4/4、紫 4/4；失败 task8（绿，0.00578）与 task11（红，0.00408）为 Inkscape ±2 px 量化（与 seed60/61/62 同类，非颜色检测失败） |
| 错模板 FPR（tol 0.002） | 1.32%（5/380） |
| 环境 | remaining_pids []、QGIS canonical ok；耗时 509.8s（8.50 分钟） |

- 判定 **584-collect-ok**（预注册锁定）。颜色多样性数据首次采集成功：5 种饱和色均被通用/色相无关检测器稳定检测（均值中心差 0.0；仅 2 例 ±2 px 量化略超 tol 0.004）。
- 数据累计：seed60/61/62 387 样本 + 新颜色多样性 Inkscape 49 样本（seed63）= **436 样本**（Scribus 132 / Inkscape 184 / Blender 120）。

## 2. 边界

- 仅采集（0 训练）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象（颜色扩展试点）；不宣称 H' 或任意界面已解。

## 3. 下一步（`M585`：颜色多样性对 GIMP 留出影响检验——用 436 样本（387+颜色多样性 Inkscape 49）重训 M574 最佳像素位移策略（13.7M），GIMP 留出 20 任务离线评估；1 次训练 ~13 分钟、0 采集）

- 预注册草案：`experiments/computer_use/m585_color_diverse_retrain_pixel_policy.py`（基于 M574 最佳 13.7M 全局池化像素位移架构，数据加第 4 个 Inkscape 来源 `m583_inkscape_colordiverse_collection.json` valid 任务 pre+post；期望 436 样本：Scribus 132 / Inkscape 135+49=184 / Blender 120；GIMP 仍不参与训练硬断言无 gimp）；seed0/Batch16/LR3e-4/400ep/MSE；保存 `policy_phase1_pixelshift_colordiverse_m585.pt`；GIMP 留出 20 任务离线评估同 M574 指标（视觉 px MAE/max、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE）+ 训练应用合并口径（含按颜色 Inkscape）；对比 M574（387 样本：1.015 px/4.766 键/≤1 键 0.20/clamp MAE 3.55）；开训前 nightly_audit --fast PASS + 预注册 + 无并发；判定 **585-train-ok = 训练 + checkpoint + GIMP 评估 + JSON/MD**；0 采集；墙钟 ≤35 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M584：Inkscape 颜色多样性试点 live 采集 **584-collect-ok**（20/20 valid、5 色各 4、新样本 49、109 PNG/89 唯一、0 意外重复、M550 tol 0.004 18/20 max 0.00578、无残留/QGIS ok；1 采集 509.8s/0 训练） |
