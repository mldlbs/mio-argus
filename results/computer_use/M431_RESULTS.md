# M431 结果：M5-V 最终只读证据核验/摘要 **verification-ok**——50/50 关键文件存在、`check_status_numbers` 通过、四类别 live 120/120（150 步）与状态/JSON 一致

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M431_PREREG.md`（verification-ok = 关键文件全部存在 + `check_status_numbers.py` 通过 + 摘要数值与状态/JSON 一致；fail = 任一关键文件缺失或校验失败）
> 成本：**0 训练、0 采集**（只读核验）；不启动 GUI/不联网。

---

## 1. 核验结果

- **关键文件**：检查 **50/50 存在**（missing=[]）——报告/里程碑/状态/校验脚本；四类别数据 manifest（Inkscape v5、Scribus v1、Blender v1、GIMP v1）；四类别策略检查点（`policy_single_head_v7_m396.pt`、`policy_scribus_v1_m405.pt`、`policy_blender_v1_m412.pt`、`policy_gimp_v1_m421.pt`）；关键结果 JSON（M396–M429 共 24 个）；关键脚本（M396–M429 共 14 个）。
- **`check_status_numbers.py`**：returncode **0**，`OK: 19 numbers and every cited file verified`。
- **状态一致性**（`AUTONOMY_STATE.json` v654）：`M5_V_main.status` = `achieved_four_non_map_categories_live_120_of_120_pixel_policies`；`total` = 120/120 strong、150 步、4 类别、每策略 127,009 参数。
- **四类别 live 汇总（从各结果 JSON 重新汇总）**：
  - Inkscape v7：30/30（M397 17 步 + M398 16 步 + M399 near 10 步 = **43 步**；3× strong）
  - Scribus v1：30/30（M406 14 + M407 10 + M408 12 = **36 步**；3× strong）
  - Blender v1：30/30（M413 12 + M414 11 + M415 11 = **34 步**；3× strong）
  - GIMP v1：30/30（M422 17 + M423 15 + M424 5 = **37 步**；3× strong）
  - **合计 120/120 任务、150 步、12/12 次 live strong**。
- **M416 成本**：GPU batch1 median 0.3906/0.4887/0.4566 ms（Inkscape/Scribus/Blender），CPU 1.0563/0.8396/0.8273 ms；仅模型前向，三类别测量（GIMP 同 127,009 参数结构未单独测）。
- **M426 跨类别边界**：within 归一化 x MAE 0.0001 / dose exact 1.0 vs cross 1.6155 / 0.1458 → 类别专用、无零样本跨类别迁移（within 用训练截图 caveat）。
- **KiCad 第五候选**：M428 probe-ok、M429 calib-ok（Δpx 20/40/80 → dx +5.0/+10.5/+21.0mm ≈0.2625 mm/px；选择校验回 60.0mm）；**边界：尚未建数据/策略/live，不宣称第五类别 live**。
- **预注册判定 verification-ok**；结果保存 `results/computer_use/m431_final_verification.json`。

## 2. 边界

- 仅只读核验/摘要；无新实验/采集/训练；不重训 Florence。

## 3. 下一步（`M432`：M5-V 只读健康检查/维护——QGIS canonical、无残留应用进程、git 同步；0 训练/0 采集）

- 预注册草案：只读健康检查（0 训练/0 采集；不启动 GUI/不联网）：QGIS bridge ping/canvas 核对 canonical（scale 318059.20 + extent canonical）；检查无 Inkscape/Scribus/Blender/GIMP/pcbnew 残留进程；检查 `git status` 仅预期未跟踪/修改文件、push 同步；若 QGIS 非 canonical 记录（不修改）；保存 `M432_RESULTS.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M431：M5-V 最终只读证据核验/摘要 **verification-ok**（50/50 关键文件存在；check_status_numbers OK；四类别 live 120/120 150 步 12× strong；M416 成本、M426 跨类别边界、KiCad 第五候选边界均与状态/JSON 一致；0 训练/0 采集）；下一步 M432 只读健康检查 |
