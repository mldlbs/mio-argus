# M574 预注册（H' Phase-2 选项 A 趋势检验：seed60+seed61+seed62 合并 **387** 样本，同协议重训 key-dose 与像素位移两策略，GIMP 留出离线评估；2 次训练、0 采集）

> 日期：2026-12-25（今日训练 2 次/14.78 分钟，上限 600；采集 6、cap null；本步 **2 次训练（预计 ~22 分钟 GPU）、0 采集**；墙钟 ≤60 分钟）
> 背景：M571 用 253 样本（seed60+61）使 GIMP 留出误差较 seed60 129 样本降约 2.2–2.6×（key MAE 6.95→3.15、exact 0.20；像素视觉 2.64→1.03 px、键当量 12.55→4.75、≤1 键 0.05、clamp MAE 7.50→3.80），但严格精确率仍低。M573 新增 seed62 134 样本（合并 387：Scribus 45+41+46=132、Inkscape 44+43+48=135、Blender 40+40+40=120）；本步检验趋势是否延续：
> - 数据：3 训练应用三 seeds 全部 valid 任务 pre+post = **387**（GIMP 留出**不参与训练**，硬断言无 gimp）；
> - 架构/协议与 M555/M568/M571 完全一致：`Phase1DualFrameNet` 13.7M、seed0/Batch16/LR3e-4/400 epochs/MSE；
> - 策略 A（key-dose，M555 口径）checkpoint `policy_phase1_dualnet_seed62_m574.pt`；策略 B（像素位移 d_c_norm×100，M568 口径，冻结 M550 边界忽略检测器标签）checkpoint `policy_phase1_pixelshift_seed62_m574.pt`；
> - 评估 GIMP 留出 20 任务（eval-only 不调参，px_per_key 用 M565 逐任务稳健探测）：同 M571 指标（key exact/hit±1/MAE clamp ±15 vs zero 11.4；像素视觉 px MAE/max、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp exact/hit±1/MAE）+ 训练应用合并口径；对比 M555（0.10/0.25/6.95）、M568（2.64px/12.55/0.05/0.20/0.25/7.50）、M571 253（key 0.20/0.25/3.15；像素 1.03px/4.75/0.05/0.15/0.20/3.80）与 M565 手工 18/20；
> - 训练前闸门：`nightly_audit --fast` crop_fit + label_health PASS + 本预注册 + 无并发训练；
> - 判定 **574-train-ok = 两次训练（400ep）完成 + 两 checkpoint 保存 + GIMP 留出 20 任务评估完整 + JSON/MD 写入**；同协议不做额外超参搜索；输出 `results/computer_use/m574_option_a_retrain_seed62.json` + `M574_RESULTS.md`；GOAL v2.92；changelog v3.19；0 采集。
> `moves:` H' Phase-2 Option A 趋势检验：387 样本同协议重训 key-dose 与像素位移 13.7M 策略，GIMP 留出评估（0 采集）。
> `expected_delta:` m574 JSON + M574_RESULTS.md：GIMP 留出指标（两策略）vs M571 253 样本及 seed60 基线，检验误差是否继续下降/精确率是否提升；GOAL v2.92；changelog v3.19；判定 574-train-ok；2 训练 ~22min 0 采集。
> `stop_rule:` 总墙钟 ≤60 分钟；每次训练 ≤90 分钟；0 采集、不启动应用；训练前必须 nightly_audit --fast crop_fit+label_health PASS + 预注册 + 无并发训练；GIMP 留出仅评估不参与训练/不调参；样本硬断言无 gimp；不改既有结果 JSON；同协议不做额外超参搜索。

## 1. 判定（锁定）
- **574-train-ok**：两策略训练完成、checkpoint 保存、GIMP 留出 20 任务评估完整、JSON/MD 写入、check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估无法完成。

## 2. 边界
- GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；手工 M565 非学习策略；13.7M 非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。
