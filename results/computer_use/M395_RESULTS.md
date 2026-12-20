# M395 结果：显式全屏 + `5` 视口校准采集 v5 **collected-ok 30/30**——45 步/45 张 392×248 PNG，视口校准 30/30（red 231,951–307,800），0 不匹配/0 残留

> 日期：2026-12-20　预注册：`M395_PREREG.md`（collected-ok = ≥27/30 有效且 viewport_calibration_ok=30/30 且 all_dx_exact 且 resets 30/30 且无残留且 QGIS canonical 且图像损坏 0 且标签不匹配 0）
> 成本：**1 次采集会话（collect 7→8；cap null）、0 训练**；墙钟 **466.6s（7.8 分钟）**；今日训练预算 **14.8/600 分钟**。

---

## 1. 结果（30 tasks seed 11，排除 250 历史任务对；显式协议：真正全屏 visible≥2500×1350 → 窗口内空白点击 → `5` Zoom Page → 视口校准 red_area∈[200,000,350,000] → 选中校验 → oracle ≤8 步；392×248 pre PNG 存 `artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/`）

| 指标 | 结果 |
|---|---|
| 有效轨迹 | **30/30**（全部 reached，final err 0.0；1–3 步；共 **45 步**、**45 张 392×248 PNG**，1,431,336 B） |
| 视口校准 | **30/30**（red_area 231,951–307,800；`policy_window_rect` 全屏 [-8,-8,2576,1408]；无 calibration 失败） |
| 选中校验 | **30/30 第一次尝试成功**（focus_no_restore 生效；无 selection_failed） |
| 动作精确性/标签 | **all_dx_exact=true**（45/45 步 Δx=±2d 误差≤0.01）；标签公式不匹配 **0**；任务对唯一且与 250 历史对无重复 |
| 图像门禁 | 45/45 存在、392×248 RGB、std>1、损坏 0；无合成图像 |
| reset/清理/QGIS | resets 30/30；remaining_pids=[]；QGIS 最小化/恢复 True，bridge 核验 scale **318059.20** / canonical extent；无 Inkscape 残留 |
| **判定** | **collected-ok** |

- 显式视口替代了此前隐式的 996×1250 小窗默认缩放；训练/评测几何由 `policy_window_rect` + red_area 校准显式可验证。
- 产物：`artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json` + 45 PNG；`results/computer_use/m395_fullscreen_v5_collection.json`。

## 2. 边界

- 仅 Inkscape 对象水平位置任务（显式全屏+`5` 视口）；0 训练；未 live；不宣称跨应用/成本；不重训 Florence。

## 3. 下一步（`M396`：用 fullscreen v5 数据训练 single-head v7；0 采集、1 次训练）

- 预注册草案：
  - 数据：M395 v5 manifest（30 valid tasks/45 steps；392×248 全屏+`5` 截图）；按 task 留出 `task%5==0`（6 tasks）验证，其余 24 tasks 训练；目标配对用 M384 风格扩展（orig + x_before±{8,16,24,32,48} + near Δx∈{−6,−4,−2,0,2,4,6} ∈[6,214]）；标签严格 Oracle 公式；
  - 模型 single-head `PixelPolicyInkscapeXOnly` **127,009 参数**；loss 1000·MSE(x/400)；seed0 lr3e-4 余弦 400 epochs batch32 grad clip5 GPU；保存 `artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/policy_single_head_v7_m396.pt` + JSON；
  - 评测固定 v5 留出集扩展配对：x MAE（SVG 单位）、dose exact/hit±1、**near_target_exact**、**no_op_precision/recall**、逐截图/逐 task/距离分桶；
  - 判据：**learnable = x MAE ≤1.0 单位 且 dose exact ≥0.80；partial = x MAE ≤2.0 或 hit±1 ≥0.70；fail 其他**；0 采集、训练计 1.0 分钟。
- 若 learnable/partial → M397 在显式全屏+`5` 视口（同 M395 协议 + red_area 校准）下 live 评测 v7（10 新任务 seed 4252）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M395：显式全屏+`5` 视口校准 v5 采集 collected-ok 30/30（45 步/45 张 392×248 PNG；red_area 231,951–307,800 校准 30/30；selected 30/30 一次成功；dx exact 100%；labels 0 不匹配；resets 30/30；无残留；QGIS canonical；466.6s；1 采集计数8、0 训练）；下一步 M396 训练 single-head v7 |
