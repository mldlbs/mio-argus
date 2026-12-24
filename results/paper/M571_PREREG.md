# M571 预注册（H' Phase-2 选项 A 数据规模检验：seed60+seed61 合并 ~253 样本，同协议重训 key-dose（M555 口径）与像素位移（M568 口径）两个 13.7M 双帧策略，GIMP 留出 20 任务离线评估；2 次训练、0 采集）

> 日期：2026-12-25（今日训练 0/600 分钟；采集 3、cap null；本步 **2 次训练（预计 ~15–20 分钟 GPU）、0 采集**；墙钟 ≤45 分钟）
> 背景：seed60-only 129 样本下 key-dose（M555）GIMP 留出 exact 2/20、hit±1 5/20、MAE 6.95；像素位移 `d_c_norm`（M568）视觉 MAE 2.64 px≈12.55 键、≤1 键 1/20、clamp exact 0.20/hit±1 0.25/MAE 7.50——均远弱于 M565 手工通用视觉伺服 18/20。M570 采集 seed61 新增 59 valid 任务/124 样本（合并 129+124=**253**）。本步按选项 A 检验数据规模假设：
> - 数据：3 训练应用（Scribus v1/Inkscape v7/Blender v1）seed60+seed61 全部 valid 任务（pre + 每个 step post 状态；GIMP 留出**不参与训练**，硬断言样本路径/字段无 gimp）；per-app 期望 Scribus 45+41=86、Inkscape 44+43=87、Blender 40+40=80，总 **253**；
> - 架构/超参同 M555/M568：`Phase1DualFrameNet` 13.7M、输入 6×248×392、seed0/Batch16/LR3e-4/400 epochs、MSE；
> - 策略 A（key-dose，M555 口径）：目标 `clamp(round((target_x − x_cur)/step), ±15)/15`；checkpoint `policy_phase1_dualnet_seed61_m571.pt`；
> - 策略 B（像素位移，M568 口径）：目标 `d_c_norm = c_target − c_current`（冻结 M550 边界忽略检测器在 current/target_template 帧计算），y=d_norm×100；checkpoint `policy_phase1_pixelshift_seed61_m571.pt`；
> - 评估（GIMP 留出 20 任务，评估-only 不调参）：① key-dose 策略 exact/hit±1/MAE（clamp ±15；zero baseline 11.4）对比 M555（0.10/0.25/6.95）；② 像素位移策略 视觉误差 px MAE/max、键当量误差（M565 per-task 稳健探测 px_per_key）、≤1 键率、clamp ±15 exact/hit±1/MAE（zero 11.4）对比 M568（2.64 px / 12.55 键 / ≤1 键 0.05 / 0.20/0.25/7.50）；并报告训练应用合并口径（key-dose exact/hit1/MAE；像素 err px / 键 / ≤1 键）；
> - 训练前闸门：`nightly_audit --fast` crop_fit + label_health PASS + 本预注册 + 无并发训练；
> - 判定 **571-train-ok = 两次训练（400ep）完成 + 两个 checkpoint 保存 + GIMP 留出 20 任务评估完整 + JSON/MD 写入**（成功/失败如实）；同协议不做额外超参搜索；输出 `results/computer_use/m571_option_a_retrain_seed61.json` + `M571_RESULTS.md`；GOAL v2.89；changelog v3.16；0 采集。
> `moves:` H' Phase-2 Option A 数据规模：合并 seed60+seed61 253 样本，同协议重训 key-dose 与像素位移 13.7M 策略，GIMP 留出评估（0 采集）。
> `expected_delta:` m571 JSON + M571_RESULTS.md：两策略 GIMP 留出指标 vs seed60-only 基线（M555 0.10/0.25/6.95；M568 2.64px/0.20/0.25/7.50）与 M565 18/20；GOAL v2.89；changelog v3.16；判定 571-train-ok；2 次训练 0 采集。
> `stop_rule:` 总墙钟 ≤45 分钟；每次训练 ≤90 分钟；0 采集、不启动应用；训练前必须 nightly_audit --fast crop_fit+label_health PASS + 预注册 + 无并发训练；GIMP 留出仅评估不参与训练/不调参；样本硬断言无 gimp；不改既有结果 JSON；同协议不做额外超参搜索。

## 1. 判定（锁定）
- **571-train-ok**：两策略训练完成、checkpoint 保存、GIMP 留出 20 任务评估完整、JSON/MD 写入、check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估无法完成。

## 2. 边界
- GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；手工 M565 非学习策略；10¹⁰ 未测；不宣称 H' 或任意界面已解。
