# M426 结果：四类别 127k 像素策略跨类别零样本泛化探针 **measurement-ok**——跨类别归一化 x MAE **1.6155**（vs 同类别 0.0001），跨类别 dose exact **0.1458**（vs 1.0）→ **策略类别专用，无零样本跨类别迁移**

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M426_PREREG.md`（measurement-ok = 4×4 跨类别矩阵 + 四类别 within 基线全部产出并保存；fail = 检查点/数据缺失或推理异常）
> 成本：**0 训练、0 采集**；离线推理秒级；不启动 GUI/不联网。

---

## 1. 结果（每个 policy × target category 取该类别 manifest 前 8 个有效步骤 392×248 PNG + 真值 x_before/target_x；pred_x = model(img, target_x/x_norm)×x_norm；归一化 x MAE = x MAE / 类别 x 范围（Inkscape 200、Scribus 204、Blender 16、GIMP 204）；dose exact/hit±1 按 policy 自身 step/max_keys 公式对目标 target 计算；within 基线为该策略在自身类别同 8 张图上（训练集内，仅作参考基线））

| policy \ target category | Inkscape v7 (SVG units) | Scribus v1 (pt) | Blender v1 (units) | GIMP v1 (px) |
|---|---:|---:|---:|---:|
| **Inkscape v7 M396** | **x MAE 0.0124 / norm 0.0001 / exact 1.0** | MAE 75.90 / norm 0.372 / exact 0.375 | MAE 64.94 / norm 4.059 / exact 0.0 | MAE 28.72 / norm 0.141 / exact 0.125 |
| **Scribus v1 M405** | MAE 272.74 / norm 1.364 / exact 0.25 | **MAE 0.0407 / norm 0.0002 / exact 1.0** | MAE 112.31 / norm 7.019 / exact 0.0 | MAE 43.20 / norm 0.212 / exact 0.125 |
| **Blender v1 M412** | MAE 131.71 / norm 0.659 / exact 0.0 | MAE 151.45 / norm 0.742 / exact 0.0 | **MAE 0.0011 / norm 0.0001 / exact 1.0** | MAE 70.58 / norm 0.346 / exact 0.0 |
| **GIMP v1 M421** | MAE 53.05 / norm 0.265 / exact 0.375 | MAE 64.78 / norm 0.318 / exact 0.5 | MAE 62.24 / norm 3.890 / exact 0.0 | **MAE 0.0139 / norm 0.0001 / exact 1.0** |

- **汇总**：within 平均归一化 x MAE **0.0001**、within 平均 dose exact **1.0**；**cross 平均归一化 x MAE 1.6155**（≈16,000× 退化）、**cross 平均 dose exact 0.1458**（hit±1 同低；Blender 目标跨类别全部 0.0）。
- **判定 measurement-ok**：4×4 矩阵与 within 基线全部产出并保存 `results/computer_use/m426_cross_category_generalization.json`。
- **结论（可证伪性）**：四个 127k 像素策略均为**类别专用**（不同应用截图外观 + 各自归一化尺度 x_norm：Inkscape/Scribus/GIMP 400、Blender 20；策略未共享跨类别像素表示）；零样本跨类别无迁移。注意 within 基线使用训练截图（同 8 张，非留出）仅作对照；跨类别退化幅度极大（norm 0.14–7.02、exact 0–0.5），结论不依赖 within 是否为留出。

## 2. 边界

- 仅离线零样本推理探针；8 张/类别小样本；0 训练/0 采集；不宣称 live/成本；不重训 Florence。

## 3. 下一步（`M427`：M5-V 跨类别结论与边界收口——状态/报告更新；blocking-instrument；0 训练/0 采集）

- 预注册草案：blocking-instrument 文档/状态收口（0 训练/0 采集；不启动 GUI/不联网）：在 `M5_REAL_GUI_REPORT.md` §4 边界新增第 11 条（四类别策略分别训练、类别专用；M426 跨类别零样本归一化 x MAE 1.6155 vs within 0.0001、dose exact 0.146 vs 1.0，无零样本跨类别迁移；within 基线用训练截图说明）；`GOAL_MILESTONES.md` 追加 v1.47；`AUTONOMY_STATE.json` M5_V_main detail/attention 记录 M426 结论与边界；`check_status_numbers.py` 验证；保存 `M427_RESULTS.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M426：四类别 127k 像素策略跨类别零样本泛化探针 **measurement-ok**（4×4 矩阵：within 归一化 x MAE 0.0001 / dose exact 1.0 vs cross 1.6155 / exact 0.1458；结论策略类别专用、无零样本跨类别迁移；0 训练/0 采集）；下一步 M427 结论/边界收口 |
