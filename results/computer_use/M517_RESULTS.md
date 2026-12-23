# M517 结果：跨类别零样本迁移只读离线探针 **517-probe-ok**——12 个跨类对平均 dose exact **0.1958**、MAE **11.80 键**、无任何对 ≥0.5（x 偏差 ±55–300），明确“无跨类别零样本迁移”；同类 sanity 平均 exact 0.9062/MAE 0.156；0 训练/0 采集

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3 cap null）　预注册：`M517_PREREG.md`（517-probe-ok = 16 对全部完成并保存 JSON）
> 成本：**0 训练、0 采集**（只读离线前向：既有 4 个 best 检查点 × 4 类别 task%5==0 holdout PNG steps；0.9s）。

---

## 1. 结果（`experiments/computer_use/m517_cross_category_zero_shot.py`；源检查点 x_norm 归一化目标输入并缩放输出 `pred_x=out*src_x_norm`；dose 用目标类别 step/max_keys 计算；holdout 步数：Inkscape 8、Scribus 10、Blender 6、GIMP 10）

| 源检查点 → 目标类别 | n | dose exact | hit±1 | MAE（键） | x 偏差均值 | x MAE |
|---|---:|---:|---:|---:|---:|---:|
| Inkscape → Inkscape（sanity） | 8 | 0.625 | 0.875 | 0.625 | +1.776 | — |
| Inkscape → Scribus | 10 | 0.300 | 0.300 | 9.80 | −78.82 | — |
| Inkscape → Blender | 6 | 0.000 | 0.000 | 10.50 | +60.21 | — |
| Inkscape → GIMP | 10 | 0.300 | 0.300 | 12.00 | −61.20 | — |
| Scribus → Inkscape | 8 | 0.000 | 0.000 | 20.63 | +299.63 | — |
| Scribus → Scribus（sanity） | 10 | **1.000** | 1.000 | 0.000 | +0.012 | — |
| Scribus → Blender | 6 | 0.000 | 0.000 | 10.50 | +100.43 | — |
| Scribus → GIMP | 10 | 0.300 | 0.300 | 10.70 | −24.74 | — |
| Blender → Inkscape | 8 | 0.375 | 0.375 | 8.88 | −100.14 | — |
| Blender → Scribus | 10 | 0.300 | 0.300 | 9.80 | −157.65 | — |
| Blender → Blender（sanity） | 6 | **1.000** | 1.000 | 0.000 | 0.000 | — |
| Blender → GIMP | 10 | 0.200 | 0.200 | 16.80 | −116.38 | — |
| GIMP → Inkscape | 8 | 0.375 | 0.375 | 9.25 | −74.24 | — |
| GIMP → Scribus | 10 | 0.200 | 0.200 | 12.30 | −78.41 | — |
| GIMP → Blender | 6 | 0.000 | 0.000 | 10.50 | +55.95 | — |
| GIMP → GIMP（sanity） | 10 | **1.000** | 1.000 | 0.000 | +0.055 | — |

- **汇总**：同类 sanity 4 对平均 exact **0.9062**、MAE **0.156**（Scribus/Blender/GIMP 1.0；Inkscape 0.625 因 8 步 orig-target 中有 3 步误差 >1 键）；**跨类 12 对平均 exact 0.1958、hit±1 0.1958、MAE 11.804 键**；没有任何跨类对 exact ≥0.5（0 对）；x 偏差均值 −157 至 +299（明显错位）。
- 判定 **517-probe-ok**：16/16 对完成并保存 `results/computer_use/m517_cross_category_zero_shot.json`。
- **结论**：现有 127k 检查点**不具备跨类别零样本迁移**（跨类 exact ~0.20 接近多类多数/端点基线，MAE ~11.8 键，x 严重错位）；边界“无跨类别零样本”由定性变为有数据支撑；同类内 sanity 正常。边界：跨应用单位/坐标/截图外观不同（Blender 单位 −8..8 与其余 12..236 差异大），源 x_norm 直接用于目标数值目标，仅说明直接零样本迁移能力，不代表多任务/微调后的迁移上限；holdout 步数 6–10 小样本。

## 2. 边界

- 只读离线探针（既有检查点/PNG；0 训练/0 采集/不启动应用）；跨类结果受单位/坐标系差异影响；仅直接零样本；不宣称微调/跨类训练后上限。

## 3. 下一步（`M518`：M517 收口——报告 §6.2.14 + §1/M5-16 边界更新 + M486 §6 更新；只读文档；0 训练/0 采集）

- 预注册草案：只读在 `M5_REAL_GUI_REPORT.md` §6.2 增加 §6.2.14“跨类别零样本探针（M517）”（16 对矩阵/汇总；跨类 exact 0.1958/MAE 11.804、0 对 ≥0.5；同类 sanity 0.9062/0.156；边界）；§1 边界“无跨类别零样本迁移”补充量化；`M486_CLAIM_GAP_ANALYSIS.md` §6 更新 P2 剩余边界（跨类零样本已量化 0.196）；changelog v2.63；GOAL v2.35；写 `results/computer_use/M518_RESULTS.md`；**判定 518-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M517：跨类别零样本离线探针 **517-probe-ok**（12 跨类对 mean exact 0.1958/MAE 11.80、0 对 ≥0.5；同类 sanity 0.9062/0.156；16/16 对完成；0 训练/0 采集） |
