# M545 结果：H' Phase-1 Scribus Task A 采集 **partial（20/20 有效、5 类帧齐全；dup=20 全为 noop==final post 有意相同；tol=0.02 wrong-template FPR 25.3% >5%，离线校准 tol=0.002 → 20/20 正确 + FPR 1.58%）**——1 采集会话 373.0s；0 训练

> 日期：2026-12-24（今日训练 0/600 分钟；采集 0→1，cap null）　预注册：`M545_PREREG.md`（545-collect-ok = 20/20 有效 + 5 类帧齐全唯一 + 无残留 + QGIS canonical ok；实际 dup=20/20 为有意 no-op 相同 → 按锁定判据记 partial）
> 成本：**0 训练**、1 次采集会话（373.0s = 6.22 分钟 ≤30 分钟）。

---

## 1. 采集结果（`experiments/computer_use/m545_phase1_scribus_collect.py`；Scribus 20 任务 seed60，与 m544 dry-run 同一生成器；数据 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/scribus_v1/`，gitignored）

| 指标 | 结果 |
|---|---|
| n_tasks / n_valid | 20 / **20**（reset/selection/success/template 全 ok） |
| n_steps | 25 |
| n_pngs / n_unique / dup_groups | 105 / 85 / **20**（全部为 `taskXX_noop_01.png == taskXX_stepYY_post.png` 有意相同：no-op 对照帧=最终状态） |
| bad_png | 0 |
| frame_types_ok | **True**（pre / target_template / post / noop / undo 齐全） |
| remaining_pids / QGIS canonical | [] / **ok**（运行后脚本经 bridge 恢复 canonical；qgis_minimized=false 表示 QGIS 未被最小化） |
| 墙钟 | 373.0s（6.22 分钟） |

## 2. 通用像素校准（只用截图，无每应用 headless parser；产物 `results/computer_use/m545_calibration.json`）

| 指标 | 结果 |
|---|---|
| 成功任务最终帧 vs 目标模板 center diff | 20/20 在旧 tol=0.02 内；最大 **0.00128**，中位 0.00013（归一化宽度） |
| 通用检测/无动作对照 | noop diff（最终 post vs noop_01）中位 **0.0**、max **0.0**（完全相同，未变化零假阳性基线）；相邻变化帧 diff 中位 **0.337**；undo（反向 1 键 vs 最终）diff 中位 **0.044** |
| wrong-template FPR（所有错误模板对 20×19=380） | tol=0.02：96/380=**25.26%（>5%，不通过）**；tol=0.005：4.21%；tol=0.003：3.16%；**tol=0.002：6/380=1.58% 且 correct 20/20（通过 ≤5%）**；tol=0.001：correct 15/20 不足 |

- 校准结论：旧 `tol=0.02` 过大（两任务目标位置相近时误判），**建议 Phase-1 默认 `tol_norm_width=0.002`**（Scribus 数据上 correct 20/20、wrong-template FPR 1.58% ≤5%）；该阈值仍需在 Inkscape/Blender 采集中再校准（且 GIMP 留出零接触，不得用 GIMP 调阈）。
- **判定 partial（按预注册锁定判据）**：20/20 有效、帧齐全、无残留、QGIS ok 均满足，但 `dup_groups=20` 触发“唯一性”失败（实为 no-op 对照有意与最终 post 相同）；另 `tol=0.02` wrong-template FPR 25.3% 需校准（已离线给出 tol=0.002 解）。无数据损坏/无训练/无采集异常。

## 3. 边界

- 1 次 Scribus 采集会话（0 训练）；目标模板仅作视觉输入；校准仅在 Scribus 训练应用上；GIMP 仍留出零接触；tol=0.002 需在其余训练应用复核；单模板 Task A。

## 4. 下一步（`M546`：校准接受与脚本修订——只读/脚本准备，0 采集/0 训练）

- 预注册草案：写 `M546_PREREG.md` + 更新 `m544_phase1_collect_prep.py` 的 `generic_success` 默认 `tol_norm_width=0.002` 并在说明中记录 dup 检查应排除“noop==最终 post”的有意相同；写 `M546_RESULTS.md` 确认 M545 数据集接受（20/20 有效；dup 解释；tol=0.002 校准）；changelog v2.91；GOAL v2.63；0 训练/0 采集/不启动应用；M547 再采集 Inkscape（训练应用）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M545：H' Phase-1 Scribus 采集 **partial**（20/20 有效、105 PNG/5 类帧；dup=20 全为 noop==final post 有意相同；tol=0.02 wrong-template FPR 25.3% → 离线校准 tol=0.002 correct 20/20/FPR 1.58%；373.0s；0 训练/1 采集） |
