# M553 结果：H' Phase-1 正式训练 **553-train-ok（训练完成；但模型欠拟合/留出 GIMP 近基线失败）**——13.7M 双帧策略 129 样本 80 epochs（GPU 64.64s），loss 0.3326→0.0222（仍在下降），GIMP 留出 20 任务 dose exact **0/20**、hit±1 0/20、MAE **10.4 键**（零 dose 基线 11.4）；训练三应用 MAE 2.35–2.85/ exact 0.05–0.10；0 采集

> 日期：2026-12-24（今日训练 0→1 run / 1.08 分钟 cap 600；采集 4 cap null）　预注册：`M553_PREREG.md`（553-train-ok = 1 次训练 run 完成 + checkpoint 保存 + 留出 GIMP 20 任务离线指标写出）
> 成本：**0 采集**、1 次训练 run（GPU 64.64s = 1.08 分钟，总 79.5s ≤90 分钟）。

---

## 1. 训练与离线评估结果（`experiments/computer_use/m553_phase1_train.py`；`Phase1DualFrameNet` 13,699,585 参数；仅 3 训练应用 129 样本（Inkscape 44/Scribus 45/Blender 40）；GIMP 训练零接触；seed0/epochs80/batch16/lr3e-4/MSE(dose/15)；GPU）

| 指标 | 结果 |
|---|---|
| 参数量 / 设备 / 样本 | 13,699,585 / cuda / 129（三训练应用；GIMP 引用 0） |
| 训练秒 / 分钟 | 64.64s / 1.08 分钟（总 elapsed 79.5s） |
| Loss 轨迹（MSE(dose/15)） | ep1 0.332635 → ep10 0.208368 → ep20 0.082240 → ep40 0.029706 → ep60 0.044828 → ep80 **0.022222**（仍在下行/未收敛） |
| Checkpoint | `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_dualnet_m553.pt` |
| **留出 GIMP 20 任务离线** | dose exact **0.000**、hit±1 **0.000**、MAE **10.4 键**；零 dose 平凡基线 MAE **11.4 键**（预测几乎全为 ±1 键，praw ±0.06） |
| 训练应用 sanity（20 任务/应用） | Inkscape exact 0.05/hit1 0.15/MAE 2.85（零 dose 11.55）；Scribus 0.10/0.25/2.35（12.05）；Blender 0.10/0.30/2.85（3.15） |

- **判定 553-train-ok**（按预注册锁定判据）：1 次训练 run 完成、checkpoint 保存、留出 GIMP 20 任务离线指标写入 `results/computer_use/m553_phase1_train.json`。
- **诚实结论（负结果/弱结果）**：本配置下 13.7M 双帧跨应用策略 **未学会**——训练应用内也仅 MAE 2.35–2.85 键/exact 0.05–0.10，loss 0.0222 远未收敛（输出幅度仅 ±0.06，近似常预测 ±1 键），留出 GIMP exact 0/20、MAE 10.4 仅比零 dose 基线 11.4 略好 → **不支持 H'（当前小数据/当前欠拟合配置下）**；不能外推为 10⁷–10⁸ 级 H' 不可能，尤其 loss 仍在下降、仅 64.6s 训练、样本仅 129。
- **主要嫌疑（按优先）**：① 训练步数严重不足（80 epochs≈65s，loss 仍降；欠拟合）；② 数据量小（129 样本，三应用 20 任务/应用）与任务仅单模板；③ 输出/损失尺度或架构问题（13.7M CNN 直接回归剂量）；④ 跨应用像素/key 映射差异大（M542 已知 α 差异 0.13–4.75 单位/像素）；需先按“欠拟合修复”而非超参搜索：M555 单次延长训练（同架构/数据/seed，更多 epochs，≤90min）并记录是否收敛；若收敛后留出仍失败，再记录为 H' 负结果/数据规模边界。

## 2. 边界

- 1 训练 run（0 采集）；GIMP 留出训练零接触（仅训练后离线评分）；129 样本小数据、单架构 13.7M（10⁷ 级非全区间 10⁷–10⁸）、单模板 Task A、离线单步 dose 评估非 live 闭环、10¹⁰ 未测；不宣称 H' 成立或不可能。

## 3. 下一步（`M554`：M553 结果收口——报告 §6.3 追加 + 状态/预算更新；只读文档；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.3 追加 M553 训练/留出负结果（loss 轨迹、GIMP exact 0/MAE 10.4 vs 基线 11.4、训练应用 MAE 2.35–2.85、欠拟合诊断）；更新 `M486_CLAIM_GAP_ANALYSIS.md` §6？或 §8 新 H' 状态记录；changelog v2.99；GOAL v2.71；写 `M554_RESULTS.md`；**判定 554-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集；随后 M555 单次延长训练（同架构/数据/seed，更多 epochs，预注册；0 采集）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M553：H' Phase-1 正式训练 **553-train-ok**（13.7M 双帧策略 129 样本 GPU 64.64s；loss 0.3326→0.0222 未收敛；GIMP 留出 exact 0/20、MAE 10.4 vs 零 dose 11.4；训练应用 MAE 2.35–2.85；欠拟合负结果；0 采集） |
