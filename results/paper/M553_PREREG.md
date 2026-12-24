# M553 预注册（H' Phase-1 正式训练——13.7M 双帧跨应用策略在 3 训练应用 129 样本上训练 1 run，留出 GIMP 20 任务离线评估；0 采集）

> 日期：2026-12-24（今日训练 0→1 run，cap 600 分钟；采集 4、cap null；本步 **0 采集**、1 训练 run；墙钟 ≤90 分钟，预计 ≤15 分钟）
> 背景：M552 dry-run 通过（Phase1DualFrameNet 13,699,585 参数落 10⁷–10⁸；129 训练样本仅 Urkscape/Scribus/Blender；GIMP 引用 0）。本步写 `experiments/computer_use/m553_phase1_train.py`（复用 m552 build_model/build_samples）：seed0、epochs80、batch16、Adam lr3e-4、loss MSE(dose/15)；**训练阶段只读三训练应用 pre+post 样本，禁止加载/使用 GIMP**；训练后保存 checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_phase1_dualnet_m553.pt`；**训练后**离线在留出 GIMP 20 任务（pre 当前帧 + target_template 目标帧；标签仅用于评分）上评 dose exact/hit±1/MAE 与零 dose 平凡基线，同时记录训练三应用同任务 sanity；产物 `results/computer_use/m553_phase1_train.json` + `M553_RESULTS.md`；changelog v2.98；GOAL v2.70；**判定 553-train-ok = 1 次训练 run 完成 + checkpoint 保存 + 留出 GIMP 20 任务离线指标写出**；0 采集；单次≤90 分钟。
> `moves:` H' Phase-1：训练 13.7M 双帧跨应用策略并在留出 GIMP 上离线评估（首个 10⁷ 级 H' 直接测试；0 采集）。
> `expected_delta:` checkpoint + train_seconds/final loss + GIMP holdout 20 任务 dose exact/hit±1/MAE（vs 零 dose 基线）+ 训练应用 60 任务 sanity；m553 JSON + M553_RESULTS；changelog v2.98；GOAL v2.70；**判定 553-train-ok**；1 训练 run / 0 采集。
> `stop_rule:` 单次训练 ≤90 分钟；0 采集；训练阶段不加载/不使用 GIMP 帧（GIMP 仅训练后离线评估且不调参）；仅本地 GPU/CPU；不下载模型/不联网；不重训 Florence；不改既有结果 JSON；中断保存部分 JSON；若 GPU 不可用可退化 CPU 但须记录并计入时长。

## 1. 判定（锁定）
- **553-train-ok**：1 次训练 run 完成 + checkpoint 保存 + 留出 GIMP 20 任务离线指标 + 训练应用 sanity 写入 JSON/MD；
- **partial**：部分完成；**fail**：训练/评估失败。

## 2. 边界
- 1 训练 run（0 采集）；样本 129（小样本，三应用 20 任务/应用，pre+post 状态）；单架构 13.7M（10⁷ 级，非整个 10⁷–10⁸）；GIMP 留出零训练接触；离线单步 dose 评估非 live 闭环；10¹⁰ 未测；不宣称 H' 成立直到 live/同协议基线全部完成。
