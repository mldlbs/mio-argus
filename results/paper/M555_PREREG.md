# M555 预注册（H' Phase-1 单次延长训练收敛检验——同架构/数据/seed，唯一变更 epochs 80→400；1 训练 run；0 采集）

> 日期：2026-12-24（今日训练 1.08/600 分钟；采集 4、cap null；本步 **0 采集**、1 训练 run；墙钟 ≤90 分钟，预计 ~5–6 分钟 GPU）
> 背景：M553 13.7M `Phase1DualFrameNet` 训练 80 epochs（GPU 64.64s）loss 0.3326→0.0222 仍在下降、训练应用 MAE 2.35–2.85、GIMP 留出 exact 0/20/MAE 10.4 — 明显欠拟合。本步做**唯一变更**：epochs 80→400（同架构/129 训练样本三应用/GIMP 不接触/seed0/batch16/lr3e-4/Adam/MSE(dose/15)），检验欠拟合并非超参搜索；保存 `policy_phase1_dualnet_m555.pt`；训练后离线 GIMP 留出 20 任务评估（dose exact/hit±1/MAE + 零 dose 基线）与训练三应用 sanity；输出 `results/computer_use/m555_phase1_train_400ep.json` + `M555_RESULTS.md`；changelog v3.00；GOAL v2.72；**判定 555-train-ok = 1 次训练 run 完成 + checkpoint + 留出 GIMP 指标写出**；0 采集。
> `moves:` H' Phase-1：单次延长训练（同配置 epochs 80→400）检验欠拟合假设（1 训练 run，0 采集）。
> `expected_delta:` 400-epoch checkpoint + 收敛后的 train loss + GIMP 留出 20 任务 exact/hit±1/MAE 对比 M553；m555 JSON + M555_RESULTS；changelog v3.00；GOAL v2.72；**判定 555-train-ok**；1 训练 run / 0 采集。
> `stop_rule:` 单次训练 ≤90 分钟；0 采集；相对 M553 唯一变更是 epochs 80→400（不调其他超参/架构）；训练阶段不加载/不使用 GIMP 帧（GIMP 仅训练后离线评分且不调参）；仅本地 GPU/CPU；不下载/不联网；不重训 Florence；不改既有结果 JSON；中断保存部分 JSON。

## 1. 判定（锁定）
- **555-train-ok**：1 次训练 run 完成 + checkpoint 保存 + 留出 GIMP 20 任务离线指标 + 训练应用 sanity 写入 JSON/MD；
- **partial**：部分完成；**fail**：训练/评估失败。

## 2. 边界
- 1 训练 run（0 采集）；唯一变更 epochs；129 样本小数据；13.7M 单架构（10⁷ 级）；GIMP 留出零训练接触；离线单步 dose 非 live 闭环；10¹⁰ 未测。若 400 epochs 仍不收敛/留出仍弱，则记录数据规模/设置限制，不再做超参搜索（按 §5 换路/降级需预注册）。
