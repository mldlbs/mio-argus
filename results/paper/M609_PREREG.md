# M609 预注册（换路：不再维护空转——M574 像素位移策略水平翻转等变增强 + 3-seed 集成；387 样本；2 次新训练 ~23 分钟、0 采集）

> 日期：2026-12-25（今日训练 7→9 次/85.36→108.02 分钟，上限 600；采集 9、cap null；本步 **2 次训练、0 采集**；墙钟 ≤35 分钟）
> 背景：H' 目标**未达成**——M593 记录当前最佳学习 M574（13.7M 像素位移，387 样本）GIMP 留出视觉 1.015 px/4.766 键/≤1 键 0.20/clamp MAE 3.55，远低于手工通用反馈 M565 18/20（非学习）；之前把 next_action 设成维护循环是流程错误，本步起改回真实实验（换路：针对 M574 的 OOD 偏差做模型方差缩减，不重复已关闭配置）。
> - 方法：同 M574 `Phase1DualFrameNet` 13.7M 全局池化像素位移目标（d_c_norm×100），数据同 387 样本（seed60+61+62；GIMP 留出不参与训练硬断言无 gimp）；训练时**在线水平翻转等变增强**（p=0.5 对 current+target 同时左右翻转并把目标位移取负：d_norm→−d_norm，严格等变等价，不增加数据/耗时）；训练 2 个新种子（seed1、seed2；同 seed0/Batch16/LR3e-4/400ep/MSE）；已有 M574 checkpoint（seed0 387 样本）作为集成成员 0；
> - 评估 GIMP 留出 20 任务（eval-only 不调参，M565 逐任务 px_per_key）同 M574 指标（视觉 px MAE/max、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE）：对比 (a) M574 seed0 单模型原预测（基线）、(b) seed0 + 翻转 TTA（0.5*(f(x) − f(flip(x))) 单位复核）、(c) seed1/seed2 单模型翻转增强、(d) 3-seed 集成平均、(e) 3-seed 集成 + TTA；并报告训练应用合并指标；重点看集成是否降低 GIMP 视觉误差/提高 ≤1 键（对照 1.015 px/4.766 键/≤1 键 0.20/3.55）；
> - 训练前闸门：nightly_audit --fast crop_fit+label_health PASS + 本预注册 + 无并发训练；checkpoint `policy_phase1_pixelshift_flip_m609_seed{1,2}.pt`；输出 `results/computer_use/m609_equivariant_ensemble_policy.json` + `M609_RESULTS.md`；GOAL v3.27；changelog v3.54；**判定 609-ok = 两训练 + checkpoint + GIMP 留出全评估 + JSON/MD 保存**；0 采集；不宣称 H' 已解。
> `moves:` H' 学习策略真实推进：M574 水平翻转等变增强 + 3-seed 集成（目标：降低留出 GIMP 误差/提升 ≤1 键率；0 采集）。
> `expected_delta:` m609 JSON + M609_RESULTS.md：GIMP 留出各变体（seed0 基线/TTA/seed1/seed2/3-seed 集成/集成+TTA）视觉 MAE/键当量/≤1 键/clamp 指标 vs M574 1.015 px/4.766 键/0.20/3.55；GOAL v3.27；changelog v3.54；判定 609-ok；2 训练 ~23min 0 采集。
> `stop_rule:` 总墙钟 ≤35 分钟；每次训练 ≤90 分钟；0 采集；不启动应用；训练前必须 nightly_audit --fast PASS + 预注册 + 无并发；GIMP 留出仅评估不调参；硬断言训练样本无 gimp；同协议不做额外树搜索（仅 2 新种子 + 翻转增强 + 预定义集成/TTA）。

## 1. 判定（锁定）
- **609-ok**：2 个新种子训练完成、checkpoint 保存、GIMP 留出所有变体评估完整、JSON/MD 写入、check_status_numbers 通过；
- **partial**：缺项；**fail**：训练/评估无法完成。

## 2. 边界
- GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；13.7M×3 集成共 41.1M 参数仍 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
