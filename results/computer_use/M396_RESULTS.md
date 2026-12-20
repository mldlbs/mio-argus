# M396 结果：显式全屏 v5 数据训练 single-head v7 离线 **partial**——held-out x MAE 2.1576 单位，dose exact 0.705 / hit±1 0.806，near_target_exact 0.625，no_op_precision 0.714

> 日期：2026-12-20　预注册：`M396_PREREG.md`（learnable = x MAE ≤1.0 单位 且 dose exact ≥0.80；partial = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；fail 其他）
> 成本：**0 采集、训练 1 次计 1.4 训练分钟**（GPU 84.03s / 总 ~90s）；今日训练预算 **16.2/600 分钟**、采集 **8（无上限）**。

---

## 1. 结果（M395 显式全屏 v5 数据：30 valid tasks/45 steps；train 24 tasks→**637 配对**（old+near 扩展），固定留出 task%5==0 6 tasks→**129 配对**；`PixelPolicyInkscapeXOnly` 127,009 参数；loss 1000·MSE(x/400)；seed0 lr3e-4 余弦 400 epochs batch32 grad clip5；无合成图像）

| 指标（固定 v5 留出集 129 配对） | v7（M396） | 对比：v5 单头（M385，M375 小窗数据） |
|---|---:|---:|
| x MAE（SVG 单位） | **2.1576** | 1.3047 |
| dose exact | **0.7054** | 0.6243 |
| dose hit±1 | **0.8062** | 0.9249 |
| near_target_exact | **0.6250** | 0.5000 |
| zero_true / zero_pred | 8 / 7 | 10 / 10 |
| no_op_precision | **0.7143** | 0.5000 |
| no_op_recall | **0.6250** | 0.5000 |

- **预注册判定 partial**（x MAE 2.1576 >2.0，但 dose hit±1 0.8062 ≥0.70）。训练 loss 23.21→0.00000（训练拟合近完美）；相对 M385 单头：dose exact、near_target_exact、no_op_precision/recall 均有提升，但 x MAE 与 hit±1 略差（留出 129 对/6 tasks，任务难度与显式全屏视口分布不同；v5 训练仅 45 步）。
- 保存 `artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/policy_single_head_v7_m396.pt` + `results/computer_use/m396_single_head_v7_fullscreen_v5.json`；0 采集；训练计数 today train 16.2/600、runs 13、capability runs=17。

## 2. 边界

- 离线固定 v5 留出集（129 配对/6 tasks）；0 live；0 采集；不宣称 live 成功；v5 数据集比 v4 小（45 vs 56 steps）。

## 3. 下一步（`M397`：显式全屏+`5` 视口校准下 v7 live 评测——10 新任务 seed 4252；0 训练/0 采集）

- 预注册草案：
  - 策略 `policy_single_head_v7_m396.pt`（127,009 参数，x_norm=400；M396 verdict partial 允许 live）；10 新 tasks seed 4252（排除 manifests v1–v4 + M386 closed-loop + fullscreen_v5 manifest + seeds4242–4251 全部已有对）；
  - 与 M395 相同的显式视口协议：最小化 QGIS（按标题）→ 启动 Inkscape → `find_main_window` → `ensure_fullscreen`（visible≥2500×1350）→ `focus_window_no_restore` → 窗口内空白点击 → `5` → `ensure_fullscreen` → 视口校准 red_area∈[200,000,350,000]（重试 ≤3）→ 点击红域 + 选中校验 Right1/Left1（focus_no_restore）→ 选中后再次 `ensure_fullscreen`+focus_no_restore（记录 policy_window_rect）→ ≤8 步策略闭环（392×248 截图 + target_x/400 → pred_x → dose 公式 → 方向键 → Ctrl+S → 解析 `rect@x`）→ 清理 pid；结束恢复 QGIS 并核验 canonical；
  - 判据：**strong ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集（不保存截图）；live 单独报告。
- 若 strong：显式全屏视口下 v7 live strong，替代隐式小窗几何；若 fail/partial：分析显式视口下误差（模型/数据/控制）并决定是否合并 M395+M375/M386 数据重训。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M396：显式全屏 v5 数据训练 single-head v7（637 训练对/129 留出对；127,009 参数；GPU 84.03s 计 1.4 分钟；0 采集）离线 partial——x MAE 2.1576、dose exact 0.705/hit±1 0.806、near_target_exact 0.625、no_op_precision 0.714/recall 0.625；下一步 M397 显式全屏+`5` 视口校准 live v7 seed4252 |
