# M555 结果：H' Phase-1 延长训练（epochs 80→400）**555-train-ok**——欠拟合部分改善：训练应用 exact 0.40–0.45/MAE 0.8–1.7，留出 GIMP 由 exact 0/MAE 10.4 → exact 0.10（2/20）/hit±1 0.25/MAE 6.95（零 dose 11.4）；仍远弱于训练应用，记录数据规模/跨应用泛化限制；0 采集

> 日期：2026-12-24（今日训练 1.08→6.36/600 分钟；采集 4 cap null）　预注册：`M555_PREREG.md`（555-train-ok = 1 次训练 run 完成 + checkpoint + 留出 GIMP 指标写出）
> 成本：**0 采集**、1 次训练 run（GPU 316.75s = 5.28 分钟，总 319.9s ≤90 分钟）。

---

## 1. 延长训练与离线评估结果（`experiments/computer_use/m555_phase1_train_400ep.py`；同 M553 唯一变更 epochs 80→400；13,699,585 参数；129 训练样本三应用；GIMP 训练零接触；seed0/batch16/lr3e-4/Adam/MSE(dose/15)；GPU）

| 指标 | M553（80 ep） | **M555（400 ep）** |
|---|---:|---:|
| 训练秒（GPU） | 64.64s | **316.75s**（5.28 分钟） |
| final loss | 0.022222 | **0.005974**（ep300–400 多在 0.006–0.010 区间） |
| 留出 GIMP 20 任务 dose exact | 0.000 (0/20) | **0.100 (2/20)** |
| 留出 GIMP hit±1 | 0.000 | **0.250 (5/20)** |
| 留出 GIMP MAE（键） | 10.4 | **6.95**（零 dose 基线 11.4） |
| 训练 Inkscape exact/hit1/MAE | 0.05/0.15/2.85 | **0.45/0.75/0.80** |
| 训练 Scribus exact/hit1/MAE | 0.10/0.25/2.35 | **0.40/0.65/1.10** |
| 训练 Blender exact/hit1/MAE | 0.10/0.30/2.85 | **0.05/0.45/1.70** |
| Checkpoint | m553.pt | `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_dualnet_m555.pt` |

- 判定 **555-train-ok**：1 次训练 run 完成、checkpoint 保存、留出 GIMP 20 任务离线指标写入 `results/computer_use/m555_phase1_train_400ep.json`。
- **结论**：
  1. 延长训练确实改善欠拟合：训练应用 exact 0.40–0.45（Inkscape/Scribus）、MAE 0.8–1.7，loss 降到 0.006；
  2. 但留出 GIMP 仅 **2/20 exact、5/20 hit±1、MAE 6.95**（vs 零 dose 11.4）——跨应用留出仍远弱于训练应用（域间隙大），且 Blender exact 仍仅 0.05（跨应用差异——Blender 品红/单位尺度不同——模型仍未掌握）；
  3. 按 M555 预注册：400 epochs 仍弱 → 记录**数据规模（129 样本/三应用 20 任务）与跨应用泛化/架构限制**，不做超参搜索；当前结果**仍不支持 H' 成立**；下一步记录负结果并补同协议 Qwen3-VL-8B 留出对照（完成当前 Phase-1 对照闭环），不宣称任意界面或 10¹⁰ 已测。

## 2. 边界

- 1 训练 run（0 采集）；唯一变更 epochs；129 样本小数据；13.7M 单架构 10⁷ 级；GIMP 留出零训练接触且仅离线单步 dose 评估（非 live 闭环）；10¹⁰ 未测；不宣称 H' 成立。

## 3. 下一步（`M556`：M555 结果收口——报告 §6.3.2 + M486 §8 更新 + 下一步同协议 8B 留出对照计划；只读文档；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.3.2（M555 对照表 + 数据规模/泛化边界结论）、`M486_CLAIM_GAP_ANALYSIS.md` §8（H' 状态更新：延长训练部分改善但仍弱、不做超参搜索）、changelog v3.00、GOAL v2.72、`M556_RESULTS.md`；**判定 556-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集；随后 M557 同协议 Qwen3-VL-8B 4-bit 在 GIMP 留出 20 任务（(current screenshot, target template) → 统一 dose）离线基线对照。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M555：H' Phase-1 延长训练（80→400 epochs）**555-train-ok**（13.7M 129 样本 GPU 316.75s；loss 0.006；GIMP 留出 exact 2/20/hit1 5/20/MAE 6.95 vs 零 dose 11.4；训练应用 exact 0.40–0.45/MAE 0.8–1.7；仍弱/数据规模限制；0 采集） |
