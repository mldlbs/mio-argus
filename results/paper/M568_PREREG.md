# M568 预注册（H' Phase-2 选项 B：尺度不变像素位移表示——同一 129 样本协议下训练双帧策略预测归一化目标中心位移 `d_c_norm`，GIMP 留出 20 任务离线评估；1 次训练、0 采集）

> 日期：2026-12-24（今日训练 2 次/6.36 分钟，上限 600 分钟；采集 4、cap null；本步 **1 次训练（~6 分钟）、0 采集**；墙钟 ≤20 分钟）
> 背景：M555 同架构 400ep 策略在 129 样本上回归**应用相关 key-dose**，GIMP 留出 exact 2/20、hit±1 5/20、MAE 6.95（zero baseline 11.4）；M565 手工通用视觉伺服（冻结 M550 通用检测器 + k=5/10 稳健探测 px/key + 尺度不变 ≤1 键判据）在留出 GIMP live **18/20=0.90**、审计误差 ≤1 px。本步验证 Phase-2 选项 B（表示/动作重构）：**仅改输出表示**，同一 `Phase1DualFrameNet`（13.7M）、同一 129 样本（Inkscape 44/Scribus 45/Blender 40；GIMP 留出 refs 0，训练脚本硬断言不含 gimp）、同一 400 epochs/Batch16/LR3e-4/seed0 协议下，回归**尺度不变归一化目标中心位移** `d_c_norm = c_target − c_current`（c 为冻结 M550 边界忽略通用检测器给出的归一化 x 质心 `/width`；训练标签仅由通用检测器在当前帧/target_template 帧上计算，无人工标签/无 oracle）；模型输出 y 经固定缩放 y = d_c_norm × 100 ∈ 约 ±13.5，MSE 损失；评估 GIMP 留出 20 任务离线：
> - 视觉位移误差 `err_px = |d_pred − d_true| × 392`（图像像素）；
> - 键当量误差 `err_keys = err_px / px_per_key_task`，其中 `px_per_key_task` 来自 M565 稳健 k=5 通用探测（0.198–0.261 图像像素/键；通用探测、非 GIMP 调参）；
> - 目标动作键误差：`pred_keys = d_pred·392/px_per_key_task`，`true_keys = (target_x − start_x)/1`；报告 **未 clamp** MAE 与 **M555 口径 clamp ±15** exact/hit1/MAE（与 M555 2/20、5/20、6.95 直接对照）；zero baseline；
> - 训练应用（Scribus/Blender step=1、Inkscape step=2；px/key 用 M561 通用检测器值 0.296/1.096/3.537 图像像素/键）同口径评估；
> - 判定 `568-ok = 训练完成 + GIMP 留出 20 任务离线评估完成并保存 JSON/MD`（成功/失败如实）；同 129 样本协议下若仍弱按预注册不再对 129 样本做超参搜索，结论指向 A 数据规模；输出 `results/computer_use/m568_phase2_pixel_shift_policy.json` + `M568_RESULTS.md`；changelog v3.13；GOAL v2.86；**同架构仅改输出表示**。
> `moves:` H' Phase-2 Option B：尺度不变像素位移/目标中心表示的 13.7M 双帧策略（同 129 跨应用样本，GIMP 留出评估；0 采集）。
> `expected_delta:` M568 GIMP 留出离线指标（视觉位移 err_px、err_keys、未 clamp/clamp ±15 key MAE/exact/hit1）vs M555（2/20、5/20、6.95）vs M565 手工 18/20；m568 JSON + M568_RESULTS.md；GOAL v2.86；changelog v3.13；判定 568-ok；0 采集；≤15min 训练。
> `stop_rule:` ≤20 分钟（GPU ~5–6 分钟、单次 ≤90 分钟）；0 采集、不启动应用；训练前必须 nightly_audit --fast 的 crop_fit + label_health PASS + 本预注册 + 无并发训练；GIMP 留出只做评估不参与训练/调参；训练样本硬断言不含 gimp；不改既有结果 JSON；同 129 样本协议下若弱不做额外超参搜索。

## 1. 判定（锁定）
- **568-ok**：训练完成、checkpoint 保存、GIMP 留出 20 任务评估完整、JSON/MD 写入、check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估无法完成。

## 2. 边界
- 单模板 Task A、当前高饱和对象/受限截图外观；GIMP 留出零训练/零调参；手工 M565 仍需单独注明非学习策略；10¹⁰ 未测；不宣称 H' 或任意界面已解。
